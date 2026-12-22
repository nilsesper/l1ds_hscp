#!/usr/bin/env bash
[[ -n "${_LIB_CONSTANTS_LOADED:-}" ]] && return 0
_LIB_CONSTANTS_LOADED=1

################################################

### absolute path to conda environment
CONDA_ENV_DIR="/eos/user/n/nesper/conda/envs/nils-v1"

### minimum time the voms proxy must be valid, if less it is renewed and a password is asked (hours:minutes)
VOMS_MIN_VALID="48:00"

