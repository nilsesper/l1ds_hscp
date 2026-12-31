
## REKBMTF step: submission on CRAB

Run all commands from the `L1DS_HSCP/` directory, after `source env.sh`.

### Config file
All tasks are defined in one config file, e.g. `input_cfg_data_2025.yaml`. The entries in `common` are the same for all tasks:
```yaml
common:
  data_type: "data"
  input_lumi_mask: "https://cms-service-dqmdc.web.cern.ch/CAF/certification/Collisions25/Cert_Collisions2025_391658_398903_Golden.json"

tasks:
  - data_label: "ScoutingSelection_2025E_395971_396121"
    input_das_name: "/L1ScoutingSelection/Run2025E-v1/L1SCOUT"
    input_run_range: "395971-396121"
```
- `data_label` identifies the task and must be unique in the file. Only use underscores.
- `input_run_range` can be empty (`""`) to process all runs.
- CRAB allows at most 10000 jobs per task. `DATASET_COLLECTION_NILS/cms_das/crab_submission_splitting.py` finds suitable run ranges, and prints them in this format.

### Submit
- Submit all tasks in the config file which are not submitted yet:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/submit.py --input REKBMTF_FRANCESCO/run_crab/input_cfg_data_2025.yaml
    ```

Notes:
- Shows the new tasks, and asks before submitting them.
- Stops with an error if two tasks would process (partially) the same data.
- Each task gets its own directory `../CRAB/REKBMTF_FRANCESCO/[data_type]_[data_label]_[time]/`, with the output root files in `crab_output/`.

### Monitor
- Show the status of all tasks:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/monitor.py
    ```
- Show only the status of the tasks in the config file:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/monitor.py --input [config file]
    ```

CRAB first runs a few probe jobs, then the main jobs, and then tail jobs for the data that the main jobs did not process.

| Column | Meaning |
|---|---|
| `server`, `scheduler` | status of the task. `scheduler` can be `FAILED` although jobs are still running |
| `probe ended` | ended probe jobs / all probe jobs, successful or not |
| `main finished`, `tail finished` | finished jobs / all jobs |
| `main lost` | failed main jobs, their data is processed again by tail jobs |
| `running`, `failed` | number of running jobs, and of finally failed jobs |
| `root files` | output files / finished main and tail jobs |

Warnings are printed below the table:
- `Some blocks from dataset ... were skipped`: part of the data is not processed.
- `finished jobs have no root file`: the output of these jobs is missing.
- `failed jobs have a root file`: do not use these files, the same data can also be in the files of the tail jobs.

### Kill
- Kill one task, and keep all files:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/kill.py --submission [crab directory]
    ```
- Kill one task, and delete its full directory:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/kill.py --submission [crab directory] --delete
    ```
- Kill all tasks in the config file, and keep all files:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/kill.py --input [config file]
    ```
- Kill all tasks in the config file, and delete their full directories:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/kill.py --input [config file] --delete
    ```

Notes:
- Without `--delete`: all files are kept. The task is marked with `killed: true` in its `task_cfg.yaml`, is ignored from then on, and its data can be submitted again.
- With `--delete`: the full directory is deleted, **including the output root files**.
- **Careful:** `--input` together with `--delete` also deletes tasks that were killed earlier, if they have the same `data_label`.

### Other CRAB commands
- Show the detailed status, including the reasons of failed jobs:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/interface.py --submission [crab directory] --command "status --long --verboseErrors"
    ```
- Run failed tail jobs again:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/interface.py --submission [crab directory] --command "resubmit"
    ```
- Create the report of the processed lumisections, the json files are written to `crab_*/results/` in the crab directory:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/interface.py --submission [crab directory] --command "report"
    ```
- List all tasks of the last 30 days:
    ```bash
    python REKBMTF_FRANCESCO/run_crab/interface.py --command "tasks --days=30"
    ```

Do not kill tasks with this script, because they would not be marked as killed. Use `kill.py`.
