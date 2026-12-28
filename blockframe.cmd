@echo off
setlocal
if not exist "%~dp0.venv\Scripts\python.exe" (
  echo Run setup.cmd before using Blockframe.
  exit /b 1
)
"%~dp0.venv\Scripts\python.exe" -m blockframe.cli %*
exit /b %errorlevel%
