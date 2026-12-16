; Instalador do Capivara Decoder CW (NSIS)
Unicode true
SetCompressor /SOLID lzma

!define APP      "Capivara Decoder CW"
!define VERSAO   "1.2.2"
!define UNINST   "Software\Microsoft\Windows\CurrentVersion\Uninstall\CapivaraDecoderCW"
!define UNINST_ANTIGO "Software\Microsoft\Windows\CurrentVersion\Uninstall\GarimpoCW"

Name "${APP} ${VERSAO}"
OutFile "CapivaraDecoderCW-${VERSAO}-Instalador.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\Capivara Decoder CW"
InstallDirRegKey HKCU "${UNINST}" "InstallLocation"
Icon "CapivaraCW\capivara.ico"
UninstallIcon "CapivaraCW\capivara.ico"
BrandingText "Capivara Decoder CW ${VERSAO}"

VIProductVersion "1.2.2.0"
VIAddVersionKey "ProductName" "${APP}"
VIAddVersionKey "FileDescription" "Instalador do ${APP}"
VIAddVersionKey "FileVersion" "${VERSAO}"
VIAddVersionKey "LegalCopyright" "(c) 2026 Carlos Rincon PY2CER - AntenaAtiva.com.br"

!include "MUI2.nsh"
!define MUI_ICON "CapivaraCW\capivara.ico"
!define MUI_UNICON "CapivaraCW\capivara.ico"
!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE "Bem-vindo ao ${APP}"
!define MUI_WELCOMEPAGE_TEXT "Decodificador de CW em português, com filtros ajustáveis.$\r$\n$\r$\nEle escuta o sinal que entra na placa de som e decodifica o Morse em tempo real, mostrando cada ponto e traço.$\r$\n$\r$\nNão precisa de Python instalado: tudo vem junto."
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Abrir o ${APP} com o arquivo de exemplo"
!define MUI_FINISHPAGE_RUN_FUNCTION AbreTeste
!define MUI_FINISHPAGE_SHOWREADME "$INSTDIR\app\README.md"
!define MUI_FINISHPAGE_SHOWREADME_TEXT "Ler o Leia-me"
!define MUI_FINISHPAGE_SHOWREADME_NOTCHECKED

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "CapivaraCW\app\LICENSE"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "PortugueseBR"

Function AbreTeste
  Exec '"$INSTDIR\python\pythonw.exe" "$INSTDIR\app\capivara_cw.py" "$INSTDIR\app\teste.wav"'
FunctionEnd

Section "Capivara Decoder CW" SecPrincipal
  ; remove o "Garimpo CW" (nome antigo deste programa), se estiver instalado
  ReadRegStr $0 HKCU "${UNINST_ANTIGO}" "InstallLocation"
  StrCmp $0 "" +7
    Delete "$DESKTOP\Garimpo CW.lnk"
    RMDir /r "$SMPROGRAMS\Garimpo CW"
    RMDir /r "$0\python"
    RMDir /r "$0\app"
    RMDir /r "$0"
    DeleteRegKey HKCU "${UNINST_ANTIGO}"

  SetOutPath "$INSTDIR"
  RMDir /r "$INSTDIR\app"
  File /r "CapivaraCW\*.*"

  CreateDirectory "$SMPROGRAMS\${APP}"
  CreateShortCut "$SMPROGRAMS\${APP}\Capivara Decoder CW.lnk" "$INSTDIR\python\pythonw.exe" '"$INSTDIR\app\capivara_cw.py"' "$INSTDIR\capivara.ico" 0 SW_SHOWNORMAL "" "Decodificador de CW"
  CreateShortCut "$SMPROGRAMS\${APP}\Teste com arquivo de exemplo.lnk" "$INSTDIR\python\pythonw.exe" '"$INSTDIR\app\capivara_cw.py" "$INSTDIR\app\teste.wav"' "$INSTDIR\capivara.ico"
  CreateShortCut "$SMPROGRAMS\${APP}\Manual do Usuário (PDF).lnk" "$INSTDIR\app\Manual_CapivaraDecoderCW_pt-BR.pdf"
  CreateShortCut "$SMPROGRAMS\${APP}\User Manual (PDF).lnk" "$INSTDIR\app\Manual_CapivaraDecoderCW_en.pdf"
  CreateShortCut "$SMPROGRAMS\${APP}\Desinstalar.lnk" "$INSTDIR\Desinstalar.exe"
  CreateShortCut "$DESKTOP\Capivara Decoder CW.lnk" "$INSTDIR\python\pythonw.exe" '"$INSTDIR\app\capivara_cw.py"' "$INSTDIR\capivara.ico" 0 SW_SHOWNORMAL "" "Decodificador de CW"

  WriteUninstaller "$INSTDIR\Desinstalar.exe"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "${APP}"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSAO}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "${APP}"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\capivara.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1

  DetailPrint "Preparando o Python (pode levar um minuto)..."
  nsExec::ExecToLog '"$INSTDIR\python\python.exe" -m compileall -q -x PySide6 "$INSTDIR\app" "$INSTDIR\python\Lib\site-packages"'
SectionEnd

Section "Uninstall"
  Delete "$DESKTOP\Capivara Decoder CW.lnk"
  RMDir /r "$SMPROGRAMS\${APP}"
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\app"
  Delete "$INSTDIR\capivara.ico"
  Delete "$INSTDIR\Desinstalar.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
