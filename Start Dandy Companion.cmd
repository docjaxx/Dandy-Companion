@echo off
setlocal
pushd "%~dp0" || exit /b 1
if exist "runtime\python.exe" goto launch
echo Dandy Companion needs a local Python runtime and Windows libraries.
echo First setup downloads about 150 MB plus a separate 466 MiB speech model.
echo Allow 2 GB free. No administrator access or system Python needed.
choice /C YN /M "Download the app runtime now"
if errorlevel 2 goto done
if errorlevel 1 goto install
goto fail
:install
set "stage=.runtime-%RANDOM%-%RANDOM%"
mkdir "%stage%" || goto fail
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; $zip=Join-Path $env:stage 'python.zip'; Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip' -OutFile $zip; if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3') {throw 'Python checksum mismatch'}; Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $env:stage 'python')"
if errorlevel 1 goto fail
"%stage%\python\python.exe" install_runtime.py
if errorlevel 1 goto fail
if exist runtime goto fail
move "%stage%\python" "runtime" >nul || goto fail
del "%stage%\python.zip"
rmdir "%stage%"
:launch
"runtime\python.exe" Setup.py
if errorlevel 1 goto fail
:done
popd
exit /b 0
:fail
echo Setup failed. Check the error above and try again.
pause
popd
exit /b 1
