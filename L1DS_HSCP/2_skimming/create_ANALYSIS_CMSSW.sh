#!/usr/bin/env bash
set -Eeuo pipefail
source "$(dirname -- "$(realpath -- "${BASH_SOURCE[0]}")")/../lib/bash/init.sh"
enable_error_trap
SCRIPT_DIR="$(script_dir)"
WORKING_DIR="$(pwd)"
header "$(relative_script_path)"

################################################
###### some hardcoded definitions
### CMSSW folder subdir name
CMSSW_SUBDIR_NAME="ANALYSIS"
### CMSSW version to be used
CMSSW_VERSION="CMSSW_15_0_10"

################################################
info "Start preparing the ${CMSSW_SUBDIR_NAME} CMSSW environment"

################################################
###### go to CMSSW/ folder, and create subdir
info "Creating subdirectory ${CMSSW_SUBDIR_NAME}/ in CMSSW/ folder"
cd "${SCRIPT_DIR}/../CMSSW"
mkdir "${CMSSW_SUBDIR_NAME}"
cd "${CMSSW_SUBDIR_NAME}/"

################################################
###### prepare CMSSW instance and use proper checkout
info "Preparing CMSSW instance of version ${CMSSW_VERSION}"
info2 "Initialize the CMSSW instance"
cmsrel "${CMSSW_VERSION}"
cd "${CMSSW_VERSION}/src/"
cmsenv
git cms-init
info2 "Use proper additional git repository from Cecile / Francesco"
git clone -b hscp https://github.com/FrancescoLR02/L1ScoutingAnalysis_HSCP.git L1ScoutingAnalysisRDataFrame

################################################
###### compile CMSSW once
info "Compile the CMSSW instance once"
scram b -j 8

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
