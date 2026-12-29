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
### CMSSW version to be used
CMSSW_VERSION="CMSSW_14_0_18"

################################################
info "Start preparing the ${CMSSW_SUBDIR_NAME} CMSSW environment"

################################################
###### go to CMSSW/ folder, and create subdir
info "Creating subdirectory ${CMSSW_SUBDIR_NAME}/ in CMSSW/ folder"
cd "${BASE_DIR}/../CMSSW"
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
info2 "Use proper CMSSW git checkout from Cecile"
git cms-checkout-topic -u cecilecaillol:hscp_simulate # Cecile's original modified version, which extends the BX range and simulation time, in order to properly simulate slow particles
### add more files
info2 "Add files from additional repository of Cecile"
git cms-addpkg Configuration/Generator
mkdir -p Configuration/Generator/data
git clone https://github.com/cecilecaillol/HSCP_generation.git 
cp HSCP_generation/extramasses/* Configuration/Generator/data/. # adds parameter files for additional mass points not supported centrally
rm -rf HSCP_generation/extramasses

################################################
###### compile CMSSW once
info "Compile the CMSSW instance once"
scram b -j 8

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
