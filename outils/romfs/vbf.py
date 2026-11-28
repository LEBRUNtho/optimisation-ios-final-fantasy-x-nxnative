# vbf.py <image RomFS de nxnative> <liste.tsv de liste.py> <sortie vbf.tsv>
# Liste le contenu des archives VBF (SRYK) de l'image DMROMFS1, par lecture positionnée.
# Sortie TSV : vbf, nom interne, taille décompressée, offset dans le vbf, octets occupés dans le vbf (jusqu'au fichier suivant), offset absolu dans l'image
import struct, sys, csv
img, lst, out = sys.argv[1:4]
files = {r[0]: (int(r[1]), int(r[2])) for r in (l.rstrip('\n').split('\t') for l in open(lst)) if r[0].endswith('.vbf')}
f = open(img, 'rb'); o = open(out, 'w')
o.write('vbf\tname\tsize\tvbf_off\tstored\timg_off\n')
for v, (vsz, voff) in sorted(files.items()):
    f.seek(voff); magic, hl, n = struct.unpack('<4sIQ', f.read(16)); assert magic == b'SRYK'
    f.seek(voff); h = f.read(hl)
    e0 = 16 + 32 * n
    ents = [struct.unpack_from('<IIQQQ', h, e0 + 32 * k) for k in range(n)]
    nt = e0 + 32 * n; ntsz = struct.unpack_from('<I', h, nt)[0]; names = h[nt + 4: nt + 4 + ntsz]
    rows = []
    for blk, unk, size, off, no in ents:
        name = names[no: names.index(b'\0', no)].decode('utf-8', 'replace')
        rows.append([name, size, off])
    real = sorted((r for r in rows if r[2] < vsz), key=lambda r: r[2])   # offset 0xffff... = entrée sans données dans l'archive
    for r in rows:
        if r[2] >= vsz: r.append(0); r[2] = -1
    for i, r in enumerate(real):
        nxt = real[i + 1][2] if i + 1 < len(real) else vsz
        r.append(nxt - r[2])
    for name, size, off, st in sorted(rows):
        o.write(f'{v}\t{name}\t{size}\t{off}\t{st}\t{voff+off if off >= 0 else -1}\n')
    print(v, n, 'header', hl, 'stored sum', sum(r[3] for r in rows), 'vbf size', vsz, 'first off', real[0][2], 'sans donnees', len(rows)-len(real))
