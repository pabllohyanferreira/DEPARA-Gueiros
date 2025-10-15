@echo off
chcp 65001 >nul
echo ============================================================
echo   INSTALAÇÃO DO SERVIÇO - SERVIDOR DE SINCRONIZAÇÃO
echo ============================================================
echo.

REM Verifica se está executando como administrador
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Este script precisa ser executado como Administrador!
    echo Clique com botão direito e selecione "Executar como administrador"
    echo.
    pause
    exit /b 1
)

echo [1/4] Verificando Python...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Python não está instalado ou não está no PATH!
    echo Por favor, instale o Python 3.7 ou superior.
    pause
    exit /b 1
)

echo [2/4] Instalando dependências...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if %errorLevel% neq 0 (
    echo [ERRO] Falha ao instalar dependências!
    pause
    exit /b 1
)

echo [3/4] Instalando serviço...
python server_service.py install
if %errorLevel% neq 0 (
    echo [ERRO] Falha ao instalar o serviço!
    pause
    exit /b 1
)

echo [4/4] Iniciando serviço...
python server_service.py start
if %errorLevel% neq 0 (
    echo [AVISO] Falha ao iniciar o serviço automaticamente.
    echo Você pode iniciá-lo manualmente em services.msc
)

echo.
echo ============================================================
echo   INSTALAÇÃO CONCLUÍDA COM SUCESSO!
echo ============================================================
echo.
echo O serviço "Servidor de Sincronização de Arquivos" foi instalado.
echo.
echo Para gerenciar o serviço, use:
echo   - Iniciar:     python server_service.py start
echo   - Parar:       python server_service.py stop
echo   - Reiniciar:   python server_service.py restart
echo   - Desinstalar: python server_service.py remove
echo.
echo Ou use o Gerenciador de Serviços do Windows (services.msc)
echo.
pause

