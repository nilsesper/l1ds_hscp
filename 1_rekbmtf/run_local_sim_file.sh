#!/usr/bin/env bash
set -e

################################################
###### some hardcoded definitions

### terminal colors
CLEAR="\033[0m"
GRAY="\033[0;37m"
RED="\033[0;31m"
GREEN="\033[1;32m"
BLUE="\033[0;36m"
YELLOW="\033[0;33m"
WHITE="\033[1;37m"

### CMSSW folder subdir name
CMSSW_SUBDIR_NAME="REKBMTF"
### CMSSW version to be used
CMSSW_VERSION="CMSSW_15_0_10"

################################################
printf "${YELLOW}Run REKBMTF step on local file${CLEAR}\n"

################################################
###### command line argument handling
### define and check argument syntax of this script
N_ARGUMENTS=2
ARGUMENT_DESCRIPTION="<INPUT_FILE> <OUTPUT_FILE>"
if [ "$#" -ne $N_ARGUMENTS ]; then
    printf "${YELLOW}Usage: $0 ${ARGUMENT_DESCRIPTION}${CLEAR}\n" >&2
    printf "${RED}Error: expected ${N_ARGUMENTS} arguments, got $#${CLEAR}\n" >&2
    exit 1
fi
### extract argument information
INPUT_FILE="$(realpath -e -- "$1")"
OUTPUT_FILE="$(realpath -m -- "$2")"
### print file paths
printf "${YELLOW}    Input file:  ${INPUT_FILE}${CLEAR}\n"
printf "${YELLOW}    Output file: ${OUTPUT_FILE}${CLEAR}\n"

################################################
###### locate initial working directory, from which this script was called
printf "${YELLOW}Locating the current working directory${CLEAR}\n"
INITIAL_WDIR="`pwd`";
printf "${YELLOW}    The initial working directory is ${INITIAL_WDIR}${CLEAR}\n"

################################################
###### locate the scripts directory
printf "${YELLOW}Locating the scripts directory${CLEAR}\n"
### find script abs path when not executing but sourcing the script
### (taken from https://stackoverflow.com/questions/4774054/reliable-way-for-a-bash-script-to-get-the-full-path-to-itself)
SCRIPT_DIR="${BASH_SOURCE[0]}";
while([ -h "${SCRIPT_DIR}" ]); do
    cd "`dirname "${SCRIPT_DIR}"`"
    SCRIPT_DIR="$(readlink "`basename "${SCRIPT_DIR}"`")";
done
cd "`dirname "${SCRIPT_DIR}"`" > /dev/null
SCRIPT_DIR="`pwd`";
printf "${YELLOW}    This script is located at ${SCRIPT_DIR}${CLEAR}\n"

################################################
###### go to proper execution folder
### CMSSW instance subdir
printf "${YELLOW}Go to subdirectory ${CMSSW_SUBDIR_NAME}/ in CMSSW/ folder${CLEAR}\n"
cd "${SCRIPT_DIR}/../CMSSW/"
cd "${CMSSW_SUBDIR_NAME}/"
cd "${CMSSW_VERSION}/src/"
### prepare CMSSW environment
printf "${YELLOW}Source CMSSW environment${CLEAR}\n"
cmsenv
### executable subdir
printf "${YELLOW}Go to subdirectory of executable${CLEAR}\n"
EXECUTABLE_DIR="L1TriggerScouting/Utilities/python"
cd "${EXECUTABLE_DIR}"

################################################
###### run the program for the given file
printf "${YELLOW}Run the executable on the input file${CLEAR}\n"
EXECUTABLE_ARGUMENTS="kbmtFlatTableProducerSimulation_cfg.py inputFiles=file:${INPUT_FILE} outputFile=file:${OUTPUT_FILE}"
cmsRun ${EXECUTABLE_ARGUMENTS}

################################################
###### go back to the initial working directory, to not break anything
printf "${YELLOW}Going back to the initial working directory ${INITIAL_WDIR}${CLEAR}\n"
cd "${INITIAL_WDIR}"



