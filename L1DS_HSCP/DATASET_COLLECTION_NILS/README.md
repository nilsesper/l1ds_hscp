## `L1DS_HSCP/DATASET_COLLECTION_NILS/`: CMS dataset query and metadata utilities

### CMS Data Aggregation System: Find and query datasets

#### Show datasets
- Query the names of all L1 Scouting datasets from CMS DBS with:
    ```

    ```

#### Find out how to split a dataset for CRAB submission
- CRAB automatic splitting only allows up to 10000 jobs per submission (task), therefore large datasets must be submitted in parts
- Here, to have some margin, I limit the maximum job number to 8000
- The throughput varies dramatically, from ~30 to ~1000 events / second, which has dramatic impact on the splitting of course
- The script shows how the dataset should be splitted, given the Golden JSON and the throughput through the CMSSW chain (look in older submissions to get a feeling for it):
    ```
    python DATASET_COLLECTION_NILS/cms_das/crab_submission_splitting.py --lumi_mask https://cms-service-dqmdc.web.cern.ch/CAF/certification/Collisions25/Cert_Collisions2025_391658_398903_Golden.json --throughput 29 --max_jobs 8000 --dataset /L1ScoutingSelection/Run2025F-v1/L1SCOUT
    ```
- You can use the output of the script and put it in the `input_cfg.yaml` for the CRAB submission
- The CRAB submission is done in [`../REKBMTF_FRANCESCO/run_crab/`](../REKBMTF_FRANCESCO/run_crab/)

### BRILCALC: LHC beam intensity and CMS luminosity measurement


