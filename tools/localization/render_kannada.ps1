param([string]$Root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationCore,PresentationFramework,WindowsBase
$fontDir = Join-Path $PSScriptRoot 'fonts'
$fontUri = [Uri]::new(($fontDir.TrimEnd('\') + '\'))
$family = [System.Windows.Media.FontFamily]::new($fontUri, './#Noto Sans Kannada')
$typeface = [System.Windows.Media.Typeface]::new($family, [System.Windows.FontStyles]::Normal, [System.Windows.FontWeights]::Normal, [System.Windows.FontStretches]::Normal)
$entries = Get-Content (Join-Path $PSScriptRoot 'kannada.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$outDir = Join-Path $Root 'game/Assets/Resources/Localization/kn'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$index = 0
$cases = @()
foreach ($entry in $entries.PSObject.Properties) {
    $formatted = [System.Windows.Media.FormattedText]::new([string]$entry.Value, [Globalization.CultureInfo]::GetCultureInfo('kn-IN'), [System.Windows.FlowDirection]::LeftToRight, $typeface, 42, [System.Windows.Media.Brushes]::White, 1.0)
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
    $stream = [IO.File]::Create((Join-Path $outDir "$index.png"))
    try { $encoder.Save($stream) } finally { $stream.Dispose() }
    $literal = ConvertTo-Json -InputObject ([string]$entry.Name) -Compress
    $cases += "            case $literal`: return $index;"
    $index++
}
$code = "public static class KannadaLabels`n{`n    public static int Index(string key)`n    {`n        switch (key)`n        {`n" + ($cases -join "`n") + "`n            default: return -1;`n        }`n    }`n}`n"
[IO.File]::WriteAllText((Join-Path $Root 'game/Assets/Scripts/KannadaLabels.cs'), $code, [Text.UTF8Encoding]::new($false))
Write-Output "Rendered $index Kannada labels."
