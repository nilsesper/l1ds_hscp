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
info "Start preparing the ${PROCESSING_STEP} CMSSW environment"

################################################
###### go to CMSSW/ folder, and create subdir
info "Creating subdirectory ${PROCESSING_STEP}/ in CMSSW/ folder"
cd "${BASE_DIR}/../CMSSW"
mkdir "${PROCESSING_STEP}"
cd "${PROCESSING_STEP}/"

################################################
###### prepare CMSSW instance and use proper checkout
info "Preparing CMSSW instance of version ${SKIMMING_FRANCESCO_CMSSW}"
info2 "Initialize the CMSSW instance"
cmsrel "${SKIMMING_FRANCESCO_CMSSW}"
cd "${SKIMMING_FRANCESCO_CMSSW}/src/"
cmsenv
git cms-init
info2 "Use proper additional git repository from Francesco"
git clone -b hscp https://github.com/FrancescoLR02/L1ScoutingAnalysis_HSCP.git L1ScoutingAnalysisRDataFrame

################################################
###### do some small modifications, as Francesco has hardcoded some paths
info2 "Load the C++ helpers from this copy, instead of Francesco's EOS"
sed -i "s|/eos/user/f/flarover/HSCP_2025/HSCPanalysis/CMSSW_15_0_10/src|$(pwd)|g" \
    L1ScoutingAnalysisRDataFrame/NtupleAnalyzer/scripts/ModFinalSelection_Slow{Data,NoFilter}.py

################################################
###### compile CMSSW once
info "Compile the CMSSW instance once"
scram b -j 8

################################################
###### compile the C++ script from Francesco's repo
info "Compile the duplicate removal"
cd L1ScoutingAnalysisRDataFrame/NtupleAnalyzer/scripts
sed -i '1i #include <iostream>' tr_Tree.h # missing #include in Francesco's code, does not compile otherwise
./Make.sh RemoveDuplicate.cc
[ -x RemoveDuplicate.exe ] # Make.sh gives no error code if the compilation fails

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
