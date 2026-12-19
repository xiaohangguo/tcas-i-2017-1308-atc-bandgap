"""Minimal Nutmeg ASCII waveform parser for Spectre simulation outputs."""
import re
import numpy as np


def _num(t):
    try:
        return float(t)
    except ValueError:
        return float("nan")


def load_plots(path):
    lines = open(path, "r", errors="replace").read().splitlines()
    plots = []
    i, n = 0, len(lines)
    while i < n:
        if lines[i].startswith("Title:"):
            j = i
            while j < n and not lines[j].startswith("Values:"):
                j += 1
            hdr = lines[i:j]
            nvars = None
            for h in hdr:
                m = re.search(r"No\. Variables:\s+(\d+)", h)
                if m:
                    nvars = int(m.group(1))
            names = []
            vi = next((k for k, h in enumerate(hdr) if h.startswith("Variables:")), None)
            for h in hdr[vi:]:
                h2 = h.replace("Variables:", " ", 1)
                m = re.match(r"^\s*(\d+)\s+(\S+)", h2)
                if m and int(m.group(1)) == len(names):
                    names.append(m.group(2))
            k = j + 1
            cols = [[] for _ in range(nvars)]
            cur = []
            while k < n and not lines[k].startswith("Title:"):
                t = lines[k].split()
                if not t:
                    k += 1
                    continue
                if not cur and re.match(r"^\d+$", t[0]):
                    t = t[1:]
                cur.extend(t)
                while len(cur) >= nvars:
                    for c in range(nvars):
                        cols[c].append(_num(cur[c]))
                    cur = cur[nvars:]
                k += 1
            plots.append({names[c]: np.array(cols[c], dtype=float) for c in range(nvars)})
            i = k
        else:
            i += 1
    return plots
