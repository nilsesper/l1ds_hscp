#!/usr/bin/env bash
[[ -n "${_LIB_CONSOLE_LOADED:-}" ]] && return 0
_LIB_CONSOLE_LOADED=1

################################################


### messages (printf '%s' keeps '%' and backslashes in the text harmless)
info()  { printf "${YELLOW}%s${CLEAR}\n" "$*"; }
info2() { printf "${YELLOW}    %s${CLEAR}\n" "$*"; }
error() { printf "${RED}%s${CLEAR}\n" "$*" >&2; }

### red error message with the failing command, on any error
_on_error() {
    local exit_code=$?
    error "Error: Command '${BASH_COMMAND}' failed with exit code ${exit_code} (line ${BASH_LINENO[0]})"
}
enable_error_trap() { trap _on_error ERR; }   # scripts call this explicitly

