
import dataclasses

#######################################################

### one crab task, exactly as it is stored in the task config file in the crab submission directory
# kw_only: all entries have to be given with their name
# frozen: the entries can not be changed afterwards
@dataclasses.dataclass(kw_only=True, frozen=True)
class Task:
    ### input data
    data_type: str          # "data" or "sim"
    data_label: str         # short name of the data, e.g. "ScoutingSelection_2025E_395971-396121"
    input_das_name: str     # name of the dataset in das
    input_lumi_mask: str    # url or path of the lumi mask json
    input_run_range: str    # e.g. "395971-396121", empty string = all runs
    ### submission
    processing_step: str    # e.g. "REKBMTF_FRANCESCO"
    submission_name: str    # name of the submission directory
    submission_path: str    # absolute path of the submission directory
    dry_run: bool           # True if the task was only tested, and not submitted

