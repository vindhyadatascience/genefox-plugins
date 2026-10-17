@echo off
powershell.exe -NoProfile -File "%~dp0..\libexec\genefox-plugin-install.ps1" %*
exit /b %errorlevel%
