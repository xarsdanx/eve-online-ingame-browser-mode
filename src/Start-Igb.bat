@echo off
if exist "%~dp0bin\Igb.exe" (
  start "" "%~dp0bin\Igb.exe"
  exit /b 0
)
if exist "%~dp0Igb.exe" (
  start "" "%~dp0Igb.exe"
  exit /b 0
)
exit /b 0
