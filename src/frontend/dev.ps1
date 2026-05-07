# Libère le port 5173 (anciens processus Vite en [::1] seulement → 127.0.0.1 échoue)
$ErrorActionPreference = "SilentlyContinue"
Get-NetTCPConnection -LocalPort 5173 -State Listen | ForEach-Object {
  Write-Host "Arret du process $($_.OwningProcess) sur le port 5173..."
  Stop-Process -Id $_.OwningProcess -Force
}
Set-Location $PSScriptRoot
Write-Host "Demarrage Vite (ecoute 0.0.0.0:5173)..."
npm run dev
