@echo off
rem Starts the dojo from its own folder, where it finds content and runner-images.
rem Usage: dojo.cmd [arguments]
setlocal
cd /d "%~dp0"
"%~dp0dojo.exe" %*
set "CODE=%errorlevel%"
rem Opened with a double click, the window would close before an error can be read.
if "%~1"=="" if not "%CODE%"=="0" pause
exit /b %CODE%
