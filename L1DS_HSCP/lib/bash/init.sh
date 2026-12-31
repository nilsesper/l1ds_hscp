#!/usr/bin/env bash

### source all library components
_LIB_DIR="$(dirname -- "$(realpath -- "${BASH_SOURCE[0]}")")"
for _lib_file in color console path arguments constants checks; do
    source "${_LIB_DIR}/${_lib_file}.sh"
done
unset _lib_file

### stop if the script belongs to another copy of the repository than the sourced env.sh
_caller="$(realpath -- "${BASH_SOURCE[1]:-${_LIB_DIR}}")"
if [[ "${_caller}" != "${_LIB_DIR%/lib/bash}/"* ]]; then
    error "Error: ${_caller} is not in ${_LIB_DIR%/lib/bash}: source the env.sh of this copy first"
    exit 1
fi
unset _caller

