param(
    [string]$Deck = (Join-Path $PSScriptRoot 'IUST-Orbit-Class-Presentation.pptx'),
    [string]$OutputDirectory = (Join-Path $PSScriptRoot 'preview'),
    [string]$LayoutCheckPath = (Join-Path $PSScriptRoot 'powerpoint-layout-check.json')
)

# Render the actual PPTX in installed Microsoft PowerPoint and inspect text bounds.
# Do not close or modify any presentations the user already has open.
$ErrorActionPreference = 'Stop'
$preview = $OutputDirectory
New-Item -ItemType Directory -Path $preview -Force | Out-Null
# PowerPoint's COM export API requires an absolute output path.
$preview = (Resolve-Path -LiteralPath $preview).Path
$app = $null
$presentation = $null
$ownedApplication = $false
try {
    try {
        $app = [Runtime.InteropServices.Marshal]::GetActiveObject('PowerPoint.Application')
    } catch {
        $app = New-Object -ComObject PowerPoint.Application
        $ownedApplication = $true
    }
    # ReadOnly, Untitled, WithWindow: open this deck in the background.
    $presentation = $app.Presentations.Open((Resolve-Path $Deck).Path, -1, 0, 0)
    $checks = @()
    foreach ($slide in $presentation.Slides) {
        $image = Join-Path $preview ('slide-{0:D2}.png' -f $slide.SlideIndex)
        $slide.Export($image, 'PNG', 1920, 1080)
        foreach ($shape in $slide.Shapes) {
            if ($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1) {
                $boundHeight = [double]$shape.TextFrame2.TextRange.BoundHeight
                $boundWidth = [double]$shape.TextFrame2.TextRange.BoundWidth
                $checks += [pscustomobject]@{
                    slide = $slide.SlideIndex
                    shape = $shape.Name
                    text = $shape.TextFrame.TextRange.Text
                    box_height_pt = [math]::Round($shape.Height, 2)
                    text_height_pt = [math]::Round($boundHeight, 2)
                    box_width_pt = [math]::Round($shape.Width, 2)
                    text_width_pt = [math]::Round($boundWidth, 2)
                    overflow = ($boundHeight -gt $shape.Height + 1.5 -or $boundWidth -gt $shape.Width + 1.5)
                }
            }
        }
    }
    $checks | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 $LayoutCheckPath
    $overflow = @($checks | Where-Object { $_.overflow })
    [pscustomobject]@{ slides = $presentation.Slides.Count; rendered = $preview; text_overflows = $overflow.Count } | ConvertTo-Json
    if ($overflow.Count -gt 0) {
        $overflow | Select-Object slide, shape, text, box_height_pt, text_height_pt, box_width_pt, text_width_pt | Format-Table -Wrap
    }
} finally {
    if ($null -ne $presentation) { $presentation.Close() }
    if ($ownedApplication -and $null -ne $app -and $app.Presentations.Count -eq 0) { $app.Quit() }
    if ($null -ne $presentation) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($presentation) }
    if ($null -ne $app) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app) }
}
