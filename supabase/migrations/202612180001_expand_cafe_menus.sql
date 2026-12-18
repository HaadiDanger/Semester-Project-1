-- Expand café menus for supplied real-world menus:
-- * per-restaurant local photograph directories and optional placeholder photographs
-- * non-fixed price states (additional charge, unclear, MRP, market rate, offer)
-- * administrator verification flags and public source notes
-- * duplicate supplied listings in one café without merging or dropping them
-- * all-café search while retaining the original single-café RPC default

-- Per-restaurant folders: /images/<cafe-key>/<dish>.webp, plus legacy /images/menu/<key>.webp.
alter table private.menu_photos drop constraint menu_photos_path_check;
alter table private.menu_photos add constraint menu_photos_path_check
  check(path ~ '^/images/(menu|[a-z0-9]+(-[a-z0-9]+)*)/[a-z0-9]+(-[a-z0-9]+)*\.webp$');

-- Stable public profile slug: the manifest key recorded on import (so
-- NESCAFÉ IUST resolves as nescafe-iust), or a hyphenated key for other rows.
create function private.cafe_slug(p_canteen_id uuid,p_key text) returns text
language sql stable security definer set search_path = '' as $$
  select coalesce(
    (select a.target_key from private.admin_audit_log a
      where a.action='menu.import' and a.details->>'canteen_id'=p_canteen_id::text
      order by a.occurred_at desc,a.id desc limit 1),
    regexp_replace(p_key,'\s+','-','g'))
$$;
revoke all on function private.cafe_slug(uuid,text) from public,anon,authenticated;

-- A supplied menu may list the same item name/size more than once (including at
-- different prices). Preserve each listing as its own offering instead of merging
-- or dropping one. Callers must guard comparisons against such duplicates.
alter table public.canteen_offerings drop constraint canteen_offerings_canteen_id_menu_item_id_currency_key;
create index if not exists offering_canteen_idx on public.canteen_offerings(canteen_id,menu_item_id,currency);

-- 'unpriced' is a deliberate non-numeric menu record (additional charge, unclear,
-- MRP, market rate or an offer) and never pretends to be a fixed amount.
alter table private.price_records drop constraint price_records_event_kind_check;
alter table private.price_records drop constraint price_records_check;
alter table private.price_records add constraint price_records_event_kind_check
  check(event_kind in ('set','withdraw','unpriced'));
alter table private.price_records add constraint price_records_check
  check((event_kind = 'set' and amount is not null and amount between 0 and 99999999.99)
    or (event_kind in ('withdraw','unpriced') and amount is null));

alter table private.canteen_menu_entries
  add column price_status text not null default 'fixed'
    check(price_status in ('fixed','additional_charge','unclear','varies','mrp','market_rate','offer')),
  add column price_display text not null default '' check(length(price_display) <= 120),
  add column needs_verification boolean not null default false,
  add column public_note text not null default '' check(length(public_note) <= 300);

-- Keep existing view column order and append the new fields at the end.
create or replace view private.published_canteen_menu as
  select e.offering_id,e.price_record_id,e.source_label,e.source_observed_on,e.photo_key,e.display_order,
    e.is_published,e.version,e.created_at,e.updated_at,
    o.canteen_id,o.menu_item_id,o.canteen_item_label,o.is_available,o.availability_checked_at,
    m.name,m.variant,m.serving_quantity,m.unit_code,m.portion_spec,fc.id as food_category_id,
    fc.name as category,coalesce(e.section_order,fc.display_order) as category_order,r.amount,o.currency,
    e.source_kind,e.section_category_id,e.section_order,
    e.price_status,e.price_display,e.needs_verification,e.public_note,
    c.key as canteen_key,c.name as canteen_name,r.event_kind as price_event_kind
  from private.canteen_menu_entries e
  join public.canteen_offerings o on o.id=e.offering_id and o.is_active and o.seed_batch_id is null
  join public.canteens c on c.id=o.canteen_id and c.is_active and c.seed_batch_id is null
  join public.menu_items m on m.id=o.menu_item_id and m.is_active and m.seed_batch_id is null
  join public.food_categories catalogue on catalogue.id=m.food_category_id and catalogue.is_active and catalogue.seed_batch_id is null
  join public.food_categories fc on fc.id=coalesce(e.section_category_id,m.food_category_id) and fc.is_active and fc.seed_batch_id is null
  join lateral (select r.* from private.price_records r where r.offering_id=o.id order by r.recorded_at desc,r.sequence desc limit 1) r
    on r.id=e.price_record_id and r.event_kind in ('set','unpriced') and r.seed_batch_id is null
  left join lateral (select v.decision from private.price_verifications v where v.price_record_id=r.id order by v.recorded_at desc,v.sequence desc limit 1) v on true
  where e.is_published and (v.decision is null or v.decision <> 'revoked');
revoke all on private.published_canteen_menu from public,anon,authenticated;

create or replace function private.guard_menu_entry() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform private.assert(exists(select 1 from public.canteen_offerings o
    join public.canteens c on c.id=o.canteen_id join public.menu_items m on m.id=o.menu_item_id
    join public.food_categories fc on fc.id=m.food_category_id
    join public.food_categories section on section.id=coalesce(new.section_category_id,m.food_category_id)
    join private.price_records r on r.id=new.price_record_id and r.offering_id=o.id
    where o.id=new.offering_id and o.seed_batch_id is null and c.seed_batch_id is null
      and m.seed_batch_id is null and fc.seed_batch_id is null and section.seed_batch_id is null
      and r.seed_batch_id is null and r.event_kind in ('set','unpriced')),
    'Menu publication requires a genuine canteen, item, section and matching set-price or unpriced record');
  perform private.assert(new.source_observed_on is null or new.source_observed_on <= current_date,'The menu observation date cannot be in the future');
  return new;
end $$;

create or replace function public.get_canteen_menu(p_filters jsonb default '{}') returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare selected uuid; cafes jsonb; cafe jsonb; categories jsonb; result jsonb;
  page_number integer := coalesce((p_filters->>'page')::integer,1);
  page_size integer := coalesce((p_filters->>'page_size')::integer,36); budget numeric;
  all_mode boolean; by_key boolean; canteen_filter uuid;
begin
  perform private.check_keys(p_filters,array['query','category','canteen','cafe_key','scope','budget','sort','page','page_size']);
  perform private.assert(page_number between 1 and 100000 and page_size between 1 and 48
    and length(coalesce(p_filters->>'query','')) <= 160
    and length(coalesce(p_filters->>'cafe_key','')) <= 120,'Invalid search parameters');
  perform private.assert(coalesce(p_filters->>'scope','') in ('','all'),'Invalid menu scope');
  perform private.assert(coalesce(p_filters->>'sort','menu') in ('menu','lowest','highest'),'Invalid sort order');
  if nullif(p_filters->>'budget','') is not null then
    perform private.assert(p_filters->>'budget' ~ '^[0-9]{1,8}(\.[0-9]{1,2})?$','Budget must be a non-negative INR amount with at most two decimal places');
    budget := (p_filters->>'budget')::numeric;
  end if;
  by_key := nullif(p_filters->>'cafe_key','') is not null;
  all_mode := coalesce(p_filters->>'scope','')='all' and not by_key;
  select coalesce(jsonb_agg(jsonb_build_object('id',c.id,'key',c.key,'slug',private.cafe_slug(c.id,c.key),'name',c.name,'location',c.location_description,
      'description',c.menu_description,'subtitle',c.menu_subtitle,
      'item_count',s.total,'min_price',s.min_price,'max_price',s.max_price,
      'needs_verification_count',s.needs_verification_count) order by c.key,c.id),'[]'::jsonb)
    into cafes from public.canteens c
    join (select canteen_id,count(*) as total,min(amount) as min_price,max(amount) as max_price,
        count(*) filter(where needs_verification) as needs_verification_count
      from private.published_canteen_menu group by canteen_id) s on s.canteen_id=c.id;
  if by_key then
    select c.id into selected from public.canteens c join (select distinct canteen_id from private.published_canteen_menu) s
      on s.canteen_id=c.id where c.key=private.norm(p_filters->>'cafe_key')
        or private.cafe_slug(c.id,c.key)=private.norm(p_filters->>'cafe_key');
  elsif all_mode then
    selected := null;
    if nullif(p_filters->>'canteen','') is not null then canteen_filter := (p_filters->>'canteen')::uuid; end if;
  else
    selected := case when nullif(p_filters->>'canteen','') is not null then (p_filters->>'canteen')::uuid else (cafes->0->>'id')::uuid end;
  end if;
  if selected is not null then
    select jsonb_build_object('id',c.id,'key',c.key,'slug',private.cafe_slug(c.id,c.key),'name',c.name,'location',c.location_description,'description',c.menu_description,'subtitle',c.menu_subtitle,
      'cover_photo',private.menu_photo_json(c.menu_cover_photo_key),'item_count',count(e.offering_id),'min_price',min(e.amount),'max_price',max(e.amount),
      'needs_verification_count',count(*) filter(where e.needs_verification),
      'updated_at',max(e.updated_at),'source_labels',jsonb_agg(distinct e.source_label),
      'source_kind',case when count(distinct e.source_kind)=1 then min(e.source_kind) else 'mixed' end,
      'source_observed_on',case when count(e.source_observed_on)=count(*) then min(e.source_observed_on) end)
      into cafe from public.canteens c join private.published_canteen_menu e on e.canteen_id=c.id
      where c.id=selected group by c.id;
  end if;
  select coalesce(jsonb_agg(to_jsonb(t) order by t.display_order,t.name,t.id),'[]'::jsonb) into categories from
    (select food_category_id as id,category as name,min(category_order) as display_order,count(*) as item_count
      from private.published_canteen_menu e
      where case when all_mode then (canteen_filter is null or e.canteen_id=canteen_filter) else e.canteen_id=selected end
      group by food_category_id,category) t;
  with filtered as materialized (
    select e.* from private.published_canteen_menu e
      where (case when all_mode then (canteen_filter is null or e.canteen_id=canteen_filter) else e.canteen_id=selected end)
      and (nullif(p_filters->>'category','') is null or e.food_category_id=(p_filters->>'category')::uuid)
      and (private.norm(p_filters->>'query')='' or private.norm(e.name || ' ' || e.variant || ' ' || e.canteen_item_label || ' ' || e.category || ' ' || e.canteen_name || ' ' || e.public_note) like private.pattern(p_filters->>'query'))
      and (budget is null or (e.amount is not null and e.amount <= budget))
  ), paged as (
    select * from filtered order by
      case when p_filters->>'sort'='lowest' then amount end asc nulls last,
      case when p_filters->>'sort'='highest' then amount end desc nulls last,
      case when all_mode then canteen_key end asc,
      case when all_mode then category_order end asc,
      display_order,offering_id offset (page_number-1)*page_size limit page_size
  ) select jsonb_build_object('canteens',cafes,'canteen',cafe,'categories',categories,'total',(select count(*) from filtered),
    'page',page_number,'page_size',page_size,'scope',case when all_mode then 'all' else 'cafe' end,
    'items',coalesce((select jsonb_agg(jsonb_build_object(
      'id',offering_id,'canteen_id',canteen_id,'canteen_name',canteen_name,'canteen_key',canteen_key,
      'name',coalesce(nullif(canteen_item_label,''),name),'variant',variant,'category',category,'category_id',food_category_id,
      'amount',amount,'currency',currency,'serving_quantity',serving_quantity,'unit',unit_code,'portion',portion_spec,
      'price_status',price_status,'price_display',price_display,'needs_verification',needs_verification,'public_note',public_note,
      'source_label',source_label,'source_kind',source_kind,'source_observed_on',source_observed_on,'updated_at',updated_at,'photo',private.menu_photo_json(photo_key))
      order by case when p_filters->>'sort'='lowest' then amount end asc nulls last,
      case when p_filters->>'sort'='highest' then amount end desc nulls last,
      case when all_mode then canteen_key end asc,
      case when all_mode then category_order end asc,
      display_order,offering_id) from paged),'[]'::jsonb)) into result;
  return result;
end $$;

create or replace function public.admin_save_menu_entry(p_offering_id uuid,p_price_record_id uuid,p_data jsonb,p_expected_version bigint,p_reason text,p_request_id uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare current_id uuid; current_kind text; entry private.canteen_menu_entries; result jsonb; payload jsonb;
  v_price_status text; v_price_display text; v_needs boolean; v_note text;
begin
  perform pg_advisory_xact_lock_shared(hashtextextended('iust.taxonomy',0));
  perform private.require_admin();
  perform private.assert(private.caller_batch() is null,'A genuine administrator is required','42501');
  perform private.check_keys(p_data,array['source_label','source_kind','source_observed_on','photo_key','display_order','is_published',
    'price_status','price_display','needs_verification','public_note']);
  payload := jsonb_build_object('offering',p_offering_id,'price',p_price_record_id,'data',p_data,'version',p_expected_version,'reason',p_reason);
  result := private.request_begin('save_menu_entry',p_request_id,payload); if result is not null then return result; end if;
  perform 1 from public.canteen_offerings where id=p_offering_id and seed_batch_id is null for update;
  perform private.assert(found,'Genuine offering required','42501');
  perform private.assert(length(btrim(p_reason)) between 1 and 500,'Add a publication reason');
  select * into entry from private.canteen_menu_entries where offering_id=p_offering_id for update;
  perform private.assert(entry.version is not distinct from p_expected_version,'Menu listing changed. Reload before saving.','PT409');
  select id,event_kind into current_id,current_kind from private.price_records where id=p_price_record_id;
  if coalesce((p_data->>'is_published')::boolean,false) then
    select id,event_kind into current_id,current_kind from private.price_records where offering_id=p_offering_id order by recorded_at desc,sequence desc limit 1;
    perform private.assert(current_id=p_price_record_id and current_kind in ('set','unpriced'),
      'Only the current set-price or unpriced record can be published','PT409');
    perform private.assert(current_kind <> 'set' or coalesce((select decision from private.price_verifications where price_record_id=current_id
      order by recorded_at desc,sequence desc limit 1),'') <> 'revoked','A revoked price cannot be published','PT409');
    perform private.assert(exists(select 1 from public.canteen_offerings o join public.canteens c on c.id=o.canteen_id
      join public.menu_items m on m.id=o.menu_item_id join public.food_categories f on f.id=m.food_category_id
      join public.food_categories section on section.id=coalesce(entry.section_category_id,m.food_category_id)
      where o.id=p_offering_id and o.is_active and c.is_active and m.is_active and f.is_active and section.is_active),'Retired entries cannot be published','PT409');
  else
    select event_kind into current_kind from private.price_records where id=p_price_record_id;
  end if;
  v_price_status := coalesce(nullif(p_data->>'price_status',''),entry.price_status,
    case when current_kind='unpriced' then 'unclear' else 'fixed' end);
  perform private.assert(v_price_status in ('fixed','additional_charge','unclear','varies','mrp','market_rate','offer'),'Invalid menu price status');
  perform private.assert(not (coalesce((p_data->>'is_published')::boolean,false) and current_kind='unpriced' and v_price_status='fixed'),
    'An unpriced record needs a non-fixed price status such as unclear, additional_charge or offer');
  perform private.assert(not (coalesce((p_data->>'is_published')::boolean,false) and current_kind='set' and v_price_status<>'fixed'),
    'A fixed-price record must use the fixed price status');
  v_price_display := coalesce(p_data->>'price_display',entry.price_display,'');
  perform private.assert(length(v_price_display) <= 120,'Price display text is too long');
  v_needs := coalesce((p_data->>'needs_verification')::boolean,entry.needs_verification,false);
  v_note := coalesce(p_data->>'public_note',entry.public_note,'');
  perform private.assert(length(v_note) <= 300,'Public note is too long');
  insert into private.canteen_menu_entries(offering_id,price_record_id,source_label,source_kind,source_observed_on,photo_key,display_order,is_published,
      price_status,price_display,needs_verification,public_note)
    values(p_offering_id,p_price_record_id,btrim(p_data->>'source_label'),coalesce(p_data->>'source_kind',entry.source_kind,'photograph'),nullif(p_data->>'source_observed_on','')::date,
      nullif(p_data->>'photo_key',''),coalesce((p_data->>'display_order')::smallint,0),coalesce((p_data->>'is_published')::boolean,false),
      v_price_status,v_price_display,v_needs,v_note)
    on conflict(offering_id) do update set price_record_id=excluded.price_record_id,source_label=excluded.source_label,source_kind=excluded.source_kind,
      source_observed_on=excluded.source_observed_on,photo_key=excluded.photo_key,display_order=excluded.display_order,
      is_published=excluded.is_published,price_status=excluded.price_status,price_display=excluded.price_display,
      needs_verification=excluded.needs_verification,public_note=excluded.public_note,version=canteen_menu_entries.version+1
    returning jsonb_build_object('offering_id',offering_id,'version',version) into result;
  perform private.audit('menu.publish','canteen_menu_entries',p_offering_id::text,p_reason,
    jsonb_build_object('price_record_id',p_price_record_id,'is_published',p_data->'is_published','source_kind',coalesce(p_data->>'source_kind',entry.source_kind,'photograph'),
      'price_status',v_price_status,'needs_verification',v_needs),null);
  return private.request_finish('save_menu_entry',p_request_id,payload,result);
end $$;

create or replace function public.get_canteen_menu_comparisons(p_filters jsonb default '{}') returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  cafes jsonb; first_id uuid; second_id uuid; result jsonb; budget numeric;
  page_number integer := coalesce((p_filters->>'page')::integer,1);
  page_size integer := coalesce((p_filters->>'page_size')::integer,12);
begin
  perform private.check_keys(p_filters,array['query','category','canteen','compare_with','budget','sort','page','page_size']);
  perform private.assert(page_number between 1 and 100000 and page_size between 1 and 48
    and length(coalesce(p_filters->>'query','')) <= 160,'Invalid search parameters');
  perform private.assert(coalesce(p_filters->>'sort','lowest') in ('lowest','highest','difference'),'Invalid sort order');
  if nullif(p_filters->>'budget','') is not null then
    perform private.assert(p_filters->>'budget' ~ '^[0-9]{1,8}(\.[0-9]{1,2})?$','Budget must be a non-negative INR amount with at most two decimal places');
    budget := (p_filters->>'budget')::numeric;
  end if;
  select coalesce(jsonb_agg(jsonb_build_object('id',c.id,'name',c.name) order by c.key,c.id),'[]'::jsonb)
    into cafes from public.canteens c where exists(select 1 from private.published_canteen_menu e where e.canteen_id=c.id);
  first_id := coalesce(nullif(p_filters->>'canteen','')::uuid,(cafes->0->>'id')::uuid);
  second_id := nullif(p_filters->>'compare_with','')::uuid;
  if second_id is null then
    select (value->>'id')::uuid into second_id from jsonb_array_elements(cafes) where (value->>'id')::uuid <> first_id limit 1;
  end if;
  perform private.assert(first_id is null or second_id is null or first_id <> second_id,'Choose two different cafés');

  with matched as materialized (
    select a.menu_item_id as id,a.name,a.variant,a.serving_quantity,a.unit_code as unit,a.portion_spec as portion,
      category.id as category_id,category.name as category,a.currency,
      least(a.amount,b.amount) as lowest_price,greatest(a.amount,b.amount) as highest_price,abs(a.amount-b.amount) as difference,
      private.norm(a.name || ' ' || a.variant || ' ' || category.name || ' ' || a.category || ' ' || b.category
        || ' ' || a.canteen_item_label || ' ' || b.canteen_item_label) as search_text,
      jsonb_build_array(
        jsonb_build_object('id',a.offering_id,'canteen_id',a.canteen_id,'canteen_name',ca.name,'amount',a.amount,
          'is_lowest',a.amount <= b.amount,'difference',a.amount-least(a.amount,b.amount),
          'source_kind',a.source_kind,'source_label',a.source_label,'source_observed_on',a.source_observed_on,'updated_at',a.updated_at),
        jsonb_build_object('id',b.offering_id,'canteen_id',b.canteen_id,'canteen_name',cb.name,'amount',b.amount,
          'is_lowest',b.amount <= a.amount,'difference',b.amount-least(a.amount,b.amount),
          'source_kind',b.source_kind,'source_label',b.source_label,'source_observed_on',b.source_observed_on,'updated_at',b.updated_at)
      ) as offers
    from private.published_canteen_menu a
    join private.published_canteen_menu b on b.menu_item_id=a.menu_item_id and b.currency=a.currency
    join public.canteens ca on ca.id=a.canteen_id join public.canteens cb on cb.id=b.canteen_id
    join public.menu_items item on item.id=a.menu_item_id join public.food_categories category on category.id=item.food_category_id
    where a.canteen_id=first_id and b.canteen_id=second_id
      and a.amount is not null and b.amount is not null and a.price_status='fixed' and b.price_status='fixed'
      and a.price_event_kind='set' and b.price_event_kind='set'
      and (select count(*) from private.published_canteen_menu x where x.canteen_id=a.canteen_id and x.menu_item_id=a.menu_item_id)=1
      and (select count(*) from private.published_canteen_menu x where x.canteen_id=b.canteen_id and x.menu_item_id=b.menu_item_id)=1
  ), filtered as materialized (
    select * from matched where (nullif(p_filters->>'category','') is null or category_id=(p_filters->>'category')::uuid)
      and (private.norm(p_filters->>'query')='' or search_text like private.pattern(p_filters->>'query'))
      and (budget is null or lowest_price <= budget)
  ), paged as (
    select * from filtered order by
      case when coalesce(p_filters->>'sort','lowest')='lowest' then lowest_price end asc,
      case when p_filters->>'sort'='highest' then lowest_price end desc,
      case when p_filters->>'sort'='difference' then difference end desc,private.norm(name),id
      offset (page_number-1)*page_size limit page_size
  ) select jsonb_build_object('canteens',cafes,
    'first_canteen',(select value from jsonb_array_elements(cafes) where (value->>'id')::uuid=first_id),
    'second_canteen',(select value from jsonb_array_elements(cafes) where (value->>'id')::uuid=second_id),
    'categories',coalesce((select jsonb_agg(to_jsonb(c) order by c.name,c.id) from
      (select category_id as id,category as name,count(*) as item_count from matched group by category_id,category) c),'[]'::jsonb),
    'total',(select count(*) from filtered),'page',page_number,'page_size',page_size,
    'items',coalesce((select jsonb_agg(to_jsonb(p)-'search_text' order by
      case when coalesce(p_filters->>'sort','lowest')='lowest' then lowest_price end asc,
      case when p_filters->>'sort'='highest' then lowest_price end desc,
      case when p_filters->>'sort'='difference' then difference end desc,private.norm(name),id) from paged p),'[]'::jsonb)) into result;
  return result;
end $$;

-- Admin price management may intentionally replace a fixed amount with an
-- unpriced record (without inventing a number) or withdraw it.
create or replace function public.admin_record_price(p_offering_id uuid, p_event_kind text, p_amount text, p_expected_price_id uuid,
  p_corrects_price_id uuid, p_reason text, p_request_id uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare o public.canteen_offerings; current_id uuid; result jsonb;
  payload jsonb := jsonb_build_object('offering',p_offering_id,'event',p_event_kind,'amount',p_amount,'expected',p_expected_price_id,'corrects',p_corrects_price_id,'reason',p_reason);
begin
  perform pg_advisory_xact_lock_shared(hashtextextended('iust.taxonomy',0));
  perform private.require_admin();
  result := private.request_begin('record_price',p_request_id,payload); if result is not null then return result; end if;
  select * into o from public.canteen_offerings where id = p_offering_id for update;
  perform private.assert(o.id is not null and private.management_origin(o.seed_batch_id),'Offering is not available','42501');
  perform private.assert(length(btrim(p_reason)) between 1 and 500,'Add a source or change reason');
  perform private.assert(p_event_kind in ('set','withdraw','unpriced'),'Unknown price event');
  perform private.assert((p_event_kind = 'set' and p_amount ~ '^[0-9]{1,8}(\.[0-9]{1,2})?$')
    or (p_event_kind in ('withdraw','unpriced') and p_amount is null),'Price must be a non-negative INR amount with at most two decimal places');
  select id into current_id from private.price_records where offering_id = o.id order by recorded_at desc,sequence desc limit 1;
  perform private.assert(current_id is not distinct from p_expected_price_id,'The current price changed. Reload the history.','PT409');
  perform private.assert(p_corrects_price_id is null or p_corrects_price_id = current_id,'A correction must reference the current price of this offering');
  insert into private.price_records(offering_id,event_kind,amount,recorded_by,corrects_price_id,source_note,request_id,seed_batch_id)
    values(o.id,p_event_kind,p_amount::numeric,auth.uid(),p_corrects_price_id,p_reason,p_request_id,o.seed_batch_id)
    returning jsonb_build_object('id',id,'recorded_at',recorded_at) into result;
  perform private.audit('price.' || p_event_kind,'price_records',result->>'id',p_reason,jsonb_build_object('offering_id',o.id,'corrects',p_corrects_price_id),o.seed_batch_id);
  return private.request_finish('record_price',p_request_id,payload,result);
end $$;

create or replace function private.current_offerings() returns table (
  offering_id uuid, canteen_id uuid, canteen_name text, menu_item_id uuid, item_name text, variant text,
  category_id uuid, category_name text, serving_quantity numeric, unit_code text, portion_spec text,
  currency text, amount numeric, price_record_id uuid, verification_id uuid, recorded_at timestamptz,
  verified_at timestamptz, verification_event_at timestamptz, status text, is_sample boolean, seed_batch_id uuid
)
language sql stable security definer set search_path = '' as $$
  select o.id,c.id,c.name,m.id,m.name,m.variant,fc.id,fc.name,m.serving_quantity,m.unit_code,m.portion_spec,o.currency,
    r.amount,r.id,v.id,r.recorded_at,case when v.decision = 'verified' then v.observed_at end,v.recorded_at,
    case
      when not o.is_active or not c.is_active or not m.is_active or not fc.is_active then 'retired'
      when not o.is_available then 'unavailable'
      when o.availability_checked_at < now() - make_interval(days => cfg.stale_after_days) then 'availability_stale'
      when r.id is null then 'missing'
      when r.event_kind = 'withdraw' then 'withdrawn'
      when r.event_kind = 'unpriced' then 'unpriced'
      when not private.compatible_origin(o.seed_batch_id,r.seed_batch_id) then 'unverified'
      when v.id is null or not private.compatible_origin(r.seed_batch_id,v.seed_batch_id) then 'unverified'
      when v.decision = 'revoked' then 'revoked'
      when a.id is null or a.state <> 'ready' or a.purpose <> 'price_evidence' or not private.compatible_origin(v.seed_batch_id,a.seed_batch_id) then 'evidence_missing'
      when v.observed_at > now() then 'unverified'
      when v.observed_at < now() - make_interval(days => cfg.stale_after_days) then 'stale'
      when not m.is_comparable then 'incomparable'
      else 'eligible'
    end,o.seed_batch_id is not null,o.seed_batch_id
  from public.canteen_offerings o join public.canteens c on c.id = o.canteen_id
  join public.menu_items m on m.id = o.menu_item_id join public.food_categories fc on fc.id = m.food_category_id
  cross join private.instance_config cfg
  left join lateral (select * from private.price_records r where r.offering_id = o.id order by r.recorded_at desc,r.sequence desc limit 1) r on true
  left join lateral (select * from private.price_verifications v where v.price_record_id = r.id order by v.recorded_at desc,v.sequence desc limit 1) v on true
  left join private.assets a on a.id = v.evidence_asset_id
  where cfg.singleton and private.origin_allowed(o.seed_batch_id) and private.compatible_origin(o.seed_batch_id,c.seed_batch_id)
    and private.compatible_origin(o.seed_batch_id,m.seed_batch_id) and private.compatible_origin(o.seed_batch_id,fc.seed_batch_id)
$$;

revoke execute on function private.guard_menu_entry() from public,anon,authenticated;
revoke execute on function private.current_offerings() from public,anon,authenticated;

create or replace function public.get_admin_snapshot(p_section text default 'overview', p_filters jsonb default '{}') returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare result jsonb; page_number integer := coalesce((p_filters->>'page')::integer,1);
begin
  perform private.assert(private.has_role('admin'),'Administrator permission required','42501');
  perform private.check_keys(p_filters,array['query','status','page']);
  perform private.assert(page_number between 1 and 100000 and length(coalesce(p_filters->>'query','')) <= 160,'Invalid filters');
  if p_section = 'overview' then
    return jsonb_build_object('registered_users',(select count(*) from private.account_controls where private.management_origin(seed_batch_id)),
      'published_profiles',(select count(*) from public.profiles where private.profile_visible(id) and private.management_origin(seed_batch_id)),
      'pending_profiles',(select count(*) from private.profile_moderation m join public.profiles p on p.id = m.profile_id where m.status = 'pending' and private.management_origin(p.seed_batch_id)),
      'deletion_requests',(select count(*) from private.account_controls where close_requested_at is not null and private.management_origin(seed_batch_id)),
      'active_canteens',(select count(*) from public.canteens where is_active and private.management_origin(seed_batch_id)),
      'food_items',(select count(*) from public.menu_items where is_active and private.management_origin(seed_batch_id)),
      'prices_requiring_verification',(select count(*) from private.current_offerings() where status in ('missing','unverified','revoked','stale','evidence_missing','availability_stale','unpriced') and private.management_origin(seed_batch_id)),
      'open_reports',(select count(*) from private.moderation_reports r where status = 'open' and target_subject <> auth.uid()
        and reporter_id is distinct from auth.uid() and private.management_origin(r.seed_batch_id)
        and (private.caller_batch() is null or exists(select 1 from private.account_controls where user_id = r.target_subject and private.management_origin(seed_batch_id)))));
  elsif p_section = 'profiles' then
    with filtered as materialized (
      select c.*,u.email,p.display_name,p.write_version,m.status as moderation_status,m.staff_note as moderation_note
      from private.account_controls c join auth.users u on u.id = c.user_id left join public.profiles p on p.id = c.user_id
      left join private.profile_moderation m on m.profile_id = c.user_id
      where private.management_origin(c.seed_batch_id) and private.norm(coalesce(p.display_name,'') || ' ' || u.email || ' ' || c.user_id::text) like private.pattern(p_filters->>'query')
        and (coalesce(p_filters->>'status','') in ('','all') or
          (p_filters->>'status' = 'deletion' and c.close_requested_at is not null) or
          (p_filters->>'status' = 'suspended' and c.account_status = 'suspended') or
          (p_filters->>'status' = 'eligibility' and c.eligibility_status = 'pending') or m.status = p_filters->>'status')
    ), paged as (select * from filtered order by created_at desc,user_id offset (page_number - 1) * 20 limit 20)
    select jsonb_build_object('total',(select count(*) from filtered),'items',coalesce((select jsonb_agg(jsonb_build_object('user_id',user_id,'email',email,
      'account_status',account_status,'eligibility_status',eligibility_status,'eligibility_basis',eligibility_basis,'account_version',version,
      'deletion_requested_at',close_requested_at,'owner_reason',owner_reason,'staff_note',staff_note,'moderation_note',moderation_note,
      'is_sample',seed_batch_id is not null,'profile',private.profile_json(user_id,true)) order by created_at desc,user_id) from paged),'[]'::jsonb)) into result;
  elsif p_section = 'prices' then
    with filtered as materialized (select * from private.current_offerings() where private.management_origin(seed_batch_id)
      and private.norm(canteen_name || ' ' || item_name) like private.pattern(p_filters->>'query')
      and (coalesce(p_filters->>'status','') in ('','all') or status = p_filters->>'status')),
    paged as (select * from filtered order by item_name,canteen_name,offering_id offset (page_number - 1) * 20 limit 20)
    select jsonb_build_object('total',(select count(*) from filtered),'items',coalesce((select jsonb_agg(to_jsonb(p) - 'seed_batch_id' order by item_name,canteen_name,offering_id) from paged p),'[]'::jsonb)) into result;
  elsif p_section = 'reports' then
    with filtered as materialized (select * from private.moderation_reports r where private.management_origin(r.seed_batch_id) and r.target_subject <> auth.uid()
       and r.reporter_id is distinct from auth.uid()
      and (private.caller_batch() is null or exists(select 1 from private.account_controls where user_id = r.target_subject and private.management_origin(seed_batch_id)))
      and (coalesce(p_filters->>'status','') in ('','all') or status = p_filters->>'status')),
    paged as (select * from filtered order by created_at desc,id offset (page_number - 1) * 20 limit 20)
    select jsonb_build_object('total',(select count(*) from filtered),'items',coalesce((select jsonb_agg(to_jsonb(p) - 'reporter_id' - 'seed_batch_id' - 'request_id' order by created_at desc,id) from paged p),'[]'::jsonb)) into result;
  elsif p_section = 'skill_requests' then
    with filtered as materialized (select * from private.skill_requests where private.management_origin(seed_batch_id)
      and (coalesce(p_filters->>'status','') in ('','all') or status = p_filters->>'status')),
    paged as (select * from filtered order by created_at desc,id offset (page_number - 1) * 20 limit 20)
    select jsonb_build_object('total',(select count(*) from filtered),'items',coalesce((select jsonb_agg(to_jsonb(p) - 'requester_id' - 'seed_batch_id' - 'request_id' order by created_at desc,id) from paged p),'[]'::jsonb)) into result;
  elsif p_section = 'audit' then
    with filtered as materialized (select * from private.admin_audit_log where private.management_origin(seed_batch_id)
      and private.norm(action || ' ' || target_table) like private.pattern(p_filters->>'query')),
    paged as (select * from filtered order by occurred_at desc,id offset (page_number - 1) * 20 limit 20)
    select jsonb_build_object('total',(select count(*) from filtered),'items',coalesce((select jsonb_agg(to_jsonb(p) - 'seed_batch_id' order by occurred_at desc,id) from paged p),'[]'::jsonb)) into result;
  else raise exception 'Unknown administrator section';
  end if;
  return result;
end $$;
grant execute on function public.get_admin_snapshot(text,jsonb) to authenticated;
grant execute on function public.get_canteen_menu(jsonb) to anon,authenticated;
grant execute on function public.admin_save_menu_entry(uuid,uuid,jsonb,bigint,text,uuid) to authenticated;
grant execute on function public.admin_record_price(uuid,text,text,uuid,uuid,text,uuid) to authenticated;
revoke all on function public.get_canteen_menu_comparisons(jsonb) from public;
grant execute on function public.get_canteen_menu_comparisons(jsonb) to anon,authenticated;
