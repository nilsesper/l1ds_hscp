
BRILCALC="${HOME}/.local/bin/brilcalc"

### determine luminosity from processed lumisections from crab output
$BRILCALC lumi -b "STABLE BEAMS" -u /fb \
    --normtag /cvmfs/cms-bril.cern.ch/cms-lumi-pog/Normtags/normtag_BRIL.json \
    -i ../CRAB/REKBMTF-FRANCESCO_dataScoutingSelection_2025B_2026-12-29_17-41-48/crab_REKBMTF-FRANCESCO_dataScoutingSelection_2025B_2026-12-29_17-41-48/results/processedLumis.json
