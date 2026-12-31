
## REKBMTF step: Submission on CRAB

### For DATA file

#### Preparation of input config
- Input config `input_cfg.yaml` file with dataset name, luminosity mask, and run range:
    ```
    data_type: "data"
    data_label: "ScoutingSelection_2025B"
    input_das_name: "/L1ScoutingSelection/Run2025B-v1/L1SCOUT"
    input_lumi_mask: "https://cms-service-dqmdc.web.cern.ch/CAF/certification/Collisions25/Cert_Collisions2025_391658_398903_Golden.json"
    input_run_range: "392000-392158" # dataset_range=391531-392158
    ```

#### Submission to CRAB
- Submit job for specified dataset in input config:
    ```
    python REKBMTF_FRANCESCO/run_crab/submit_crab.py --input REKBMTF_FRANCESCO/run_crab/input_cfg.yaml
    ```

#### Monitoring of CRAB jobs while running
- Print CRAB status of submitted job:
    ```
    python REKBMTF_FRANCESCO/run_crab/interface_crab.py --submission ../CRAB/REKBMTF-FRANCESCO_dataScoutingSelection_2025B_2026-12-29_17-41-48/ --command "status"
    ```
    ```
    python REKBMTF_FRANCESCO/run_crab/interface_crab.py --submission ../CRAB/REKBMTF-FRANCESCO_dataScoutingSelection_2025B_2026-12-29_17-41-48/ --command "status --long"
    ```

#### Other interactions with CRAB on the submitted job
- Regarding the submitted job:
    ```
    python REKBMTF_FRANCESCO/run_crab/interface_crab.py --submission ../CRAB/REKBMTF-FRANCESCO_dataScoutingSelection_2025B_2026-12-29_16-31-30/ --command "status -h"
    ```
    ```
    python REKBMTF_FRANCESCO/run_crab/interface_crab.py --submission ../CRAB/REKBMTF-FRANCESCO_dataScoutingSelection_2025B_2026-12-29_16-31-30/ --command "kill"
    ```

#### General CRAB commands
- General CRAB commands:
    ```
    python REKBMTF_FRANCESCO/run_crab/interface_crab.py --command "tasks --days=30"
    ```
    ```
    python REKBMTF_FRANCESCO/run_crab/interface_crab.py --command "kill --task=261229_151928:nesper_crab_crab_REKBMTF-FRANCESCO_dataScoutingSelection_2025B_2026-12-29_16-19-20"
    ```

#### Collect CRAB report of finished or failed submission
- Create report JSONs to understand if all data was processed:
    ```
    python REKBMTF_FRANCESCO/run_crab/interface_crab.py --submission ../CRAB/REKBMTF-FRANCESCO_dataScoutingSelection_2025B_2026-12-29_17-41-48/ --command "report"
    ```
- The report JSON files are generated in the CRAB submission folder, in the subfolder `crab_*/results/`

#### Collection of output files after running
- Collect files of finished job:
    ```
    ```

