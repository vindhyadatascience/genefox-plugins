#!/bin/sh
# Shared lookup for the stdio launcher and offline setup check.
genefox_locate() {
    if [ -n "${GENEFOX_BIN:-}" ] && [ -f "$GENEFOX_BIN" ] && [ -x "$GENEFOX_BIN" ]; then
        printf '%s\n' "$GENEFOX_BIN"
        return 0
    fi
    genefox_path=$(command -v genefox 2>/dev/null) || genefox_path=''
    if [ -n "$genefox_path" ] && [ -f "$genefox_path" ] && [ -x "$genefox_path" ]; then
        printf '%s\n' "$genefox_path"
        return 0
    fi
    # LOCALAPPDATA is set only on Windows (Git Bash, which Claude Code runs hooks with):
    # install-genefox-cli.ps1's default, the same place genefox-launch.cmd looks.
    for genefox_path in "${HOME:-}/.local/bin/genefox" \
        ${LOCALAPPDATA:+"$LOCALAPPDATA/Programs/GeneFox/bin/genefox.exe"} \
        "${GENEFOX_APP_HELPER:-/Applications/GeneFox.app/Contents/Helpers/genefox}" \
        "${HOME:-}/Applications/GeneFox.app/Contents/Helpers/genefox"; do
        if [ -f "$genefox_path" ] && [ -x "$genefox_path" ]; then
            printf '%s\n' "$genefox_path"
            return 0
        fi
    done
    return 1
}

# True when $1 is a macOS app's embedded helper (GeneFox.app/Contents/Helpers/genefox).
genefox_is_app_helper() {
    case $1 in
        *.app/Contents/Helpers/genefox) return 0 ;;
    esac
    return 1
}

# True when $1 is the App Store app's helper, which runs in its own App Sandbox: it reads and
# writes only its containers and the GeneFox group container,
# ~/Library/Group Containers/6NXG8V2R8W.com.vds.GeneFox. The direct-download (Developer ID)
# app's helper is unsandboxed, like the standalone CLI. Read from the signature; one that
# cannot be read counts as sandboxed, the restrictive case.
genefox_is_sandboxed_app_helper() {
    genefox_is_app_helper "$1" || return 1
    genefox_entitlements=$(/usr/bin/codesign -d --entitlements - "$1" 2>/dev/null) || return 0
    case $genefox_entitlements in
        *com.apple.security.app-sandbox*) return 0 ;;
    esac
    return 1
}

# Where the app's helper writes by default, and the only output root it can use.
genefox_app_output_dir() {
    printf '%s\n' "${HOME:-}/Library/Group Containers/6NXG8V2R8W.com.vds.GeneFox/Agent Output"
}

# The app's sandboxed helper cannot write a plugin data directory, so for that helper an output
# directory outside the GeneFox group container is dropped and the helper's default (that
# container's Agent Output folder) applies. Call directly, not in $(...): it unsets in this shell.
genefox_prepare_environment() {
    if [ -n "${GENEFOX_OUTPUT_DIR:-}" ] && genefox_is_sandboxed_app_helper "$1"; then
        case $GENEFOX_OUTPUT_DIR in
            "${HOME:-}/Library/Group Containers/6NXG8V2R8W.com.vds.GeneFox/"*) ;;
            *) printf 'genefox: the GeneFox app helper writes to %s, not %s\n' \
                   "$(genefox_app_output_dir)" "$GENEFOX_OUTPUT_DIR" >&2
               unset GENEFOX_OUTPUT_DIR ;;
        esac
    fi
}
