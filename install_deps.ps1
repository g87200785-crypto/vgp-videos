<# 
================================================================================
install_deps.ps1
Autor: Cline
Descripción: Instala ffmpeg, Node.js y dependencias para el agente VGP v138.
Se ejecuta: PowerShell.exe -File install_deps.ps1
================================================================================
#>

Write-Host "🚀 Iniciando instalación de dependencias para VGP v138..." -ForegroundColor Cyan

# 1️⃣ Instalar ffmpeg si no existe
if (-not (ffmpeg -version 2>$null | Select-String "ffmpeg")) {
    Write-Host "ffmpeg no encontrado. Instalando con winget..." -ForegroundColor Yellow
    winget install --id Gyan.FFmpeg --source winget -e --accept-package-agreements --accept-source-agreements
} else {
    Write-Host "✅ ffmpeg ya está instalado." -ForegroundColor Green
}

# 2️⃣ Instalar Node.js (versión 20 LTS) usando nvm o el instalador si no hay nvm
Write-Host "Configurando Node.js v20..." -ForegroundColor Yellow
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    # Descargar e instalar Node.js desde el sitio oficial (silent)
    $nodeInstaller = "$env:TEMP\NodeJS.exe"
    $nodeUrl = "https://nodejs.org/dist/v20.19.0/node-v20.19.0-x64.msi"
    Invoke-WebRequest -Uri $nodeUrl -OutFile $nodeInstaller
    Write-Host "Ejecutando instalador de Node.js..." -ForegroundColor White
    Start-Process -FilePath $nodeInstaller -ArgumentList "/quiet" -Wait
} else {
    Write-Host "✅ Node.js ya está instalado." -ForegroundColor Green
}

# 3️⃣ Instalar dependencias Node del proyecto
Write-Host "Instalando dependencias npm..." -ForegroundColor Yellow
cd "C:\Users\Guillermito\MarketingBot\venv\vgp-videos"
npm ci

# 4️⃣ Verificación final
Write-Host "Verificando instalación..." -ForegroundColor Cyan
if (ffmpeg -version 2>$null | Select-String "ffmpeg") {
    Write-Host "✅ ffmpeg: OK" -ForegroundColor Green
} else {
    Write-Host "❌ ffmpeg: FALLO" -ForegroundColor Red
}
if (Get-Command node 2>$null) {
    Write-Host "✅ Node.js: OK" -ForegroundColor Green
} else {
    Write-Host "❌ Node.js: FALLO" -ForegroundColor Red
}
Write-Host "🏁 Instalación finalizada." -ForegroundColor Cyan