@echo off
:: ============================================================================
# VGP v138 - Iniciar servidores de IA gratuita
# ============================================================================

echo [1/4] Verificando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python no encontrado
    pause
    exit /b 1
)

echo [2/4] Iniciando llm4free server (puerto 8000)...
start "llm4free" /b python -m llm4free.server --host 0.0.0.0 --port 8000 --provider auto --drop-auth-providers
timeout /t 5 >nul

echo [3/4] Iniciando free-llm-router (puerto 17498)...
start "free-llm-router" /b python -m free_llm_router.main --host 0.0.0.0 --port 17498
timeout /t 5 >nul

echo [4/4] Verificando conectividad...
python -c "import urllib.request; print('llm4free:', end=' '); urllib.request.urlopen('http://localhost:8000/health', timeout=5); print('OK')" 2>nul || echo "llm4free: no responde (se usará fallback local)"
python -c "import urllib.request; print('free-llm-router:', end=' '); urllib.request.urlopen('http://localhost:17498/health', timeout=5); print('OK')" 2>nul || echo "free-llm-router: no responde (se usará fallback local)"

echo.
echo ============================================================================
echo Servidores IA gratuitos iniciados.
echo - llm4free:  http://localhost:8000
echo - free-llm-router: http://localhost:17498
echo ============================================================================
pause