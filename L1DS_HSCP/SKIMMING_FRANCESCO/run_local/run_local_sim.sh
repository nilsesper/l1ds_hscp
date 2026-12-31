#!/usr/bin/env bash
set -Eeuo pipefail
source "${BASE_DIR:?source env.sh first}/lib/bash/init.sh"
enable_error_trap
WORKING_DIR="$(pwd)"
header "$(relative_script_path)"

################################################
###### some hardcoded definitions
PROCESSING_STEP="SKIMMING_FRANCESCO"
check_valid_processing_step "${PROCESSING_STEP}"

################################################
###### command line argument handling
require_args 2 "<INPUT_FILE> <OUTPUT_FILE>" "$@"
INPUT_FILE="$(realpath -e -- "$1")"
OUTPUT_FILE="$(realpath -m -- "$2")"
SKIM_FILE="${OUTPUT_FILE%.root}_wdupl.root"
info2 "Input file:  ${INPUT_FILE}"
info2 "Skim file:   ${SKIM_FILE}"
info2 "Output file: ${OUTPUT_FILE}"

################################################
###### go to proper directory and prepare environment
cd "${BASE_DIR}/../CMSSW/${PROCESSING_STEP}/${SKIMMING_FRANCESCO_CMSSW}/src/"
cmsenv
cd L1ScoutingAnalysisRDataFrame/NtupleAnalyzer/scripts

################################################
###### run skimming and duplicate removal
info "Run the skimming"
python3 ModFinalSelection_SlowNoFilter.py "${INPUT_FILE}" "${SKIM_FILE}"
info "Run the duplicate removal"
./RemoveDuplicate.exe "${SKIM_FILE}" "${OUTPUT_FILE}"

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
