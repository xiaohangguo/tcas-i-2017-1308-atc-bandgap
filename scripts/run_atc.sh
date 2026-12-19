#!/bin/bash
# ATC sweep runner.
# usage: run_atc.sh <tag> <winj> [ratc] [r1] [r2] [rout] [wm4] [lo]
set -e
D="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$D/netlist"
MODEL="${GF180_SPECTRE_MODEL:?Set GF180_SPECTRE_MODEL to local gf180mcu_spectre.scs}"
TAG=${1:-a0}; WINJH=${2:-0.5u}; RATC=${3:-150k}; R1=${4:-15k}; R2=${5:-161k}
ROUT=${6:=69.9k}; WM4=${7:-8.2u}; LO=${8:-8u}; RATCL=${9:-220k}; WINJL=${10:-0.5u}; LTL=${11:-20u}; WST=${12:-0.6u}; RST=${13:-2meg}; WM5=${18:-8u}; RW=${14:-2u}; RL1=${15:-94u}; RL2=${16:-1011u}; RLO=${17:-439u}
RUN=$D/sim/atc/$TAG
rm -rf "$RUN"; mkdir -p "$RUN" $D/results
RES=$D/results/$TAG.csv
echo "T_C,Vref_V,Iq_uA" > "$RES"

for T in -40 -20 0 20 27 40 60 80 100 120 140; do
  sed -e "s|@MODEL@|$MODEL|g" -e "s|vpnp_10x10|${QP:-vpnp_10x10}|g" -e "s|@VDD@|1.8|g" -e "s|@R1@|$R1|g" -e "s|@R2@|$R2|g" \
      -e "s|@ROUT@|$ROUT|g" -e "s|@RB@|400k|g" -e "s|@WM4@|$WM4|g" \
      -e "s|@WT@|8u|g" -e "s|@WD@|16u|g" -e "s|@WL@|8u|g" -e "s|@W2@|16u|g" \
      -e "s|@W2P@|8u|g" -e "s|@WM@|8u|g" -e "s|@LO@|$LO|g" \
      -e "s|@WPT@|8u|g" -e "s|@RATC@|$RATC|g" -e "s|@RATCL@|$RATCL|g" -e "s|@WINJH@|$WINJH|g" -e "s|@WINJL@|$WINJL|g" -e "s|@LTL@|$LTL|g" -e "s|@WST@|$WST|g" -e "s|@RST@|$RST|g" -e "s|@RW@|$RW|g" -e "s|@RL1@|$RL1|g" -e "s|@RL2@|$RL2|g" -e "s|@RLO@|$RLO|g" -e "s|@WM5@|$WM5|g" \
      -e "s|@TEMP@|$T|g" $SRC/bg_core.scs > "$RUN/bg_$T.scs"
  if ! spectre "$RUN/bg_$T.scs" -f nutascii -o "$RUN/r_$T.raw" > "$RUN/l_$T.log" 2>&1; then
    echo "FAIL T=$T"; grep -m2 -E "ERROR" "$RUN/l_$T.log"; continue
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
Ts = [float(r['T_C']) for r in rows]; Vs = [float(r['Vref_V']) for r in rows]; Iq = [float(r['Iq_uA']) for r in rows]
vmax, vmin = max(Vs), min(Vs)
i27 = Ts.index(27.0) if 27.0 in Ts else len(Ts)//2
v27 = Vs[i27]
tc = (vmax - vmin) / v27 / (max(Ts) - min(Ts)) * 1e6
print("%-10s V27=%.7f spread=%7.4f mV TC=%8.3f ppm/C Iq=%6.2f uA  (lo=%.6f mid=%.6f hi=%.6f)"
      % (sys.argv[1].split('/')[-1].replace('.csv',''), v27, (vmax-vmin)*1e3, tc, Iq[i27], Vs[0], Vs[i27], Vs[-1]))
PY
