import csv, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'assets')
os.makedirs(OUT, exist_ok=True)
RES = os.path.join(ROOT, 'results')

# ---------- load data ----------
T, V, I = [], [], []
for r in csv.DictReader(open(os.path.join(RES, 'FINAL_R.csv'))):
    T.append(float(r['T_C'])); V.append(float(r['Vref_V'])); I.append(float(r['Iq_uA']))

LV, LVo = [], []
for r in csv.DictReader(open(os.path.join(RES, 'line.csv'))):
    LV.append(float(r['VDD'])); LVo.append(float(r['Vref']))

plt.rcParams.update({'font.size': 9, 'axes.grid': True, 'grid.alpha': 0.3})

# ---------- fig-01: architecture block diagram ----------
fig, ax = plt.subplots(figsize=(7.2, 4.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis('off')

def box(x, y, w, h, txt, fc='#eef4fb', ec='#3b6ea5'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                fc=fc, ec=ec, lw=1.2))
    ax.text(x + w/2, y + h/2, txt, ha='center', va='center', fontsize=8.2)

def arrow(x1, y1, x2, y2, style='-|>', ls='-'):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=11, lw=1.0, ls=ls, color='#333333'))

box(0.25, 4.55, 1.5, 0.9, 'OP1\n(PMOS pair)')
box(0.25, 3.05, 1.5, 0.9, 'OP2\n(PMOS pair)')
box(2.45, 4.55, 1.35, 0.9, 'Mirror 1\nA = 3.0')
box(2.45, 3.05, 1.35, 0.9, 'Mirror 2\nB = 3.06')

box(4.55, 4.85, 1.6, 0.75, 'Branch A\nQ1 (1x)')
box(4.55, 3.85, 1.6, 0.75, 'Branch B\nR1 + Q2 (8x)')
box(4.55, 2.75, 1.6, 0.75, 'Branch C\nR2')
box(4.55, 1.65, 1.6, 0.75, 'Output\nRout')

box(7.0, 4.85, 1.35, 0.75, 'PTAT\nIPT = dVEB/R1', fc='#e9f7ef', ec='#2e8b57')
box(7.0, 3.85, 1.35, 0.75, 'CTAT\nINT = VEB/R2', fc='#fdf0e6', ec='#c1651a')
box(7.0, 2.30, 1.75, 1.20, 'ATC\npiecewise\nlow-T / high-T', fc='#f6ecf8', ec='#8e44ad')
box(7.0, 1.10, 1.75, 0.80, 'Start-up\n(2x VTH sense)', fc='#f2f2f2', ec='#666666')

ax.text(9.3, 2.85, 'VREF', fontsize=10, fontweight='bold', ha='center')

for y in (5.0, 3.5):
    arrow(1.78, 4.55 + (0.45 if y > 4 else -0.45) + 0.0, 2.42, 5.0 if y > 4 else 3.5)
arrow(3.82, 5.0, 4.52, 5.2)
arrow(3.82, 5.0, 4.52, 4.2)
arrow(3.82, 3.5, 4.52, 3.1)
arrow(3.82, 3.5, 4.52, 4.0)
arrow(6.18, 5.22, 6.97, 5.22)
arrow(6.18, 4.22, 6.97, 4.22)
arrow(6.18, 3.12, 6.97, 3.15)
arrow(6.18, 2.02, 6.97, 2.6, ls='--')
arrow(8.75, 4.9, 8.75, 3.55)
arrow(8.75, 3.9, 8.75, 3.55)
arrow(8.9, 2.3, 9.28, 2.75)
arrow(7.8, 1.92, 7.8, 2.28, ls='--')

ax.text(0.3, 5.75, 'Sub-1 V current-mode bandgap with ATC compensation', fontsize=10.5, fontweight='bold')
ax.text(0.3, 0.55, 'All devices real: vertical substrate PNP, high-resistivity poly resistors, 3.3 V MOS',
        fontsize=7.6, style='italic', color='#555555')
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig-01.png'), dpi=200)
plt.close(fig)

# ---------- fig-02: Vref vs temperature ----------
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.plot(T, [v*1e3 for v in V], 'o-', color='#1f77b4', ms=4.5, lw=1.4)
ax.axhline(sum(V)/len(V)*1e3, color='gray', ls=':', lw=0.9)
ax.set_xlabel('Temperature (°C)')
ax.set_ylabel('VREF (mV)')
ax.set_title('VREF vs temperature: 0.324 mV full-range spread, TC = 3.29 ppm/°C', fontsize=9.5)
ax.set_xticks(T)
spread = (max(V)-min(V))*1e3
ax.annotate('spread = %.3f mV' % spread,
            xy=(0.02, 0.93), xycoords='axes fraction', fontsize=8.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig-02.png'), dpi=200)
plt.close(fig)

# ---------- fig-03: IQ vs temperature ----------
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot(T, I, 's-', color='#d62728', ms=4, lw=1.3)
ax.set_xlabel('Temperature (°C)')
ax.set_ylabel('IQ (µA)')
ax.set_title('Quiescent current vs temperature (24.3 µA at 27 °C)', fontsize=9.5)
ax.set_xticks(T)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig-03.png'), dpi=200)
plt.close(fig)

# ---------- fig-04: line regulation ----------
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.plot(LV, [v*1e3 for v in LVo], '-', color='#2ca02c', lw=1.6)
ax.set_xlabel('Supply voltage (V)')
ax.set_ylabel('VREF (mV)')
dv = (LVo[-1]-LVo[0])*1e3
ax.set_title('Line regulation: dVREF = %.3f mV over 1.3–1.8 V' % abs(dv), fontsize=9.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig-04.png'), dpi=200)
plt.close(fig)

print('figures written:', sorted(os.listdir(OUT)))
