# lus.py <sortie.tsv> <journal.fs>... : fichiers de l'image (et fichiers internes des VBF) effectivement lus, d'après DM_FSLOG
# Lit index.tsv (index.py) et vbf.tsv (vbf.py) dans le dossier courant. Les noms img:<n> du journal demandent le patch 09.
import sys, bisect, collections
idx = {}
for l in open('index.tsv'):
    k, p, s = l.rstrip('\n').split('\t'); idx['img:' + k] = (p, int(s))
vbf = collections.defaultdict(list)
for l in open('vbf.tsv'):
    r = l.rstrip('\n').split('\t')
    if r[0] == 'vbf' or int(r[3]) < 0: continue
    vbf[r[0]].append((int(r[3]), int(r[4]), r[1], int(r[2])))
for v in vbf.values(): v.sort()
starts = {v: [e[0] for e in l] for v, l in vbf.items()}
seen = {}   # clé -> [taille stockée, taille, premier temps, octets lus, nb lectures, journal]
for fn in sys.argv[2:]:
    tag = fn.split('/')[-1].rsplit('.', 1)[0]
    for l in open(fn, errors='replace'):
        r = l.rstrip('\n').split('\t')
        if len(r) < 4: continue
        t, name, off, n = float(r[0]), r[1], int(r[2]), int(r[3])
        if name in idx:
            p, sz = idx[name]
            if p in vbf:
                L = vbf[p]; S = starts[p]
                i = bisect.bisect_right(S, off) - 1
                if i < 0: keys = [(p + ' :: (en-tête VBF)', 0, 0)]
                else:
                    keys = []
                    end = off + 1 if n == 1024 else off + max(n, 1)   # lecture anticipée de 1024 octets en fin de bloc : n'attribuer qu'au fichier où elle commence
                    while i < len(L) and L[i][0] < end:
                        keys.append((p + ' :: ' + L[i][2], L[i][1], L[i][3])); i += 1
                for k, st, us in keys:
                    e = seen.setdefault(k, [st, us, t, 0, 0, tag]); e[3] += n; e[4] += 1
                continue
            k, st, us = p, sz, sz
        else: k, st, us = name, 0, 0
        e = seen.setdefault(k, [st, us, t, 0, 0, tag]); e[3] += n; e[4] += 1
with open(sys.argv[1], 'w') as o:
    o.write('fichier\toctets_image\ttaille\tpremier_t\toctets_lus\tlectures\tjournal\n')
    for k in sorted(seen): o.write(k + '\t' + '\t'.join(str(x) for x in seen[k]) + '\n')
print(len(seen), 'fichiers', sum(v[0] for v in seen.values()) / 1e6, 'Mo stockés')
