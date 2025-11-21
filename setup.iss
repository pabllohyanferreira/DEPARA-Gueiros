; Script Inno Setup para criar instalador do Gueiros v2.0.0
; Compile este arquivo usando Inno Setup Compiler para gerar setup.exe

#define MyAppName "Gueiros"
#define MyAppVersion "2.0.0"
#define MyAppPublisher "Gueiros"
#define MyAppURL "https://github.com/seu-usuario/gueiros"
#define MyAppExeName "GueirosConfigurator.exe"

[Setup]
; Informações básicas
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=
OutputDir=installer
OutputBaseFilename=GueirosSetup-{#MyAppVersion}
SetupIconFile=
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "portuguese"; MessagesFile: "compiler:Languages\Portuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1
Name: "installpython"; Description: "Instalar Python 3.12 (se não estiver instalado)"; GroupDescription: "Pré-requisitos"; Flags: checkedonce
Name: "installdeps"; Description: "Instalar dependências Python"; GroupDescription: "Instalação"; Flags: checkedonce
Name: "installclient"; Description: "Instalar como Cliente"; GroupDescription: "Tipo de Instalação"; Flags: exclusive checkedonce
Name: "installserver"; Description: "Instalar como Servidor"; GroupDescription: "Tipo de Instalação"; Flags: exclusive unchecked

[Files]
; Arquivos do projeto
Source: "dist\GueirosConfigurator.exe"; DestDir: "{app}\dist"; Flags: ignoreversion
Source: "config.json"; DestDir: "{app}"; Flags: ignoreversion
Source: "requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "*.py"; DestDir: "{app}"; Flags: ignoreversion; Excludes: "__pycache__,*.pyc"
Source: "*.bat"; DestDir: "{app}"; Flags: ignoreversion; Excludes: "install_*_silent.bat"
Source: "*.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "*.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "configurator_ui\*"; DestDir: "{app}\configurator_ui"; Flags: ignoreversion recursesubdirs

; Scripts de instalação principais (garantir que estão incluídos)
Source: "install_python.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "install_dependencies.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "install_client_service_complete.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "install_server_service_complete.bat"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName} Configurador"; Filename: "{app}\dist\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName} Configurador"; Filename: "{app}\dist\{#MyAppExeName}"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#MyAppName}"; Filename: "{app}\dist\{#MyAppExeName}"; Tasks: quicklaunchicon

[Run]
; Instala Python se necessário (abre PowerShell visível como administrador)
Filename: "powershell.exe"; Parameters: "-ExecutionPolicy Bypass -WindowStyle Normal -File ""{app}\install_python.ps1"""; StatusMsg: "Instalando Python 3.12..."; Tasks: installpython; Flags: waituntilterminated; WorkingDir: "{app}"

; Instala dependências Python (abre CMD visível)
Filename: "{app}\install_dependencies.bat"; StatusMsg: "Instalando dependências Python..."; Tasks: installdeps; Flags: waituntilterminated; WorkingDir: "{app}"

; Instala serviço Cliente (abre CMD visível como administrador)
Filename: "{app}\install_client_service_complete.bat"; Description: "Instalando serviço Cliente..."; Tasks: installclient; Flags: waituntilterminated; StatusMsg: "Instalando serviço Cliente..."; WorkingDir: "{app}"

; Instala serviço Servidor (abre CMD visível como administrador)
Filename: "{app}\install_server_service_complete.bat"; Description: "Instalando serviço Servidor..."; Tasks: installserver; Flags: waituntilterminated; StatusMsg: "Instalando serviço Servidor..."; WorkingDir: "{app}"

; Abre o configurador após instalação
Filename: "{app}\dist\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
// Verifica se Python 3.12 está instalado
function IsPythonInstalled(): Boolean;
var
  ResultCode: Integer;
begin
  Result := False;
  if Exec('cmd.exe', '/c python --version 2>&1 | findstr /R "3.12"', '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
  begin
    Result := (ResultCode = 0);
  end;
end;

function InitializeSetup(): Boolean;
begin
  Result := True;
  
  // Avisa se Python não está instalado
  if not IsPythonInstalled() then
  begin
    if MsgBox('Python 3.12 não foi detectado.' + #13#10 + 
              'Deseja que o instalador baixe e instale o Python 3.12 automaticamente?' + #13#10 + #13#10 +
              'Clique em "Sim" para instalação automática ou "Não" para instalar manualmente depois.',
              mbConfirmation, MB_YESNO) = IDNO then
    begin
      MsgBox('Por favor, instale Python 3.12 manualmente antes de continuar.' + #13#10 +
             'Download: https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe', mbInformation, MB_OK);
    end;
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  
  // Na página de seleção de tarefas, verifica se Cliente ou Servidor foi selecionado
  if CurPageID = wpSelectTasks then
  begin
    if not WizardIsTaskSelected('installclient') and not WizardIsTaskSelected('installserver') then
    begin
      MsgBox('Por favor, selecione se deseja instalar como Cliente ou Servidor.', mbError, MB_OK);
      Result := False;
      Exit;
    end;
  end;
end;
