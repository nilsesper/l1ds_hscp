#!/usr/bin/env bash
set -Eeuo pipefail
source "${BASE_DIR:?source env.sh first}/lib/bash/init.sh"
enable_error_trap
header "$(relative_script_path)"

################################################
###### names of the directories to rename, every "-" is replaced by "_"
STEPS="SIMULATION_CECILE DATASET_COLLECTION_NILS REKBMTF_FRANCESCO REKBMTF_CECILE REKBMTF_ANALYSIS_NILS SKIMMING_FRANCESCO SKIMMING_NILS CATEGORIZATION_FRANCESCO COMBINE_FRANCESCO"

################################################
###### only start if everything is committed, so that everything can be undone
cd "${BASE_DIR}"
if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
    error "There are uncommitted changes, please commit them first"
    exit 1
fi

################################################
for OLD in ${STEPS}; do
    NEW="${OLD//-/_}"
    info "${OLD} -> ${NEW}"

    ### rename the directory
    git mv "${OLD}" "${NEW}"

    ### rename the files which have the step in their name, e.g. create_REKBMTF_FRANCESCO_CMSSW.sh
    for FILE in $(git ls-files "*${OLD}*"); do
        info2 "rename file ${FILE}"
        git mv "${FILE}" "${FILE//${OLD}/${NEW}}"
    done

    ### replace the name inside of all files
    # names of already submitted crab tasks (REKBMTF-FRANCESCO_data...) stay as they are
    for FILE in $(git grep -lP "${OLD}(?!_data)" -- .); do
        info2 "replace name in ${FILE}"
        perl -pi -e "s/${OLD}(?!_data)/${NEW}/g" "${FILE}"
    done
done

################################################
###### move the file formats to their processing steps
info "Move the file formats"
CONSTANTS="lib/python/constants"
### skimming.py only contains SKIMMING_NILS
git mv "${CONSTANTS}/skimming.py" "SKIMMING_NILS/constants.py"
### rekbmtf.py contains REKBMTF_CECILE first, and then REKBMTF_FRANCESCO -> split it at the header of REKBMTF_FRANCESCO
LINE="$(grep -n "^###### REKBMTF_FRANCESCO" "${CONSTANTS}/rekbmtf.py" | cut -d: -f1)"
{ printf '\nimport numpy as np\n\n'; tail -n "+$((LINE - 1))" "${CONSTANTS}/rekbmtf.py"; } > "REKBMTF_FRANCESCO/constants.py"
head -n "$((LINE - 2))" "${CONSTANTS}/rekbmtf.py" > "REKBMTF_CECILE/constants.py"
git rm -q -f "${CONSTANTS}/rekbmtf.py"
git add "REKBMTF_FRANCESCO/constants.py" "REKBMTF_CECILE/constants.py"
### remove the imports of the moved files
sed -i -e "/^from .rekbmtf import/d" -e "/^from .skimming import/d" "${CONSTANTS}/__init__.py"

################################################
info "Done, nothing is committed yet"
info2 "check the changes:  git diff HEAD"
info2 "undo everything:    git reset --hard"
footer
