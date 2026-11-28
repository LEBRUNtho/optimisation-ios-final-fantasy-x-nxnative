# chrono.py <journal de l'hôte (log.txt)> : chronologie des erreurs de command buffer, en lecture seule.
# Les heures sont déduites des lignes [longframe] et de la première ligne ToCalendarTime, à une seconde près environ.
import re, sys, datetime
path = sys.argv[1]
lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
lf = []   # (frame, s)
anchors = []  # (lineno, frame, s or None)
cal = None
errs = []
for i, l in enumerate(lines, 1):
    m = re.search(r'\[longframe\] frame (\d+) \(([\d.]+) s\)', l)
    if m:
        lf.append((int(m.group(1)), float(m.group(2)))); anchors.append((i, int(m.group(1)), float(m.group(2))))
    m = re.search(r'\[nvn\] timing up to frame (\d+)', l)
    if m: anchors.append((i, int(m.group(1)), None))
    m = re.search(r'ToCalendarTime: first conversion (\d+)', l)
    if m: cal = (i, int(m.group(1)))
    if '[RED] command buffer execution error' in l: errs.append(i)
def f2s(fr):
    # interpolation linéaire frame -> secondes de session entre ancres longframe
    best = None
    for a, b in zip(lf, lf[1:]):
        if a[0] <= fr <= b[0]:
            return a[1] + (fr - a[0]) * (b[1] - a[1]) / max(1, b[0] - a[0])
    if lf and fr > lf[-1][0]:
        return lf[-1][1] + (fr - lf[-1][0]) / 30.0
    return None
t0 = None
if cal:
    prev = [a for a in anchors if a[0] < cal[0] and a[2] is not None]
    nxt = [a for a in anchors if a[0] > cal[0] and a[2] is not None]
    s = nxt[0][2] if nxt else None
    t0 = cal[1] - s if s else None
print(path, 'calendar', cal, 't0', t0 and datetime.datetime.fromtimestamp(t0).strftime('%Y-%m-%d %H:%M:%S'))
for e in errs:
    before = [a for a in anchors if a[0] < e][-1:]
    after = [a for a in anchors if a[0] > e][:1]
    fb = before[0][1] if before else None; fa = after[0][1] if after else None
    sb = before[0][2] if before and before[0][2] is not None else (f2s(fb) if fb else None)
    sa = after[0][2] if after and after[0][2] is not None else (f2s(fa) if fa else None)
    w = ''
    if t0 and sb and sa:
        w = datetime.datetime.fromtimestamp(t0+sb).strftime('%H:%M:%S') + ' à ' + datetime.datetime.fromtimestamp(t0+sa).strftime('%H:%M:%S')
    print(f'  ligne {e}: entre frame {fb} ({sb and round(sb,1)} s) et frame {fa} ({sa and round(sa,1)} s)  {w}')
