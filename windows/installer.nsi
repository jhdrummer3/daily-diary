; SPDX-License-Identifier: AGPL-3.0-or-later
Unicode true
!include "MUI2.nsh"
Name "Keeper Keyring"
OutFile "${OUT}"
; The program was called Daily Diary before 1.2.1. The folder, DailyDiary.exe and the reminder task
; keep that name, so an update replaces the old program and the reminder goes on working.
InstallDir "$LOCALAPPDATA\Programs\Daily Diary"
RequestExecutionLevel user
SetCompressor /SOLID lzma
!define UKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\DailyDiary"
!define MUI_ICON "${SRC}/resources/app/icon.ico"
!insertmacro MUI_PAGE_LICENSE "${SRC}/LICENSE-KEEPER-KEYRING.txt"
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\DailyDiary.exe"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Section
  SetOutPath "$INSTDIR"
  File /r "${SRC}/*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  Delete "$SMPROGRAMS\Daily Diary.lnk"
  Delete "$DESKTOP\Daily Diary.lnk"
  Delete "$INSTDIR\LICENSE-DAILY-DIARY.txt"
  CreateShortcut "$SMPROGRAMS\Keeper Keyring.lnk" "$INSTDIR\DailyDiary.exe" "" "$INSTDIR\resources\app\icon.ico"
  CreateShortcut "$DESKTOP\Keeper Keyring.lnk" "$INSTDIR\DailyDiary.exe" "" "$INSTDIR\resources\app\icon.ico"
  WriteRegStr HKCU "${UKEY}" "DisplayName" "Keeper Keyring"
  WriteRegStr HKCU "${UKEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UKEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
  ; The diary itself, in AppData\Roaming\DailyDiary, is kept.
  nsExec::Exec 'schtasks /Delete /F /TN "Daily Diary reminder"'
  Delete "$SMPROGRAMS\Keeper Keyring.lnk"
  Delete "$DESKTOP\Keeper Keyring.lnk"
  RMDir /r "$LOCALAPPDATA\Programs\Daily Diary"
  DeleteRegKey HKCU "${UKEY}"
SectionEnd
