@echo off
REM Discard local changes to data\*.csv so they do not conflict with the
REM daily data commits made by CI.
REM
REM Why: data\teci_history.csv and data\teci_snapshot.csv are generated and
REM committed by CI every day. Running run.cmd locally rewrites them too.
REM If you commit your local copies, the next pull will conflict.
REM
REM Usage: double-click after a local build, before committing.

setlocal
cd /d "%~dp0.."

set "GIT="

where git >nul 2>&1
if not errorlevel 1 set "GIT=git"

if not defined GIT (
  for /f "delims=" %%G in ('powershell -NoProfile -Command "Get-ChildItem -Path ([IO.Path]::Combine($env:LOCALAPPDATA,'GitHubDesktop')) -Filter git.exe -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.FullName -like '*resources\app\git\cmd\git.exe' } | Select-Object -First 1 -ExpandProperty FullName"') do set "GIT=%%G"
)

if not defined GIT (
  echo git not found.
  echo.
  echo Use GitHub Desktop instead:
  echo   1. Open the Changes panel
  echo   2. Right-click data\teci_history.csv  -^> Discard changes
  echo   3. Right-click data\teci_snapshot.csv -^> Discard changes
  echo.
  pause
  exit /b 1
)

"%GIT%" checkout -- data/teci_history.csv data/teci_snapshot.csv
if errorlevel 1 (
  echo Failed to restore.
  echo Use GitHub Desktop: right-click the two files -^> Discard changes.
  pause
  exit /b 1
)

echo Restored data\teci_history.csv and data\teci_snapshot.csv to the repo version.
echo You can commit and push now.
pause
exit /b 0
