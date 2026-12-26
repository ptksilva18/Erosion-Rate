; O INSTALADOR DO WINDOWS (Inno Setup 6.7). Quem o compila é instalador/montar.py, que dá /DVersao, /DPrograma, /DSolver e /DLicencas.
;
; O que ele faz: instala o programa só para o usuário, sem pedir administrador (ou para todos, se ele escolher), com a parte do solver de que o CFD
; precisa. O Microsoft MPI, sem o qual o solver não abre, não vai no pacote: a licença dele pede a quem o redistribui que responda pela Microsoft.
; O instalador baixa-o do site dela, confere-o, e quem o instala aceita ali a licença dele.
;
; O que o desinstalador faz: tira o que o instalador pôs. Os projetos e as simulações do usuário ficam, e o Microsoft MPI também, porque outros
; programas podem usá-lo; as configurações saem só se ele disser que sim.

#define Nome "Erosion Rate"
#define Pagina "https://github.com/ptksilva18/Erosion-Rate"
#define MpiUrl "https://download.microsoft.com/download/a/5/2/a5207ca5-1203-491a-8fb8-906fd68ae623/msmpisetup.exe"
#define MpiSha "c305ce3f05d142d519f8dd800d83a4b894fc31bcad30512cefb557feaccbe8b4"

[Setup]
AppId={{C41C2177-307C-4D4D-8DEA-036F8E79EF59}
AppName={#Nome}
AppVersion={#Versao}
AppVerName={#Nome} {#Versao}
AppPublisher=Patrick Silva Oliveira
AppPublisherURL={#Pagina}
AppSupportURL={#Pagina}/issues
AppUpdatesURL={#Pagina}/releases
VersionInfoVersion={#Versao}
DefaultDirName={autopf}\{#Nome}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
WizardStyle=modern
SetupIconFile=erosion_rate.ico
UninstallDisplayIcon={app}\ErosionRate.exe
UninstallDisplayName={#Nome}
OutputBaseFilename=ErosionRate-{#Versao}-windows-x64-setup
Compression=lzma2/max
SolidCompression=yes
CloseApplications=yes
ShowLanguageDialog=auto

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"; InfoBeforeFile: "antes_en.rtf"
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"; InfoBeforeFile: "antes_pt.rtf"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"; InfoBeforeFile: "antes_es.rtf"

[CustomMessages]
en.TipoCompleto=Everything, with the CFD solver
pt.TipoCompleto=Tudo, com o solver do CFD
es.TipoCompleto=Todo, con el solver de CFD
en.TipoSemCfd=Without the CFD solver
pt.TipoSemCfd=Sem o solver do CFD
es.TipoSemCfd=Sin el solver de CFD
en.TipoEscolher=Choose the parts
pt.TipoEscolher=Escolher as partes
es.TipoEscolher=Elegir las partes
en.ParteSolver=CFD solver: OpenFOAM® v2606, the programs that Erosion Rate uses
pt.ParteSolver=Solver do CFD: OpenFOAM® v2606, os programas que o Erosion Rate usa
es.ParteSolver=Solver de CFD: OpenFOAM® v2606, los programas que usa Erosion Rate
en.TarefaMpi=Download and install Microsoft MPI (the CFD does not run without it; asks for an administrator)
pt.TarefaMpi=Baixar e instalar o Microsoft MPI (o CFD não roda sem ele; pede um administrador)
es.TarefaMpi=Descargar e instalar Microsoft MPI (el CFD no funciona sin él; pide un administrador)
en.MpiNaoVeio=Microsoft MPI could not be downloaded:%n%n%1%n%nThe installation goes on, and everything works except the CFD. Install Microsoft MPI later from the Microsoft site to use it.
pt.MpiNaoVeio=Não foi possível baixar o Microsoft MPI:%n%n%1%n%nA instalação continua, e tudo funciona menos o CFD. Para usá-lo, instale depois o Microsoft MPI pelo site da Microsoft.
es.MpiNaoVeio=No se pudo descargar Microsoft MPI:%n%n%1%n%nLa instalación continúa, y todo funciona menos el CFD. Para usarlo, instale después Microsoft MPI desde el sitio de Microsoft.
en.MpiNaoFicou=Microsoft MPI was not installed. Everything works except the CFD, until you install it.
pt.MpiNaoFicou=O Microsoft MPI não foi instalado. Tudo funciona menos o CFD, até você o instalar.
es.MpiNaoFicou=Microsoft MPI no se instaló. Todo funciona menos el CFD, hasta que lo instale.
en.TirarConfig=Also remove the settings of Erosion Rate (language, folders, window positions)?%n%nYour projects and simulations stay where they are. Microsoft MPI stays too, because other programs may use it.
pt.TirarConfig=Remover também as configurações do Erosion Rate (a língua, as pastas, a posição das janelas)?%n%nOs seus projetos e as simulações ficam onde estão. O Microsoft MPI também fica, porque outros programas podem usá-lo.
es.TirarConfig=¿Quitar también la configuración de Erosion Rate (el idioma, las carpetas, la posición de las ventanas)?%n%nSus proyectos y simulaciones se quedan donde están. Microsoft MPI también se queda, porque otros programas pueden usarlo.

[Types]
Name: "completo"; Description: "{cm:TipoCompleto}"
Name: "semcfd"; Description: "{cm:TipoSemCfd}"
Name: "escolher"; Description: "{cm:TipoEscolher}"; Flags: iscustom

[Components]
Name: "programa"; Description: "{#Nome} {#Versao}"; Types: completo semcfd escolher; Flags: fixed
Name: "solver"; Description: "{cm:ParteSolver}"; Types: completo

[Tasks]
Name: "mpi"; Description: "{cm:TarefaMpi}"; Components: solver; Check: FaltaMpi
Name: "atalho"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked

[InstallDelete]
; por cima de uma versão anterior: o que ela tinha e esta não tem não pode ficar
Type: filesandordirs; Name: "{app}\_internal"
Type: filesandordirs; Name: "{app}\solver"
Type: filesandordirs; Name: "{app}\licenses"

[Files]
Source: "{#Programa}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Components: programa
Source: "..\LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion; Components: programa
Source: "..\THIRD_PARTY_NOTICES.txt"; DestDir: "{app}"; Flags: ignoreversion; Components: programa
Source: "{#Licencas}\*"; DestDir: "{app}\licenses"; Flags: ignoreversion recursesubdirs createallsubdirs; Components: programa
Source: "{#Solver}\*"; DestDir: "{app}\solver"; Flags: ignoreversion recursesubdirs createallsubdirs; Components: solver

[Icons]
Name: "{autoprograms}\{#Nome}"; Filename: "{app}\ErosionRate.exe"; AppUserModelID: "ErosionRate.ErosionRate"
Name: "{autodesktop}\{#Nome}"; Filename: "{app}\ErosionRate.exe"; AppUserModelID: "ErosionRate.ErosionRate"; Tasks: atalho

[Run]
Filename: "{app}\ErosionRate.exe"; Description: "{cm:LaunchProgram,{#Nome}}"; Flags: nowait postinstall skipifsilent

[Code]
var
  Baixando: TDownloadWizardPage;
  MpiBaixado: Boolean;

{ O mesmo que o programa confere (execucao/ambiente.pastas_do_mpi). }
function FaltaMpi: Boolean;
var
  Pasta: String;
begin
  Pasta := GetEnv('MSMPI_BIN');
  Result := not ((Pasta <> '') and FileExists(AddBackslash(Pasta) + 'mpiexec.exe'))
    and not FileExists(ExpandConstant('{commonpf64}\Microsoft MPI\Bin\mpiexec.exe'));
end;

procedure InitializeWizard;
begin
  Baixando := CreateDownloadPage(SetupMessage(msgWizardPreparing), SetupMessage(msgPreparingDesc), nil);
end;

function NextButtonClick(Pagina: Integer): Boolean;
begin
  Result := True;
  if (Pagina <> wpReady) or not WizardIsTaskSelected('mpi') or WizardSilent then
    exit;
  Baixando.Clear;
  Baixando.Add('{#MpiUrl}', 'msmpisetup.exe', '{#MpiSha}');
  Baixando.Show;
  try
    try
      Baixando.Download;
      MpiBaixado := True;
    except
      MpiBaixado := False;
      SuppressibleMsgBox(FmtMessage(CustomMessage('MpiNaoVeio'), [GetExceptionMessage]), mbInformation, MB_OK, IDOK);
    end;
  finally
    Baixando.Hide;
  end;
end;

procedure CurStepChanged(Passo: TSetupStep);
var
  Codigo: Integer;
begin
  if (Passo <> ssPostInstall) or not MpiBaixado then
    exit;
  { o instalador da Microsoft abre com as telas dele: é nelas que se aceita a licença }
  ShellExec('runas', ExpandConstant('{tmp}\msmpisetup.exe'), '', '', SW_SHOWNORMAL, ewWaitUntilTerminated, Codigo);
  if FaltaMpi then
    MsgBox(CustomMessage('MpiNaoFicou'), mbInformation, MB_OK);
end;

procedure CurUninstallStepChanged(Passo: TUninstallStep);
begin
  if (Passo <> usPostUninstall) or UninstallSilent then
    exit;
  if MsgBox(CustomMessage('TirarConfig'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
  begin
    RegDeleteKeyIncludingSubkeys(HKEY_CURRENT_USER, 'Software\{#Nome}\{#Nome}');
    RegDeleteKeyIfEmpty(HKEY_CURRENT_USER, 'Software\{#Nome}');
  end;
end;
