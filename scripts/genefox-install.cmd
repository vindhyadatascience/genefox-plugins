@echo off
rem Explicit install command; no launcher or hook invokes it. PowerShell runs the plugin's
rem installer with the RemoteSigned policy for this one process: local, unblocked scripts run,
rem and the machine's own execution policy is not changed. (Group Policy settings still win.)
rem A plugin copy extracted from a downloaded archive keeps the Mark of the Web on its scripts,
rem and RemoteSigned refuses those unsigned scripts. Detect that here and say exactly which
rem files to unblock, rather than weakening the policy.
setlocal
set "genefox_blocked="
for %%F in ("%~dp0..\libexec\genefox-plugin-install.ps1" "%~dp0..\libexec\install-genefox-cli.ps1") do more < "%%~F:Zone.Identifier" >nul 2>&1 && set "genefox_blocked=1"
if not defined genefox_blocked goto run
>&2 echo genefox install: Windows marks this plugin's installer scripts as downloaded from the internet, so PowerShell will not run them unsigned.
>&2 echo Check that the plugin came from GeneFox, then unblock the two scripts in PowerShell and run this command again:
>&2 echo   Unblock-File -LiteralPath "%~dp0..\libexec\genefox-plugin-install.ps1", "%~dp0..\libexec\install-genefox-cli.ps1"
exit /b 1
:run
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0..\libexec\genefox-plugin-install.ps1" %*
exit /b %errorlevel%
