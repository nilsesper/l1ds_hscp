#!/usr/bin/env bash
#set -e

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

### path to the conda environment
CONDA_ENV_DIR="/eos/user/n/nesper/conda/envs/nils-v1"

################################################
printf "${YELLOW}Start preparing the environment${CLEAR}\n"

################################################
###### init voms grid proxy
voms-proxy-init --voms cms --valid 192:00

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
###### conda environment
printf "${YELLOW}Activating conda environment at ${CONDA_ENV_DIR}${CLEAR}\n"
### initialize conda
eval "$(/usr/bin/conda shell.bash hook)"
### activate conda environment
conda activate ${CONDA_ENV_DIR}

################################################
# ###### python path preparation, to include the custom code as libraries
printf "${YELLOW}Adding variables to PYTHONPATH${CLEAR}\n"
### l1ds_hscp_tools library base path
PATH_l1ds_hscp_tools="${SCRIPT_DIR}/l1ds_hscp_tools"
export PYTHONPATH="${PYTHONPATH}:${PATH_l1ds_hscp_tools}"
printf "${YELLOW}    PYTHONPATH += ${PATH_l1ds_hscp_tools}${CLEAR}\n"

################################################
###### go back to the initial working directory, to not break anything
printf "${YELLOW}Going back to the initial working directory ${INITIAL_WDIR}${CLEAR}\n"
cd "${INITIAL_WDIR}"

################################################
printf "${YELLOW}Done preparing the environment${CLEAR}\n"

