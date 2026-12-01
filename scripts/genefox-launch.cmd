@echo off
rem Windows twin of genefox-launch: the MCP stdio launcher. Claude Code on Windows resolves
rem the manifest's bare ${CLAUDE_PLUGIN_ROOT}/scripts/genefox-launch to this file (PATHEXT); the
rem POSIX script beside it serves macOS and Linux. Same search order as genefox-locate.sh,
rem with Windows' own install location: GENEFOX_BIN, genefox.exe on PATH, then
rem %LOCALAPPDATA%\Programs\GeneFox\bin\genefox.exe (install-genefox-cli.ps1's default).
rem stdin and stdout pass straight through to genefox.exe; nothing here writes to stdout.
setlocal
rem Clients with no plugin data directory (Codex, OpenCode without the variable) get one
rem stable, user-visible folder; Claude Code sets its own.
rem Claude Desktop passes ${CLAUDE_PLUGIN_DATA} through unexpanded: a placeholder counts as unset.
if defined GENEFOX_OUTPUT_DIR if not "%GENEFOX_OUTPUT_DIR:${=%"=="%GENEFOX_OUTPUT_DIR%" (
  set "GENEFOX_OUTPUT_DIR="
  if not defined GENEFOX_INLINE_IMAGES set "GENEFOX_INLINE_IMAGES=1"
)
if not defined GENEFOX_OUTPUT_DIR if defined USERPROFILE set "GENEFOX_OUTPUT_DIR=%USERPROFILE%\GeneFox\agent-output"
rem Which plugin launched genefox: on first use it registers its own account helper under this
rem plugin. It grants nothing; linking still needs the person.
set "GENEFOX_PLUGIN_ROOT=%~dp0.."
set "genefox_executable="
if defined GENEFOX_BIN if exist "%GENEFOX_BIN%" if not exist "%GENEFOX_BIN%\*" set "genefox_executable=%GENEFOX_BIN%"
if not defined genefox_executable for /f "delims=" %%G in ('where genefox.exe 2^>nul') do if not defined genefox_executable set "genefox_executable=%%G"
if not defined genefox_executable if defined LOCALAPPDATA if exist "%LOCALAPPDATA%\Programs\GeneFox\bin\genefox.exe" set "genefox_executable=%LOCALAPPDATA%\Programs\GeneFox\bin\genefox.exe"
rem The message is echoed outside any ( ) block: its own parentheses would close one, and cmd
rem parses a block whole, so the launcher failed on every run, found or not.
if defined genefox_executable goto run
>&2 echo genefox not found: ask to run scripts/genefox-install from the installed plugin root (scripts/genefox-install.cmd on Windows), or set GENEFOX_BIN
exit /b 127
:run
"%genefox_executable%" %*
exit /b %ERRORLEVEL%
