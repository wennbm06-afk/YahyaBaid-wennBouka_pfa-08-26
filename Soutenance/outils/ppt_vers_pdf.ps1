# Exporte une présentation PowerPoint en PDF (contrôle visuel). Usage : powershell -File ppt_vers_pdf.ps1 <chemin.pptx>
param([string]$Pptx)
$Pptx = (Resolve-Path $Pptx).Path
$Pdf = [System.IO.Path]::ChangeExtension($Pptx, ".pdf")
$pp = New-Object -ComObject PowerPoint.Application
try {
  $pres = $pp.Presentations.Open($Pptx, $true, $false, $false)   # lecture seule, sans fenêtre
  $pres.SaveAs($Pdf, 32)                                            # 32 = PDF
  $pres.Close()
} finally {
  $pp.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pp) | Out-Null
}
"pdf : $Pdf"
