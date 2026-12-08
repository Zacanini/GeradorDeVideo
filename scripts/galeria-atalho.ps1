# Cria o atalho "Galeria Palito" na Área de Trabalho e no Menu Iniciar.
# Duplo clique abre a galeria sem janela de terminal; ela fecha sozinha ~3 min depois que a aba é fechada.
$raiz = Split-Path -Parent $PSScriptRoot
$py = (Get-Command python -ErrorAction Stop).Source
$pyw = Join-Path (Split-Path $py) 'pythonw.exe'
if (-not (Test-Path $pyw)) { $pyw = (Get-Command pythonw -ErrorAction Stop).Source }
$icone = Join-Path $raiz '.data\galeria.ico'
$destinos = @(
  [Environment]::GetFolderPath('Desktop'),
  (Join-Path ([Environment]::GetFolderPath('StartMenu')) 'Programs')
)
$sh = New-Object -ComObject WScript.Shell
foreach ($d in $destinos) {
  $lnk = $sh.CreateShortcut((Join-Path $d 'Galeria Palito.lnk'))
  $lnk.TargetPath = $pyw
  $lnk.Arguments = '"' + (Join-Path $raiz 'scripts\galeria.py') + '" --auto-fechar'
  $lnk.WorkingDirectory = $raiz
  $lnk.Description = 'Prévias e vídeos finais do Universo Palito'
  if (Test-Path $icone) { $lnk.IconLocation = $icone }
  $lnk.Save()
  Write-Output "Atalho criado: $(Join-Path $d 'Galeria Palito.lnk')"
}
