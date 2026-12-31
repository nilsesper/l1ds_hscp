#!/usr/bin/env bash
set -Eeuo pipefail
source "${BASE_DIR:?source env.sh first}/lib/bash/init.sh"
enable_error_trap
WORKING_DIR="$(pwd)"
header "$(relative_script_path)"

################################################
###### some hardcoded definitions
PROCESSING_STEP="REKBMTF_FRANCESCO"
check_valid_processing_step "${PROCESSING_STEP}"
CMSSW_CONFIG_FILE="${BASE_DIR}/${PROCESSING_STEP}/cmssw_config/kbmtFlatTableProducerSimulation_noKCorr_cfg.py"

################################################
###### command line argument handling
require_args 2 "<INPUT_FILE> <OUTPUT_FILE>" "$@"
INPUT_FILE="$(realpath -e -- "$1")"
OUTPUT_FILE="$(realpath -m -- "$2")"
info2 "Input file:   ${INPUT_FILE}"
info2 "Output file:  ${OUTPUT_FILE}"
info2 "CMSSW config: ${CMSSW_CONFIG_FILE}"

################################################
###### go to proper directory and prepare environment
cd "${BASE_DIR}/../CMSSW/${PROCESSING_STEP}/${REKBMTF_FRANCESCO_CMSSW}/src/"
cmsenv
cd L1TriggerScouting/Utilities/python

################################################
###### run reKBMTF
info "Run the reKBMTF on simulation"
cmsRun "${CMSSW_CONFIG_FILE}" inputFiles="file:${INPUT_FILE}" outputFile="file:${OUTPUT_FILE}"

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
