@echo off
chcp 65001 >nul
title Instalando Dependencias Python - Gueiros
color 0E

echo ============================================================
echo   INSTALANDO DEPENDENCIAS PYTHON
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/2] Verificando Python...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Python nao esta instalado ou nao esta no PATH!
    pause
    exit /b 1
)
python --version
echo [OK] Python encontrado!
echo.

echo [2/2] Instalando dependencias...
python -m pip install --upgrade pip --quiet
python -m pip install -r requirements.txt --quiet
if %errorLevel% neq 0 (
    echo [ERRO] Falha ao instalar dependencias!
    pause
    exit /b 1
)
echo [OK] Dependencias instaladas com sucesso!
echo.
pause

