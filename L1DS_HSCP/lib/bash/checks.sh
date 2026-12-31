#!/usr/bin/env bash
[[ -n "${_LIB_CHECKS_LOADED:-}" ]] && return 0
_LIB_CHECKS_LOADED=1

################################################

### abort unless the processing step is defined in the common constants:
### check_valid_processing_step "<PROCESSING_STEP>"
check_valid_processing_step() {
    local processing_step="$1" valid_step
    for valid_step in ${PROCESSING_STEPS}; do
        if [ "${processing_step}" = "${valid_step}" ]; then
            return 0
        fi
    done
    error "Error: processing step ${processing_step} is not valid, choose one of ${PROCESSING_STEPS}"
    exit 1
}

