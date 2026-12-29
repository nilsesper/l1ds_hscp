#!/usr/bin/env bash
set -Eeuo pipefail
source "${BASE_DIR:?source env.sh first}/lib/bash/init.sh"
enable_error_trap
SCRIPT_DIR="$(script_dir)"
WORKING_DIR="$(pwd)"
header "$(relative_script_path)"

################################################
###### some hardcoded definitions
### CMSSW folder subdir name
CMSSW_SUBDIR_NAME="REKBMTF-FRANCESCO"

################################################
info "Start removing the ${CMSSW_SUBDIR_NAME} CMSSW environment"

################################################
###### go to CMSSW/ folder, and create subdir
info "Removing subdirectory ${CMSSW_SUBDIR_NAME}/ in CMSSW/ folder"
cd "${BASE_DIR}/../CMSSW"
rm -rf "${CMSSW_SUBDIR_NAME}"

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
