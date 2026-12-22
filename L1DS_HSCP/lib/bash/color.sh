#!/usr/bin/env bash
[[ -n "${_LIB_COLOR_LOADED:-}" ]] && return 0
_LIB_COLOR_LOADED=1

################################################

### terminal colors
# normal colors
CLEAR="\033[0m"
GRAY="\033[0;37m"
RED="\033[0;31m"
GREEN="\033[0;32m"
BLUE="\033[0;36m"
YELLOW="\033[0;33m"
WHITE="\033[0;37m"
# bold colors
BOLD_GRAY="\033[1;37m"
BOLD_RED="\033[1;31m"
BOLD_GREEN="\033[1;32m"
BOLD_BLUE="\033[1;36m"
BOLD_YELLOW="\033[1;33m"
BOLD_WHITE="\033[1;37m"

