# index.py <image RomFS de nxnative> <sortie index.tsv> : numéro d'entrée de l'image (img:<n> du journal DM_FSLOG) -> chemin, taille
import struct, sys
f = open(sys.argv[1], 'rb'); magic, ioff, isz, n = struct.unpack('<8sQQQ', f.read(32)); f.seek(ioff); raw = f.read(isz)
E = struct.Struct('<QQIHBB'); e = [E.unpack_from(raw, k * 24) for k in range(n)]; pool = raw[n * 24:]
path = {0: ''}
for k in range(n):
    a, b, no, nl, t, _ = e[k]
    if t == 0:
        for c in range(a, a + b): path[c] = (path[k] + '/' if path[k] else '') + pool[e[c][2]:e[c][2] + e[c][3]].decode()
with open(sys.argv[2], 'w') as o:
    for k in range(n):
        if e[k][4] == 1: o.write(f'{k}\t{path[k]}\t{e[k][1]}\n')
