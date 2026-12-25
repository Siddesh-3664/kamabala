using namespace System.Windows
using namespace System.Windows.Media
using namespace System.Windows.Media.Imaging
$ErrorActionPreference='Stop'
Add-Type -AssemblyName PresentationCore,PresentationFramework,WindowsBase
$dir=(Resolve-Path "$PSScriptRoot/../../evidence/S07/rivals14").Path
$results=Get-Content "$dir/rivals.log"
$visual=[DrawingVisual]::new()
$drawing=$visual.RenderOpen()
function Paint-Panel($x,$y,$w,$h,$hex){
 $drawing.DrawRectangle([Brush]$hex,$null,[Rect]::new($x,$y,$w,$h))
}
function Paint-Label($value,$x,$y,$size,$hex,$face='Segoe UI'){
 $label=[FormattedText]::new($value,[Globalization.CultureInfo]::InvariantCulture,[FlowDirection]::LeftToRight,[Typeface]::new($face),$size,[Brush]$hex,1.0)
 $drawing.DrawText($label,[Point]::new($x,$y))
}
Paint-Panel 0 0 1100 808 '#101D21'
Paint-Label 'KAMBALA   /   RIVAL TEAMS' 28 16 28 '#FFF6E3' 'Segoe UI Bold'
Paint-Label 'Blender studies     /     Simulated 150 m times in seconds' 630 27 17 '#BED1CA'
for($i=0;$i -lt 3;$i++){
 $y=74+$i*244
 $name=@('Naveen','Dinesh','Pradeep')[$i]
 $accent=@('#58DAC0','#FFDD93','#FF8B78')[$i]
 Paint-Panel 28 $y 1044 226 '#1A3035'
 $drawing.DrawImage([BitmapImage]::new([Uri]::new("$dir/$name.png")),[Rect]::new(28,$y,400,226))
 Paint-Panel 428 $y 5 226 $accent
 $rows=@($results | Where-Object {$_ -match "^[012] $i "})
 $pair=($rows[0] -split ' ')[2..4] -join ' '
 Paint-Label "0$($i+1)    /    $($name.ToUpper())" 462 ($y+14) 16 $accent 'Segoe UI Bold'
 Paint-Label $pair 460 ($y+39) 32 '#FFFFFF' 'Segoe UI Bold'
 Paint-Label @('Fast start, fades late','Steady through midcourse','Saves a final surge')[$i] 462 ($y+87) 21 '#D4DFDE'
 Paint-Panel 462 ($y+132) 578 1 '#416063'
 for($j=0;$j -lt 3;$j++){
  $x=462+$j*196
  Paint-Label @('Village Cup','District Cup','Legends Cup')[$j] $x ($y+146) 16 '#B8CFCA'
  Paint-Label (($rows[$j] -split ' ')[5].TrimEnd('s')) $x ($y+170) 24 '#FFFFFF' 'Consolas'
 }
}
$drawing.Close()
$bitmap=[RenderTargetBitmap]::new(1100,808,96,96,[PixelFormats]::Pbgra32)
$bitmap.Render($visual)
$encoder=[PngBitmapEncoder]::new()
$encoder.Frames.Add([BitmapFrame]::Create($bitmap))
$file=[IO.File]::Create("$dir/Rivals.png")
try{$encoder.Save($file)} finally{$file.Dispose()}
