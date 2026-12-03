@echo off
setlocal
pushd "%~dp0" || exit /b 1
wsl.exe -d Ubuntu -- bash scripts/prezentacja.sh %*
set "result=%errorlevel%"
popd
if not "%result%"=="0" pause
exit /b %result%
