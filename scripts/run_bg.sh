#!/bin/bash
# Temperature sweep for the two-opamp bandgap core -> VREF, IQ, TC.
# usage: run_bg.sh <tag> [r1] [r2] [rout] [rb] [wm4] [wt] [wd] [wl] [w2] [w2p] [wm] [vdd]
set -e
D="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$D/netlist"
MODEL="${GF180_SPECTRE_MODEL:?Set GF180_SPECTRE_MODEL to local gf180mcu_spectre.scs}"
TAG=${1:-base}; R1=${2:-5k}; R2=${3:-53.65k}; ROUT=${4:-22.5k}; RB=${5:-400k}
WM4=${6:-8.7u}; WT=${7:-8u}; WD=${8:-16u}; WL=${9:-8u}; W2=${10:-16u}; W2P=${11:-8u}; WM=${12:-8u}; VDD=${13:-1.8}; LO=${14:-1u}
RUN=$D/sim/runs/$TAG
rm -rf "$RUN"; mkdir -p "$RUN" $D/results
RES=$D/results/$TAG.csv
echo "T_C,Vref_V,Iq_uA" > "$RES"

gen () {  # $1 = temperature, $2 = output file
  sed -e "s|@MODEL@|$MODEL|g" \
      -e "s|@VDD@|$VDD|g" -e "s|@R1@|$R1|g" -e "s|@R2@|$R2|g" \
      -e "s|@ROUT@|$ROUT|g" -e "s|@RB@|$RB|g" -e "s|@WM4@|$WM4|g" \
      -e "s|@WT@|$WT|g" -e "s|@WD@|$WD|g" -e "s|@WL@|$WL|g" \
      -e "s|@W2@|$W2|g" -e "s|@W2P@|$W2P|g" -e "s|@WM@|$WM|g" -e "s|@LO@|$LO|g" \
      -e "s|@TEMP@|$1|g" "$SRC/bg_core.scs" > "$2"
}

for T in -40 -20 0 20 27 40 60 80 100 120 140; do
  gen "$T" "$RUN/bg_$T.scs"
  if ! spectre "$RUN/bg_$T.scs" -f nutascii -o "$RUN/r_$T.raw" > "$RUN/l_$T.log" 2>&1; then
    echo "FAIL T=$T"; grep -m3 -E "ERROR" "$RUN/l_$T.log"; continue
  fi
  python3 - "$T" "$RUN/r_$T.raw/bg_$T.raw" "$RES" "$D/scripts" <<'PY'
import sys
T, raw, out, sp = sys.argv[1:5]
sys.path.insert(0, sp)
from nutascii import load_plots
d = load_plots(raw)[0]
v = float(d['o'][0]); iq = -float(d['Vdd:p'][0]) * 1e6
open(out, 'a').write("%s,%.6f,%.4f\n" % (T, v, iq))
PY
done

python3 - "$RES" <<'PY'
import sys, csv
rows = list(csv.DictReader(open(sys.argv[1])))
if len(rows) < 3:
    print("too few points:", len(rows)); sys.exit(1)
Ts = [float(r['T_C']) for r in rows]
Vs = [float(r['Vref_V']) for r in rows]
Iq = [float(r['Iq_uA']) for r in rows]
vmax, vmin = max(Vs), min(Vs)
i27 = Ts.index(27.0) if 27.0 in Ts else len(Ts) // 2
v27 = Vs[i27]
tc = (vmax - vmin) / v27 / (max(Ts) - min(Ts)) * 1e6
print("%-14s Vref27=%.7f V  spread=%7.4f mV  TC=%8.3f ppm/C  Iq27=%7.2f uA"
      % (sys.argv[1].split('/')[-1].replace('.csv',''), v27, (vmax - vmin) * 1e3, tc, Iq[i27]))
PY
