#!/usr/bin/env bash
set -Eeuo pipefail
source "${BASE_DIR:?source env.sh first}/lib/bash/init.sh"
enable_error_trap
SCRIPT_DIR="$(script_dir)"
WORKING_DIR="$(pwd)"
header "$(relative_script_path)"

################################################

printf "${YELLOW}This script is located at ${SCRIPT_DIR}${CLEAR}\n"
printf "${GREEN}The current working directory is ${WORKING_DIR}${CLEAR}\n"

info "This is info"
info2 "This is info2"

# cat test.txt

################################################
info "Done"
footer
