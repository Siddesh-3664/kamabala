param([string]$Root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationCore,PresentationFramework,WindowsBase
$fontDir = Join-Path $PSScriptRoot 'fonts'
$fontUri = [Uri]::new(($fontDir.TrimEnd('\') + '\'))
$family = [System.Windows.Media.FontFamily]::new($fontUri, './#Noto Sans Kannada')
$typeface = [System.Windows.Media.Typeface]::new($family, [System.Windows.FontStyles]::Normal, [System.Windows.FontWeights]::Normal, [System.Windows.FontStretches]::Normal)
$entries = Get-Content (Join-Path $PSScriptRoot 'race_calls.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$outDir = Join-Path $Root 'game/Assets/Resources/Localization/Calls'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
foreach($lang in 1,2) {
    $prefix=if ($lang -eq 1) {'kn'} else {'tcy'}
foreach ($entry in $entries.PSObject.Properties) {
    $formatted = [System.Windows.Media.FormattedText]::new([string]$entry.Value[$lang], [Globalization.CultureInfo]::GetCultureInfo('kn-IN'), [System.Windows.FlowDirection]::LeftToRight, $typeface, 42, [System.Windows.Media.Brushes]::White, 1.0)
    if ($entry.Value.Length -gt 48) { $formatted.MaxTextWidth = 900 }
    $width = [int][Math]::Ceiling($formatted.WidthIncludingTrailingWhitespace + 16)
    $height = [int][Math]::Ceiling($formatted.Height + 16)
    $visual = [System.Windows.Media.DrawingVisual]::new()
    $drawing = $visual.RenderOpen()
    $drawing.DrawText($formatted, [System.Windows.Point]::new(8, 8))
    $drawing.Close()
    $bitmap = [System.Windows.Media.Imaging.RenderTargetBitmap]::new($width, $height, 96, 96, [System.Windows.Media.PixelFormats]::Pbgra32)
    $bitmap.Render($visual)
    $encoder = [System.Windows.Media.Imaging.PngBitmapEncoder]::new()
    $encoder.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($bitmap))
    $stream = [IO.File]::Create((Join-Path $outDir "$prefix-$($entry.Name).png"))
    try { $encoder.Save($stream) } finally { $stream.Dispose() }
    Write-Output "$prefix-$($entry.Name) $width x $height"
}
}
$visual=[System.Windows.Media.DrawingVisual]::new()
$draw=$visual.RenderOpen()
$draw.DrawRectangle([System.Windows.Media.SolidColorBrush]::new([System.Windows.Media.Color]::FromRgb(15,33,34)),$null,[System.Windows.Rect]::new(0,0,1200,780))
$y=14
foreach($key in @("Kannada","Tulu (draft)")) {
    $x=if ($key -eq "Kannada") {20} else {625}
    $t=[System.Windows.Media.FormattedText]::new($key,[Globalization.CultureInfo]::InvariantCulture,[System.Windows.FlowDirection]::LeftToRight,[System.Windows.Media.Typeface]::new('Segoe UI'),24,[System.Windows.Media.Brushes]::Gold,1.0)
    $draw.DrawText($t,[System.Windows.Point]::new($x,$y))
}
$y=62
foreach ($entry in $entries.PSObject.Properties) {
    foreach($prefix in 'kn','tcy') {
        $x=if ($prefix -eq 'kn') {20} else {625}
        $img=[System.Windows.Media.Imaging.BitmapImage]::new([Uri]::new((Join-Path $outDir "$prefix-$($entry.Name).png")))
        $draw.DrawImage($img,[System.Windows.Rect]::new($x,$y,$img.PixelWidth*.7,$img.PixelHeight*.7))
    }
    $y+=58
}
$draw.Close()
$bmp=[System.Windows.Media.Imaging.RenderTargetBitmap]::new(1200,780,96,96,[System.Windows.Media.PixelFormats]::Pbgra32)
$bmp.Render($visual)
$png=[System.Windows.Media.Imaging.PngBitmapEncoder]::new()
$png.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($bmp))
$f=[IO.File]::Create((Join-Path $Root 'evidence/S07/officials13/captions.png'))
try { $png.Save($f) } finally { $f.Dispose() }
