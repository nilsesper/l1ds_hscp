#!/usr/bin/env bash
set -Eeuo pipefail
source "${BASE_DIR:?source env.sh first}/lib/bash/init.sh"
enable_error_trap
SCRIPT_DIR="$(script_dir)"
WORKING_DIR="$(pwd)"
header "$(relative_script_path)"

################################################
###### some hardcoded definitions
PROCESSING_STEP="SKIMMING_FRANCESCO"
check_valid_processing_step "${PROCESSING_STEP}"

################################################
info "Start removing the ${PROCESSING_STEP} CMSSW environment"

################################################
###### go to CMSSW/ folder, and create subdir
info "Removing subdirectory ${PROCESSING_STEP}/ in CMSSW/ folder"
cd "${BASE_DIR}/../CMSSW"
rm -rf "${PROCESSING_STEP}"

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
