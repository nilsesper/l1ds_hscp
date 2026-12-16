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
### CMSSW checkout to be used
# CMSSW_CHECKOUT_TOPIC="cecilecaillol:hscp_kbmtf" # Cecile's original modified KBMTF algorithm, taking multi-BX inputs, with integer variables
CMSSW_CHECKOUT_TOPIC="FrancescoLR02:modKBMTF" # Francesco's further modified KBMTF algorithm, taking multi-BX inputs, with floating point variables

################################################
printf "${YELLOW}Start preparing the REKBMTF CMSSW environment${CLEAR}\n"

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
###### go to CMSSW/ folder, and create subdir
printf "${YELLOW}Creating subdirectory ${CMSSW_SUBDIR_NAME}/ in CMSSW/ folder${CLEAR}\n"
cd "${SCRIPT_DIR}/../CMSSW"
mkdir "${CMSSW_SUBDIR_NAME}"
cd "${CMSSW_SUBDIR_NAME}/"

################################################
###### prepare CMSSW instance and use proper checkout
printf "${YELLOW}Preparing CMSSW instance of version ${CMSSW_VERSION}${CLEAR}\n"
cmsrel "${CMSSW_VERSION}"
cd "${CMSSW_VERSION}/src/"
cmsenv
git cms-init
printf "${YELLOW}Use proper CMSSW git checkout ${CMSSW_CHECKOUT_TOPIC}${CLEAR}\n"
git cms-checkout-topic -u "${CMSSW_CHECKOUT_TOPIC}"

################################################
###### compile CMSSW once
printf "${YELLOW}Compile the CMSSW instance once${CLEAR}\n"
scram b -j 8

################################################
###### go back to the initial working directory, to not break anything
printf "${YELLOW}Going back to the initial working directory ${INITIAL_WDIR}${CLEAR}\n"
cd "${INITIAL_WDIR}"



