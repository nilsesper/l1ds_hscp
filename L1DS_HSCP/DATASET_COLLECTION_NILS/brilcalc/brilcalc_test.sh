
BRILCALC="${HOME}/.local/bin/brilcalc"

### number of colliding bxs: should be 2448, not 2460
$BRILCALC beam -f 11200 -b "STABLE BEAMS" -o /tmp/${USER}_beam.csv
head -4 /tmp/${USER}_beam.csv

### intensities per bx, only the beginning of the first lines
$BRILCALC beam -f 11200 -b "STABLE BEAMS" --xing -o /tmp/${USER}_beam_xing.csv
head -3 /tmp/${USER}_beam_xing.csv | cut -c1-3000
