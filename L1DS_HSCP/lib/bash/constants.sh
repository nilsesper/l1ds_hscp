#!/usr/bin/env bash
[[ -n "${_LIB_CONSTANTS_LOADED:-}" ]] && return 0
_LIB_CONSTANTS_LOADED=1

################################################

### load all shared constants, defined in lib/constants_common.py
source "${_LIB_DIR}/../constants_common.py"
