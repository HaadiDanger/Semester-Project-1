-- Present one public menu card per dish: size, portion or variant listings that
-- share a canteen, menu section and normalized dish name become options on one
-- card. Every underlying published offering row is preserved and still returned
-- inside the card's options array. The same dish name in different sections
-- remains separate (for example a burger and a pizza sharing a name).

create or replace view private.published_canteen_menu_cards as
  select
    e.canteen_id,
    e.canteen_key,
    e.canteen_name,
    e.food_category_id,
    e.category,
    min(e.category_order) as category_order,
    (array_agg(e.offering_id order by e.display_order, e.offering_id))[1] as id,
    min(e.display_order) as display_order,
    (array_agg(e.display_name order by e.display_order, e.offering_id))[1] as name,
    (array_agg(e.variant order by e.display_order, e.offering_id))[1] as variant,
    min(e.amount) filter (where e.amount is not null) as amount,
    max(e.amount) filter (where e.amount is not null) as max_amount,
    (array_agg(e.currency order by e.display_order, e.offering_id))[1] as currency,
    (array_agg(e.serving_quantity order by e.display_order, e.offering_id))[1] as serving_quantity,
    (array_agg(e.unit_code order by e.display_order, e.offering_id))[1] as unit_code,
    (array_agg(e.portion_spec order by e.display_order, e.offering_id))[1] as portion_spec,
    count(*) as option_count,
    case
      when count(*) = 1 then min(e.price_status)
      when bool_or(e.amount is not null) then 'fixed'
      when min(e.price_status) = max(e.price_status) then min(e.price_status)
      else 'varies'
    end as price_status,
    case
      when min(e.price_display) = max(e.price_display) then min(e.price_display)
      when bool_or(e.amount is not null) then ''
      else coalesce(nullif(min(e.price_display) filter (where e.price_display <> ''), ''), 'Varies by option')
    end as price_display,
    bool_or(e.needs_verification) as needs_verification,
    coalesce(array_to_string(array_agg(distinct e.public_note order by e.public_note) filter (where e.public_note <> ''), ' '), '') as public_note,
    (array_agg(e.source_label order by e.display_order, e.offering_id))[1] as source_label,
    (array_agg(e.source_kind order by e.display_order, e.offering_id))[1] as source_kind,
    (array_agg(e.source_observed_on order by e.display_order, e.offering_id))[1] as source_observed_on,
    max(e.updated_at) as updated_at,
    (array_agg(e.photo_key order by e.display_order, e.offering_id) filter (where e.photo_key is not null))[1] as photo_key,
    array_agg(private.norm(e.display_name || ' ' || e.variant || ' ' || e.canteen_item_label || ' ' || e.category || ' ' || e.canteen_name || ' ' || e.public_note) order by e.display_order, e.offering_id) as search_texts,
    jsonb_agg(jsonb_build_object(
      'id', e.offering_id,
      'variant', e.variant,
      'amount', e.amount,
      'currency', e.currency,
      'serving_quantity', e.serving_quantity,
      'unit', e.unit_code,
      'portion', e.portion_spec,
      'price_status', e.price_status,
      'price_display', e.price_display,
      'needs_verification', e.needs_verification,
      'public_note', e.public_note,
      'source_label', e.source_label,
      'source_kind', e.source_kind,
      'source_observed_on', e.source_observed_on,
      'updated_at', e.updated_at,
      'photo', private.menu_photo_json(e.photo_key)
    ) order by e.display_order, e.offering_id) as options
  from (
    select v.*, coalesce(nullif(v.canteen_item_label, ''), v.name) as display_name
    from private.published_canteen_menu v
  ) e
  group by e.canteen_id, e.canteen_key, e.canteen_name, e.food_category_id, e.category, private.norm(e.display_name);

revoke all on private.published_canteen_menu_cards from public,anon,authenticated;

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
    join (select canteen_id,count(*) as total,min(amount) as min_price,max(max_amount) as max_price,
        count(*) filter(where needs_verification) as needs_verification_count
      from private.published_canteen_menu_cards group by canteen_id) s on s.canteen_id=c.id;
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
      'cover_photo',private.menu_photo_json(c.menu_cover_photo_key),'item_count',s.total,'min_price',s.min_price,'max_price',s.max_price,
      'needs_verification_count',s.needs_verification_count,
      'updated_at',u.updated_at,'source_labels',u.source_labels,
      'source_kind',u.source_kind,'source_observed_on',u.source_observed_on)
      into cafe from public.canteens c
      join (select canteen_id,count(*) as total,min(amount) as min_price,max(max_amount) as max_price,
          count(*) filter(where needs_verification) as needs_verification_count
        from private.published_canteen_menu_cards group by canteen_id) s on s.canteen_id=c.id
      join (select canteen_id,max(e.updated_at) as updated_at,jsonb_agg(distinct e.source_label) as source_labels,
          case when count(distinct e.source_kind)=1 then min(e.source_kind) else 'mixed' end as source_kind,
          case when count(e.source_observed_on)=count(*) then min(e.source_observed_on) end as source_observed_on
        from private.published_canteen_menu e group by canteen_id) u on u.canteen_id=c.id
      where c.id=selected;
  end if;
  select coalesce(jsonb_agg(to_jsonb(t) order by t.display_order,t.name,t.id),'[]'::jsonb) into categories from
    (select g.food_category_id as id,g.category as name,min(g.category_order) as display_order,count(*) as item_count
      from private.published_canteen_menu_cards g
      where case when all_mode then (canteen_filter is null or g.canteen_id=canteen_filter) else g.canteen_id=selected end
      group by g.food_category_id,g.category) t;
  with filtered as materialized (
    select g.* from private.published_canteen_menu_cards g
      where (case when all_mode then (canteen_filter is null or g.canteen_id=canteen_filter) else g.canteen_id=selected end)
      and (nullif(p_filters->>'category','') is null or g.food_category_id=(p_filters->>'category')::uuid)
      and (private.norm(p_filters->>'query')='' or exists(select 1 from unnest(g.search_texts) t where t like private.pattern(p_filters->>'query')))
      and (budget is null or (g.amount is not null and g.amount <= budget))
  ), paged as (
    select g.*,row_number() over (order by
      case when p_filters->>'sort'='lowest' then g.amount end asc nulls last,
      case when p_filters->>'sort'='highest' then g.max_amount end desc nulls last,
      case when all_mode then g.canteen_key end asc,
      case when all_mode then g.category_order end asc,
      g.display_order,g.id) as position
    from filtered g order by
      case when p_filters->>'sort'='lowest' then g.amount end asc nulls last,
      case when p_filters->>'sort'='highest' then g.max_amount end desc nulls last,
      case when all_mode then g.canteen_key end asc,
      case when all_mode then g.category_order end asc,
      g.display_order,g.id offset (page_number-1)*page_size limit page_size
  ) select jsonb_build_object('canteens',cafes,'canteen',cafe,'categories',categories,'total',(select count(*) from filtered),
    'page',page_number,'page_size',page_size,'scope',case when all_mode then 'all' else 'cafe' end,
    'items',coalesce((select jsonb_agg(jsonb_build_object(
      'id',g.id,'canteen_id',g.canteen_id,'canteen_name',g.canteen_name,'canteen_key',g.canteen_key,
      'name',g.name,'variant',g.variant,'category',g.category,'category_id',g.food_category_id,
      'amount',g.amount,'max_amount',g.max_amount,'currency',g.currency,'serving_quantity',g.serving_quantity,'unit',g.unit_code,'portion',g.portion_spec,
      'price_status',g.price_status,'price_display',g.price_display,'needs_verification',g.needs_verification,'public_note',g.public_note,
      'source_label',g.source_label,'source_kind',g.source_kind,'source_observed_on',g.source_observed_on,'updated_at',g.updated_at,
      'photo',private.menu_photo_json(g.photo_key),'options',g.options)
      order by g.position) from paged g),'[]'::jsonb)) into result;
  return result;
end $$;

grant execute on function public.get_canteen_menu(jsonb) to anon,authenticated;
