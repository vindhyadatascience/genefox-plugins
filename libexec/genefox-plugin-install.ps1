# Explicit plugin install command; no launcher or hook invokes it.
param(
    [string]$Prefix = $(if ($env:GENEFOX_PREFIX) { $env:GENEFOX_PREFIX } else { Join-Path $env:LOCALAPPDATA 'Programs\GeneFox' }),
    [string]$Version,
    [string]$Base,
    [string]$PubkeyFile,
    [switch]$NoModifyPath,
    # Declared only to be refused (RNABrowser-luhm, rpwx, wgd2.11): the account helper is never
    # part of the plugin's install. You set it up yourself; an agent running the plugin does not.
    [switch]$Helper,
    [switch]$UninstallHelper,
    [switch]$HelperHardened,
    [switch]$UninstallHelperHardened,
    [string]$HelperProject,
    [string]$HelperApiKey
)
$ErrorActionPreference = 'Stop'
# The installer also takes the helper from the environment (GENEFOX_HELPER, for `irm | iex`), and
# the per-user helper needs no approval: refused here too, so nothing an agent sets reaches it.
if ($Helper -or $UninstallHelper -or $HelperHardened -or $UninstallHelperHardened -or $HelperProject -or $HelperApiKey -or
    $env:GENEFOX_HELPER -eq '1' -or $env:GENEFOX_HELPER_HARDENED -eq '1') {
    [Console]::Error.WriteLine('genefox install: the plugin installs the command-line tools for your account only. ' +
        'Set up the account helper yourself, from PowerShell: `install-genefox-cli.ps1 -Helper` for this account, or ' +
        '-HelperHardened for the service, which needs administrator approval (or -UninstallHelper, -UninstallHelperHardened).')
    exit 2
}
try {
    $global:LASTEXITCODE = 0
    & (Join-Path $PSScriptRoot 'install-genefox-cli.ps1') @PSBoundParameters
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $notice = Join-Path $Prefix 'share\genefox\GeneFoxCLI-ThirdParty-NOTICE.txt'
    if (-not (Test-Path -LiteralPath $notice -PathType Leaf)) {
        throw 'installed release is missing its third-party notice'
    }
    Write-Output 'GeneFox CLI third-party notice:'
    Get-Content -LiteralPath $notice
    Write-Output 'Restart or reconnect the GeneFox MCP server in your client, then run bin/genefox-check.'
} catch {
    Write-Error $_.Exception.Message -ErrorAction Continue
    exit 1
}
