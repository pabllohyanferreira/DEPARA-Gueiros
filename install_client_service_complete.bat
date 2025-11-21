@echo off
chcp 65001 >nul
title Instalando Servico Cliente - Gueiros
color 0B

echo ============================================================
echo   INSTALACAO DO SERVICO - CLIENTE DE SINCRONIZACAO
echo ============================================================
echo.

REM Verifica se está executando como administrador
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Este script precisa ser executado como Administrador!
    echo Clique com botao direito e selecione "Executar como administrador"
    echo.
    pause
    exit /b 1
)

cd /d "%~dp0"

echo [1/5] Verificando Python...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Python nao esta instalado ou nao esta no PATH!
    echo Por favor, instale o Python 3.12 primeiro.
    echo.
    pause
    exit /b 1
)
python --version
echo [OK] Python encontrado!
echo.

echo [2/5] Criando pastas necessarias...
if not exist "logs" (
    mkdir logs
    echo [OK] Pasta logs criada
)
if not exist "pasta_para_sincronizar" (
    mkdir pasta_para_sincronizar
    echo [OK] Pasta pasta_para_sincronizar criada
)
echo.

echo [3/5] Instalando dependencias...
python -m pip install --upgrade pip --quiet
if %errorLevel% neq 0 (
    echo [ERRO] Falha ao atualizar pip!
    pause
    exit /b 1
)
python -m pip install -r requirements.txt --quiet
if %errorLevel% neq 0 (
    echo [ERRO] Falha ao instalar dependencias!
    pause
    exit /b 1
)
echo [OK] Dependencias instaladas!
echo.

echo [4/5] Instalando servico...
python client_service.py install
if %errorLevel% neq 0 (
    echo [ERRO] Falha ao instalar o servico!
    pause
    exit /b 1
)
echo [OK] Servico instalado!
echo.

echo [5/5] Configurando e iniciando servico...
sc config "Cliente de Sincronizacao de Arquivos" start= auto
python client_service.py start
if %errorLevel% neq 0 (
    echo [AVISO] Falha ao iniciar o servico automaticamente.
    echo Voce pode inicia-lo manualmente em services.msc
) else (
    echo [OK] Servico iniciado com sucesso!
)
echo.

echo ============================================================
echo   INSTALACAO CONCLUIDA COM SUCESSO!
echo ============================================================
echo.
echo O servico "Cliente de Sincronizacao de Arquivos" foi instalado.
echo O servico esta configurado para iniciar automaticamente.
echo.
pause

