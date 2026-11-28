# liste.py <image RomFS de nxnative> <sortie liste.tsv> : chemin, taille et position de chaque fichier de l'image.
# Variable NXNATIVE : dossier de nxnative (par défaut, le dossier courant), pour importer dm/tools/romfs_image.py.
import os, sys
sys.path.insert(0, os.path.join(os.environ.get('NXNATIVE', '.'), 'dm/tools'))
import romfs_image
idx = romfs_image.read_index(sys.argv[1])
with open(sys.argv[2], 'w') as o:
    o.write('path\tsize\toffset\n')
    for p in sorted(idx):
        d, off, sz = idx[p]
        if not d: o.write(f'{p}\t{sz}\t{off}\n')
print(len(idx))
