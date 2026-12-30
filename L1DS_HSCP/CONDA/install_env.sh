#!/usr/bin/env bash
### install the conda environment from conda_env.yaml into a new directory
### install_env.sh <ENV_DIR>
set -Eeuo pipefail
### relative path, because this must also work before env.sh was sourced
source "$(dirname -- "$(realpath -- "${BASH_SOURCE[0]}")")/../lib/bash/init.sh"
enable_error_trap
SCRIPT_DIR="$(script_dir)"
header "$(relative_script_path)"

################################################
require_args 1 "<ENV_DIR>" "$@"
ENV_DIR="$(realpath -m -- "$1")"
INPUT_FILE="${SCRIPT_DIR}/conda_env.yaml"
info "Installing conda environment"
info2 "Input file:  ${INPUT_FILE}"
info2 "Environment: ${ENV_DIR}"
if [[ -e "${ENV_DIR}" ]]; then
    error "Error: ${ENV_DIR} exists already"
    exit 1
fi

################################################
### download to a temporary directory, the default is the small afs home directory
CACHE_DIR="$(mktemp -d "/tmp/${USER}_conda_XXXXXX")"
trap 'rm -rf -- "${CACHE_DIR}"' EXIT
export CONDA_PKGS_DIRS="${CACHE_DIR}/conda" PIP_CACHE_DIR="${CACHE_DIR}/pip"
unset PYTHONPATH
/usr/bin/conda env create -p "${ENV_DIR}" -f "${INPUT_FILE}"

################################################
info "Done"
info "[!] To use it, overwrite the conda environment directory in lib/constants_common.py:"
info2 "CONDA_ENV_DIR=\"${ENV_DIR}\""
footer
