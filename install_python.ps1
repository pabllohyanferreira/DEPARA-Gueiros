# Script PowerShell para baixar e executar instalador do Python 3.12.0
# Permite instalação manual com todas as opções

# FORÇA versão 3.12.0 - não permite alteração
$PythonVersion = "3.12.0"

$ErrorActionPreference = "Stop"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  INSTALACAO DO PYTHON 3.12.0" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Verifica se está executando como administrador
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[ERRO] Este script precisa ser executado como Administrador!" -ForegroundColor Red
    Write-Host "Clique com botao direito e selecione 'Executar como administrador'" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Pressione Enter para sair"
    exit 1
}

# Verifica se Python 3.12 já está instalado
try {
    $installedVersion = python --version 2>&1
    if ($installedVersion -match "Python 3\.12") {
        Write-Host "[OK] Python 3.12 ja esta instalado!" -ForegroundColor Green
        Write-Host "Versao: $installedVersion" -ForegroundColor Green
        Write-Host ""
        Read-Host "Pressione Enter para continuar"
        exit 0
    }
} catch {
    # Python não encontrado, continua com a instalação
}

Write-Host "[1/3] Procurando instalador do Python 3.12.0..." -ForegroundColor Yellow
Write-Host ""

# Primeiro, verifica se o instalador já existe na pasta do projeto
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$localInstaller = Join-Path $scriptDir "python-3.12.0-amd64.exe"
$installerPath = Join-Path $env:TEMP "python-3.12.0-amd64.exe"
$installerFound = $false

# Verifica se existe na pasta do projeto
if (Test-Path $localInstaller) {
    $fileInfo = Get-Item $localInstaller
    if ($fileInfo.Length -ge 20MB) {
        Write-Host "[OK] Instalador encontrado na pasta do projeto!" -ForegroundColor Green
        Write-Host "Arquivo: $localInstaller" -ForegroundColor Gray
        Write-Host "Tamanho: $([math]::Round($fileInfo.Length / 1MB, 2)) MB" -ForegroundColor Gray
        Write-Host ""
        $installerPath = $localInstaller
        $installerFound = $true
    } else {
        Write-Host "[AVISO] Arquivo encontrado mas parece estar incompleto ou corrompido." -ForegroundColor Yellow
        Write-Host "Tamanho: $($fileInfo.Length) bytes (esperado: pelo menos 20MB)" -ForegroundColor Yellow
        Write-Host "Tentando baixar novamente..." -ForegroundColor Yellow
        Write-Host ""
    }
}

# Se não encontrou na pasta do projeto, tenta baixar
if (-not $installerFound) {
    Write-Host "Instalador nao encontrado na pasta do projeto." -ForegroundColor Gray
    Write-Host "Baixando instalador do Python 3.12.0..." -ForegroundColor Yellow
    Write-Host "URL: https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe" -ForegroundColor Gray
    Write-Host ""
    
    # Remove instalador antigo do TEMP se existir
    if (Test-Path $installerPath) {
        Remove-Item -Path $installerPath -Force -ErrorAction SilentlyContinue
        Write-Host "Removendo instalador antigo do TEMP..." -ForegroundColor Gray
    }
    
    # URL específica e FIXA para Python 3.12.0
    $pythonUrl = "https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe"
    
    Write-Host "Baixando de: $pythonUrl" -ForegroundColor Cyan
    Write-Host "Aguarde..." -ForegroundColor Gray
    Write-Host ""
    
    try {
        # Baixa o instalador
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $ProgressPreference = 'SilentlyContinue'
        
        Invoke-WebRequest -Uri $pythonUrl -OutFile $installerPath -UseBasicParsing -ErrorAction Stop
        
        # Verifica se o arquivo foi baixado corretamente (deve ter pelo menos 20MB)
        $fileInfo = Get-Item $installerPath
        if ($fileInfo.Length -lt 20MB) {
            Write-Host "[ERRO] Arquivo baixado parece estar corrompido ou incompleto!" -ForegroundColor Red
            Write-Host "Tamanho: $($fileInfo.Length) bytes" -ForegroundColor Red
            Write-Host ""
            Read-Host "Pressione Enter para sair"
            exit 1
        }
        
        Write-Host "[OK] Instalador Python 3.12.0 baixado com sucesso!" -ForegroundColor Green
        Write-Host "Tamanho: $([math]::Round($fileInfo.Length / 1MB, 2)) MB" -ForegroundColor Gray
        Write-Host "Local: $installerPath" -ForegroundColor Gray
        Write-Host ""
        
    } catch {
        Write-Host "[ERRO] Falha ao baixar o instalador do Python 3.12.0!" -ForegroundColor Red
        Write-Host "Erro: $_" -ForegroundColor Red
        Write-Host ""
        Write-Host "DICA: Voce pode baixar manualmente e colocar na pasta do projeto:" -ForegroundColor Yellow
        Write-Host "  Nome do arquivo: python-3.12.0-amd64.exe" -ForegroundColor White
        Write-Host "  URL: $pythonUrl" -ForegroundColor White
        Write-Host ""
        Write-Host "Verifique sua conexao com a internet e tente novamente." -ForegroundColor Yellow
        Write-Host ""
        Read-Host "Pressione Enter para sair"
        exit 1
    }
}

Write-Host "[2/3] Executando instalador do Python 3.12.0..." -ForegroundColor Yellow
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  INSTRUCOES IMPORTANTES:" -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Na janela do instalador do Python:" -ForegroundColor White
Write-Host "   - Marque a opcao 'Add Python to PATH' (IMPORTANTE!)" -ForegroundColor Green
Write-Host "   - Clique em 'Install Now' ou 'Customize installation'" -ForegroundColor White
Write-Host ""
Write-Host "2. Aguarde a instalacao concluir completamente" -ForegroundColor White
Write-Host ""
Write-Host "3. Feche a janela do instalador quando terminar" -ForegroundColor White
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Abrindo instalador do Python 3.12.0..." -ForegroundColor Cyan
Write-Host ""

# Executa o instalador sem parâmetros automáticos
# Permite que o usuário siga o procedimento manualmente
try {
    $process = Start-Process -FilePath $installerPath -Wait -PassThru
    
    Write-Host ""
    Write-Host "Instalador do Python foi fechado." -ForegroundColor Gray
    Write-Host ""
    
    if ($process.ExitCode -ne 0 -and $process.ExitCode -ne $null) {
        Write-Host "[AVISO] Instalador retornou codigo: $($process.ExitCode)" -ForegroundColor Yellow
        Write-Host "Verifique se a instalacao foi concluida corretamente." -ForegroundColor Yellow
        Write-Host ""
    }
    
} catch {
    Write-Host "[ERRO] Falha ao executar o instalador do Python!" -ForegroundColor Red
    Write-Host "Erro: $_" -ForegroundColor Red
    Write-Host ""
    Read-Host "Pressione Enter para sair"
    exit 1
}

Write-Host "[3/3] Verificando instalacao do Python 3.12.0..." -ForegroundColor Yellow
Write-Host ""

# Aguarda alguns segundos para o PATH ser atualizado
Start-Sleep -Seconds 3

# Atualiza PATH na sessão atual
$env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")

# Verifica se Python 3.12 está instalado
$pythonFound = $false
$pythonVersionInstalled = ""

try {
    $versionOutput = python --version 2>&1
    if ($versionOutput -match "Python 3\.12") {
        $pythonFound = $true
        $pythonVersionInstalled = $versionOutput
    }
} catch {
    # Tenta usar caminho direto
    $pythonPath = "${env:ProgramFiles}\Python312\python.exe"
    if (Test-Path $pythonPath) {
        try {
            $versionOutput = & $pythonPath --version 2>&1
            if ($versionOutput -match "Python 3\.12") {
                $pythonFound = $true
                $pythonVersionInstalled = $versionOutput
                Write-Host "[AVISO] Python encontrado em: $pythonPath" -ForegroundColor Yellow
                Write-Host "Python pode nao estar no PATH ainda." -ForegroundColor Yellow
                Write-Host "Reinicie o computador se necessario." -ForegroundColor Yellow
                Write-Host ""
            }
        } catch {
            # Python não encontrado
        }
    }
}

if ($pythonFound) {
    Write-Host "[OK] Python 3.12 instalado com sucesso!" -ForegroundColor Green
    Write-Host "Versao: $pythonVersionInstalled" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "[AVISO] Python pode nao estar no PATH ainda." -ForegroundColor Yellow
    Write-Host "Verifique se:" -ForegroundColor Yellow
    Write-Host "  - A instalacao foi concluida" -ForegroundColor White
    Write-Host "  - A opcao 'Add Python to PATH' foi marcada" -ForegroundColor White
    Write-Host "  - Reinicie o computador se necessario" -ForegroundColor White
    Write-Host ""
    Write-Host "Python deve estar instalado em: ${env:ProgramFiles}\Python312" -ForegroundColor Gray
    Write-Host ""
}

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  INSTALACAO CONCLUIDA!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Read-Host "Pressione Enter para continuar"

exit 0
