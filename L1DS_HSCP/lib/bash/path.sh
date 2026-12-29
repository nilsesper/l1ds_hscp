#!/usr/bin/env bash
[[ -n "${_LIB_PATH_LOADED:-}" ]] && return 0
_LIB_PATH_LOADED=1

################################################

### absolute directory of the script that calls this function, symlinks resolved
script_dir() {
    dirname -- "$(realpath -- "${BASH_SOURCE[1]}")"
}

### path of the script that calls this function, relative to {REPO_BASEDIR}/L1DS_HSCP/
relative_script_path() {
    local path
    path="$(realpath -- "${BASH_SOURCE[1]}")"
    printf '%s\n' "${path##*/L1DS_HSCP/}"
}

### absolute path of {REPO_BASEDIR}/L1DS_HSCP/, no matter which script calls it and from where
base_dir() {
    realpath -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
}
