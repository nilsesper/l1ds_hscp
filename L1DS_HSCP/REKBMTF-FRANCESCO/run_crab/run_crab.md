
# REKBMTF step

## For DATA file

### Preparation of input config
```
data_type: "data"
data_label: "ScoutingSelection_2025B"
input_das_name: "/L1ScoutingSelection/Run2025B-v1/L1SCOUT"
input_lumi_mask: "https://cms-service-dqmdc.web.cern.ch/CAF/certification/Collisions25/Cert_Collisions2025_391658_398903_Golden.json"
input_run_range: "392000-392158" # dataset_range=391531-392158
```

### Submission to CRAB
```
python REKBMTF-FRANCESCO/run_crab/submit_crab.py --input REKBMTF-FRANCESCO/run_crab/input_cfg.yaml
```

### Monitoring of CRAB jobs
```
python REKBMTF-FRANCESCO/run_crab/interface_crab.py --submission ../CRAB/REKBMTF-FRANCESCO_dataScoutingSelection_2025B_2026-12-29_16-31-30/
```

### Collection of output files
```
```

