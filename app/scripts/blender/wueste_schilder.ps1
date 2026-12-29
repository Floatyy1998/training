# Aufruf: powershell -File wueste_schilder.ps1 wueste_schilder.json <Ordner mit den Schriften .ttf> <Zielordner = WUESTE_VORBILD>
# Zeichnet jedes Ladenschild als eigenes Bild. Windows verbindet die arabischen Buchstaben richtig (Uniscribe); die Schriften sind frei (SIL OFL)
param([string]$json,[string]$schrift,[string]$ziel)
Add-Type -AssemblyName System.Drawing
$C=[System.Drawing.Color]; $sig=Get-Content $json -Raw -Encoding UTF8 | ConvertFrom-Json; $pf=@{}; $pc=@{}
function Hol-Schrift($n){ if(-not $pf[$n]){ $p=New-Object System.Drawing.Text.PrivateFontCollection; $p.AddFontFile((Join-Path $schrift "$n.ttf")); $pc[$n]=$p; $pf[$n]=$p.Families[0] }; $pf[$n] }
function Pinsel($a,$d=0,$al=255){ New-Object System.Drawing.SolidBrush ($C::FromArgb($al,[math]::Max(0,[math]::Min(255,$a[0]+$d)),[math]::Max(0,[math]::Min(255,$a[1]+$d)),[math]::Max(0,[math]::Min(255,$a[2]+$d)))) }
function Setz-Text($g,$text,$fam,[single]$fett,[single]$x,[single]$y,[single]$w,[single]$h,$farbe,$schatten){
  $f=New-Object System.Drawing.StringFormat; $f.FormatFlags=[System.Drawing.StringFormatFlags]::DirectionRightToLeft -bor [System.Drawing.StringFormatFlags]::NoWrap -bor [System.Drawing.StringFormatFlags]::NoClip
  $stil=0; if(-not $fam.IsStyleAvailable([System.Drawing.FontStyle]::Regular)){ $stil=1 }; $p=New-Object System.Drawing.Drawing2D.GraphicsPath ([System.Drawing.Drawing2D.FillMode]::Winding); $p.AddString($text,$fam,$stil,[single]200,(New-Object System.Drawing.PointF 0,0),$f); $b=$p.GetBounds()
  $s=[math]::Min($w/$b.Width,$h/$b.Height); $sx=[math]::Min($w/$b.Width,$s*1.25); $m=New-Object System.Drawing.Drawing2D.Matrix; $m.Translate($x+($w-$b.Width*$sx)/2,$y+($h-$b.Height*$s)/2); $m.Scale($sx,$s); $m.Translate(-$b.X,-$b.Y); $p.Transform($m)
  if($schatten -ne 0){ $q=$p.Clone(); $v=New-Object System.Drawing.Drawing2D.Matrix; $v.Translate(4,5); $q.Transform($v); $br=New-Object System.Drawing.SolidBrush ($C::FromArgb(120,0,0,0)); $g.FillPath($br,$q) }
  $g.FillPath((Pinsel $farbe),$p); if($fett -gt 0){ $pe=New-Object System.Drawing.Pen ($C::FromArgb($farbe[0],$farbe[1],$farbe[2])),([single]($fett*$h/140)); $pe.LineJoin='Round'; $g.DrawPath($pe,$p) } }
foreach($s in $sig){ $l=[bool]$s.l; $w= if($s.w){$s.w}else{1200}; $h= if($s.h){$s.h}elseif($l){600}else{200}
  $o=New-Object System.Drawing.Bitmap $w,$h,([System.Drawing.Imaging.PixelFormat]::Format24bppRgb); $g=[System.Drawing.Graphics]::FromImage($o); $g.SmoothingMode='AntiAlias'; $g.PixelOffsetMode='HighQuality'
  $v=New-Object System.Drawing.Drawing2D.LinearGradientBrush (New-Object System.Drawing.Rectangle 0,0,$w,$h),$C::FromArgb($s.g[0],$s.g[1],$s.g[2]),$C::FromArgb($s.g2[0],$s.g2[1],$s.g2[2]),90; $g.FillRectangle($v,0,0,$w,$h)
  if($s.s -eq 'holz'){ $z=New-Object System.Random ([int]$w+$s.k.Length*7); if($l){ for($x=0;$x -lt $w;$x+=88){ $d=$z.Next(-9,9); $g.FillRectangle((Pinsel $s.g $d 150),$x,0,86,$h); $g.FillRectangle((Pinsel @(12,10,8) 0 150),$x+85,0,3,$h) } } else { for($y=0;$y -lt $h;$y+=67){ $d=$z.Next(-9,9); $g.FillRectangle((Pinsel $s.g $d 150),0,$y,$w,65); $g.FillRectangle((Pinsel @(12,10,8) 0 130),0,$y+65,$w,2) } } }
  if($s.s -eq 'kachel'){ for($x=0;$x -lt $w;$x+=100){ $g.FillRectangle((Pinsel @(150,146,134) 0 200),$x,0,2,$h) }; for($y=0;$y -lt $h;$y+=100){ $g.FillRectangle((Pinsel @(150,146,134) 0 200),0,$y,$w,2) } }
  $st=New-Object System.Drawing.Pen ($C::FromArgb($s.r[0],$s.r[1],$s.r[2])),5; $sd=New-Object System.Drawing.Pen ($C::FromArgb($s.r[0],$s.r[1],$s.r[2])),2
  if(-not $l){ $g.DrawRectangle($st,9,9,$w-18,$h-18); $g.DrawRectangle($sd,18,18,$w-36,$h-36) } else { $sb=New-Object System.Drawing.Pen ($C::FromArgb($s.r[0],$s.r[1],$s.r[2])),14; $g.DrawEllipse($sb,16,16,$w-32,$h*2-32); $g.DrawLine($sb,0,$h-8,$w,$h-8) }
  $fo=Hol-Schrift $s.f; $fu=Hol-Schrift $s.fu; $duenn='Cairo','Changa','ElMessiri','ReemKufi'; $bo=[int]($duenn -contains $s.f)*9; $bu=[int]($duenn -contains $s.fu)*6
  if($l){ Setz-Text $g $s.o $fo $bo 290 150 620 215 $s.t 1; Setz-Text $g $s.u $fu $bu 270 420 660 110 $s.tu 1 }
  elseif(-not $s.u){ Setz-Text $g $s.o $fo $bo ($w*.09) ($h*.17) ($w*.82) ($h*.66) $s.t 0 }
  else { $x0=0
    if($s.z -eq 'mond'){ $g.FillEllipse((Pinsel $s.t),46,40,120,120); $g.FillEllipse((Pinsel $s.g),80,46,104,104); $x0=130 }
    if($s.z -eq 'frucht'){ $q=@(@(60,120,220,90,20),@(112,112,200,30,26),@(164,124,240,150,30),@(86,72,110,160,40),@(138,68,226,60,36)); foreach($e in $q){ $g.FillEllipse((Pinsel @($e[2],$e[3],$e[4])),$e[0]-28,$e[1]-28,58,56); $g.FillEllipse((Pinsel @(255,255,255) 0 90),$e[0]-16,$e[1]-20,16,12) }; $x0=150 }
    Setz-Text $g $s.o $fo $bo ($w*.53) 29 ($w*.43) 142 $s.t 1; Setz-Text $g $s.u $fu $bu ($x0+50) 58 ($w*.45-$x0) 88 $s.tu 0 }
  $g.Dispose(); $o.Save((Join-Path $ziel ("s_"+$s.k+".png")),[System.Drawing.Imaging.ImageFormat]::Png); $o.Dispose() }
"$($sig.Count) Schilder"
