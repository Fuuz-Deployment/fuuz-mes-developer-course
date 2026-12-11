@echo off
setlocal
title Fuuz MES Developer course: start the simulators
rem Double-click to start every simulator the course uses, on Windows 10 or 11:
rem   1. the Fuuz ControlLogix simulator (Machine 3) and the shared Fuuz gateway, through the Fuuz simulators installer
rem      (it installs Docker Desktop first if this computer has none, and opens the gateway's Connect to Fuuz page);
rem   2. the course's Line 1 simulators (Machines 1, 2 and 4) and their MQTT broker, from the course repository.
rem Safe to run again: it updates what is there and starts what is stopped.

set "REPO_ZIP=https://codeload.github.com/Fuuz-Deployment/fuuz-mes-developer-course/zip/refs/heads/main"
set "HOME_DIR=%USERPROFILE%\fuuz-mes-course"

echo.
echo  Step 1 of 2: the ControlLogix simulator and the Fuuz gateway
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& ([scriptblock]::Create((irm 'https://github.com/Fuuz-Deployment/fuuz-simulators/releases/latest/download/install.ps1'))) -Sim enip-logix"
if errorlevel 1 goto failed

echo.
echo  Step 2 of 2: the Line 1 simulators
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop'; $zip=Join-Path $env:TEMP 'fuuz-mes-course.zip'; $tmp=Join-Path $env:TEMP 'fuuz-mes-course-src';" ^
  "Invoke-WebRequest -UseBasicParsing '%REPO_ZIP%' -OutFile $zip; if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp };" ^
  "Expand-Archive $zip $tmp; $src=Get-ChildItem $tmp | Select-Object -First 1;" ^
  "New-Item -ItemType Directory -Force '%HOME_DIR%' | Out-Null; Copy-Item -Recurse -Force (Join-Path $src.FullName 'simulators') '%HOME_DIR%'"
if errorlevel 1 goto failed

cd /d "%HOME_DIR%\simulators"
docker compose up -d --build
if errorlevel 1 (
  echo  Another simulator already runs the shared MQTT broker: starting only the Line 1 machines.
  docker compose up -d --build line-sim checkweigher-sim
  if errorlevel 1 goto failed
)

echo.
echo  Done. Running now:
docker ps --format "   {{.Names}}  ({{.Status}})"
echo.
echo  Next: finish pairing the gateway on the Connect to Fuuz page the installer opened, then go on with
echo  step 5 of GETTING-STARTED ("Check that everything is talking"). Run this file again any time to restart them.
pause
exit /b 0

:failed
echo.
echo  Something went wrong above. Make sure Docker Desktop is running (its whale icon says "Engine running"),
echo  then double-click this file again. If it still fails, send your instructor a screenshot of this window.
pause
exit /b 1
