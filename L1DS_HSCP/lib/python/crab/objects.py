
import dataclasses

#######################################################

### input data of one crab task, as written by the user in the main config file
# kw_only: all entries have to be given with their name
# frozen: the entries can not be changed afterwards
@dataclasses.dataclass(kw_only=True, frozen=True)
class TaskInput:
    data_type: str          # "data" or "sim"
    data_label: str         # short name of the data, e.g. "ScoutingSelection_2025E_395971-396121"
    input_das_name: str     # name of the dataset in das
    input_lumi_mask: str    # url or path of the lumi mask json
    input_run_range: str    # e.g. "395971-396121", empty string = all runs
    output_storage: str     # name of the storage for the root files, as defined in constants.STORAGE, e.g. "EOS_NESPER"

### one crab task, exactly as it is stored in the task config file in the crab submission directory
# has all entries of TaskInput, and additionally the info about the submission
@dataclasses.dataclass(kw_only=True, frozen=True)
class Task(TaskInput):
    processing_step: str    # e.g. "REKBMTF_FRANCESCO"
    submission_name: str    # name of the submission directory
    submission_path: str    # absolute path of the submission directory
    output_directory: str   # directory of the root files, relative to the paths of the storage
    killed: bool = False    # True = killed with kill.py, the task is ignored from then on
    git_commit: str = ""    # git commit of the code at the time of the submission, "-dirty" at the end = there were uncommitted changes

### number of jobs in each state, as shown by "crab status --long"
@dataclasses.dataclass(kw_only=True, frozen=True)
class JobCounts:
    unsubmitted: int = 0
    idle: int = 0
    running: int = 0
    transferring: int = 0
    finished: int = 0
    failed: int = 0         # finally failed
    toRetry: int = 0        # failed, but crab tries again automatically
    held: int = 0
    killed: int = 0
    rescheduled: int = 0    # only main jobs: finally failed, the lost lumisections are processed again by tail jobs
    no_output: int = 0      # only probe jobs: ended, crab does not show here whether they worked or failed

    ### number of jobs in all states together
    def total(self):
        return sum(dataclasses.astuple(self))

### status of one crab task, as shown by "crab status --long"
@dataclasses.dataclass(kw_only=True, frozen=True)
class TaskStatus:
    server: str             # status on the crab server, e.g. "SUBMITTED"
    scheduler: str          # status on the scheduler, e.g. "RUNNING". [!] can be "FAILED" although jobs are still running
    failure_message: str    # failure message from the crab server, empty if there is none
    warnings: list[str]     # all warnings from crab, e.g. about skipped blocks
    probe_jobs: JobCounts
    main_jobs: JobCounts
    tail_jobs: JobCounts
    job_states: dict[str, str]  # state of each single job, e.g. {"12": "finished", "1-3": "running"} (12 = main job, 1-3 = tail job)

### output root files of one crab task, compared with the states of the jobs
@dataclasses.dataclass(kw_only=True, frozen=True)
class OutputFiles:
    n_files: int            # number of root files
    good: list[str]         # paths of the root files of all finished jobs, relative to the output directory
    missing: list[str]      # finished jobs without a root file
    from_failed: list[str]  # failed or rescheduled jobs with a root file. [!] the same data can also be in the files of the tail jobs

