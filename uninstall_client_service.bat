@echo off
chcp 65001 >nul
echo ============================================================
echo   DESINSTALAÇÃO DO SERVIÇO - CLIENTE
echo ============================================================
echo.

REM Verifica se está executando como administrador
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Este script precisa ser executado como Administrador!
    pause
    exit /b 1
)

echo Parando serviço...
python client_service.py stop

echo Removendo serviço...
python client_service.py remove

echo.
echo Serviço desinstalado com sucesso!
echo.
pause

