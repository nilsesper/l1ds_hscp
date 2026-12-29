#!/usr/bin/env bash
### write all packages of the conda environment CONDA_ENV_DIR to conda_env.yaml, next to this script
set -Eeuo pipefail
### relative path, because this must also work before env.sh was sourced
source "$(dirname -- "$(realpath -- "${BASH_SOURCE[0]}")")/../lib/bash/init.sh"
enable_error_trap
SCRIPT_DIR="$(script_dir)"
header "$(relative_script_path)"

################################################
OUTPUT_FILE="${SCRIPT_DIR}/conda_env.yaml"
info "Exporting conda environment ${CONDA_ENV_DIR}"
info2 "Output file: ${OUTPUT_FILE}"

### conda does not complain about a wrong path, it would just write an empty list
if [[ ! -d "${CONDA_ENV_DIR}/conda-meta" ]]; then
    error "Error: ${CONDA_ENV_DIR} is no conda environment"
    exit 1
fi

### PYTHONPATH could add packages from outside of the environment
unset PYTHONPATH
### the lines "name:" and "prefix:" only describe the location of the old environment
/usr/bin/conda env export -p "${CONDA_ENV_DIR}" --no-builds | grep -vE '^(name|prefix):' > "${OUTPUT_FILE}.tmp"
### replace the old file only if the export worked
mv -- "${OUTPUT_FILE}.tmp" "${OUTPUT_FILE}"

info "Done"
footer
