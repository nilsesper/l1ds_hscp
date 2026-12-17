#!/usr/bin/env bash
[[ -n "${_LIB_PATH_LOADED:-}" ]] && return 0
_LIB_PATH_LOADED=1

################################################

### absolute directory of the script that calls this function, symlinks resolved
script_dir() {
    dirname -- "$(realpath -- "${BASH_SOURCE[1]}")"
}

