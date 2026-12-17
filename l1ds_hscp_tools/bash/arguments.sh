#!/usr/bin/env bash
[[ -n "${_LIB_ARGUMENTS_LOADED:-}" ]] && return 0
_LIB_ARGUMENTS_LOADED=1

################################################

### abort unless exactly N arguments were given:
### require_args N "<ARG1> <ARG2>" "$@"
require_args() {
    local n="$1" description="$2"; shift 2
    if [ "$#" -ne "${n}" ]; then
        error "Usage: ${0} ${description}"
        error "Error: expected ${n} arguments, got $#"
        exit 1
    fi
}

