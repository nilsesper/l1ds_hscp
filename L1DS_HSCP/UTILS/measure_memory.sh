#!/usr/bin/env bash
set -Eeuo pipefail
source "${BASE_DIR:?source env.sh first}/lib/bash/init.sh"
enable_error_trap
header "$(relative_script_path)"

################################################
###### run the command given as arguments, and measure it with the system time command
printf "${WHITE}run command: ${YELLOW}$*${CLEAR}\n"
RESULT_FILE="$(mktemp)"
/usr/bin/time -o "${RESULT_FILE}" -f "%M %E %U %S %P %w %F" "$@"

################################################
###### print the result
read -r MEMORY_KB TIME TIME_USER TIME_SYSTEM CPU WAITS PAGE_FAULTS < "${RESULT_FILE}"
rm "${RESULT_FILE}"
info "command finished. result:"
info2 "maximum memory:    $((MEMORY_KB / 1024)) MB"
info2 "total time:        ${TIME}"
info2 "cpu time program:  ${TIME_USER} s"
info2 "cpu time system:   ${TIME_SYSTEM} s"
info2 "cpu usage:         ${CPU}"
info2 "waits:             ${WAITS}"
info2 "major page faults: ${PAGE_FAULTS}"
footer
