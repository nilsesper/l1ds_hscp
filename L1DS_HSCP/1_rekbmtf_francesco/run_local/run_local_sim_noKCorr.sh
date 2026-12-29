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
### CMSSW version to be used
CMSSW_VERSION="CMSSW_15_0_10"

################################################
info "Run REKBMTF step on local file"

################################################
###### command line argument handling
### define and check argument syntax of this script
N_ARGUMENTS=2
ARGUMENT_DESCRIPTION="<INPUT_FILE> <OUTPUT_FILE>"
if [ "$#" -ne $N_ARGUMENTS ]; then
    error "Usage: $0 ${ARGUMENT_DESCRIPTION}"
    error "Error: expected ${N_ARGUMENTS} arguments, got $#"
    exit 1
fi
### extract argument information
INPUT_FILE="$(realpath -e -- "$1")"
OUTPUT_FILE="$(realpath -m -- "$2")"
### print file paths
info2 "Input file:  ${INPUT_FILE}"
info2 "Output file: ${OUTPUT_FILE}"

################################################
###### go to proper directory and prepare environment
info "Go to proper execution directory and prepare environment"
cd "${BASE_DIR}/../CMSSW"
cd "${CMSSW_SUBDIR_NAME}/"
cd "${CMSSW_VERSION}/src/"
info2 "Initializing CMSSW environment"
cmsenv
cd L1TriggerScouting/Utilities/python
info2 "Execution directory: $(realpath .)"

################################################
###### run the file
info "Run the executable on the input file"
CMSSW_CONFIG_FILE="${BASE_DIR}/1_rekbmtf_francesco/cmssw_config/kbmtFlatTableProducerSimulation_noKCorr_cfg.py"
cmsRun ${CMSSW_CONFIG_FILE} inputFiles=file:${INPUT_FILE} outputFile=file:${OUTPUT_FILE}

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
