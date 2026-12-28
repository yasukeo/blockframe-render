@echo off
setlocal
pushd "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>nul
  if errorlevel 1 (
    python -m venv .venv
  ) else (
    py -3 -m venv .venv
  )
  if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m pip --disable-pip-version-check install .
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m blockframe.cli doctor
if errorlevel 1 goto readiness
echo.
echo Setup finished. Run blockframe.cmd demo --output demo.mp4
popd
exit /b 0
:readiness
echo.
echo The Python package was installed. Fix the requirement above and run blockframe.cmd doctor.
popd
exit /b 1
:failed
echo.
echo Setup failed. Check that 64-bit Python 3.11 to 3.14 is installed and available in this terminal.
popd
exit /b 1
