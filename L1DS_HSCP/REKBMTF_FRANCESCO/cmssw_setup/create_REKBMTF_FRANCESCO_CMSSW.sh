#!/usr/bin/env bash
set -Eeuo pipefail
source "${BASE_DIR:?source env.sh first}/lib/bash/init.sh"
enable_error_trap
SCRIPT_DIR="$(script_dir)"
WORKING_DIR="$(pwd)"
header "$(relative_script_path)"

################################################
###### some hardcoded definitions
PROCESSING_STEP="REKBMTF_FRANCESCO"
check_valid_processing_step "${PROCESSING_STEP}"

################################################
info "Start preparing the ${PROCESSING_STEP} CMSSW environment"

################################################
###### go to CMSSW/ folder, and create subdir
info "Creating subdirectory ${PROCESSING_STEP}/ in CMSSW/ folder"
cd "${BASE_DIR}/../CMSSW"
mkdir "${PROCESSING_STEP}"
cd "${PROCESSING_STEP}/"

################################################
###### prepare CMSSW instance and use proper checkout
info "Preparing CMSSW instance of version ${REKBMTF_FRANCESCO_CMSSW}"
info2 "Initialize the CMSSW instance"
cmsrel "${REKBMTF_FRANCESCO_CMSSW}"
cd "${REKBMTF_FRANCESCO_CMSSW}/src/"
cmsenv
git cms-init
info2 "Use proper CMSSW git checkout from Francesco"
git cms-checkout-topic -u FrancescoLR02:modKBMTF # Francesco's further modified KBMTF algorithm, taking multi-BX inputs, with floating point variables

################################################
###### compile CMSSW once
info "Compile the CMSSW instance once"
scram b -j 8

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
