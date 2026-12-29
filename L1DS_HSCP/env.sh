#!/usr/bin/env bash
#set -Eeuo pipefail
source "$(dirname -- "$(realpath -- "${BASH_SOURCE[0]}")")/lib/bash/init.sh"
#enable_error_trap
SCRIPT_DIR="$(script_dir)"
WORKING_DIR="$(pwd)"
header "$(relative_script_path)"

### store absolute path of {REPO_BASEDIR}/L1DS_HSCP/, used by all scripts
export BASE_DIR="${SCRIPT_DIR}"

################################################
###### go to repo dir L1DS_HSCP
cd ${SCRIPT_DIR}

################################################
###### init voms grid proxy, if not valid (of not valid for long enough)
info "Checking VOMS proxy status"
if voms-proxy-info -exists -valid "${VOMS_MIN_VALID}" >/dev/null 2>&1 \
    && voms-proxy-info -acexists cms >/dev/null 2>&1; then
    info2 "Valid VOMS proxy found, skipping VOMS proxy step"
else
    info2 "No or too old VOMS proxy found, renewing VOMS proxy"
    voms-proxy-init --voms cms --valid 192:00
fi

################################################
###### initialize conda environment
info "Activating conda environment at ${CONDA_ENV_DIR}"
eval "$(/usr/bin/conda shell.bash hook)"
### activate conda environment
conda activate ${CONDA_ENV_DIR}

################################################
###### python path preparation, to include the custom code as libraries
info "Adding variables to PYTHONPATH"
### l1ds_hscp lib base path
PATH_l1ds_hscp_lib="${SCRIPT_DIR}/lib"
export PYTHONPATH="${PYTHONPATH}:${PATH_l1ds_hscp_lib}"
info2 "PYTHONPATH += ${PATH_l1ds_hscp_lib}"

################################################
###### go back to the initial working directory, to not break anything
cd "${WORKING_DIR}"
info "Done"
footer
