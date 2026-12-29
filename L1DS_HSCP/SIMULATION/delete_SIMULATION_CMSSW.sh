#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname -- "$(realpath -- "${BASH_SOURCE[0]}")")/../lib/bash/init.sh"
enable_error_trap
SCRIPT_DIR="$(script_dir)"
BASE_DIR="$(base_dir)"
WORKING_DIR="$(pwd)"
header "$(relative_script_path)"

################################################
###### some hardcoded definitions
### CMSSW folder subdir name
CMSSW_SUBDIR_NAME="SIMULATION"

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
