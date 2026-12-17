#!/usr/bin/env bash
[[ -n "${_LIB_COLOR_LOADED:-}" ]] && return 0
_LIB_COLOR_LOADED=1

################################################

### terminal colors
CLEAR="\033[0m"
GRAY="\033[0;37m"
RED="\033[0;31m"
GREEN="\033[0;32m"
BLUE="\033[0;36m"
YELLOW="\033[0;33m"
WHITE="\033[0;37m"

