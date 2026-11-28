# Profil du jeu 0100B3600AE9A000

Tout le profil utilisé pour ce portage est dans les patchs. Aucun fichier n'est copié ici, pour qu'il n'y ait qu'une seule version de chacun.

| Fichier, dans `dm/games/0100B3600AE9A000/` | Patch |
|---|---|
| `game.tsv`, `README.md`, `shader_map.tsv`, `shader_pairs.tsv`, `smoke.tsv` et les petites tables générées | `patchs/amont/00-profil-cartouche.patch` |
| `patches.py` (saut du lanceur de la collection) | `patchs/02-ffx-seul.patch` |
| `romfs_exclude_ffx.tsv` (fichiers laissés de côté par `--romfs-exclude ffx`) | `patchs/02-ffx-seul.patch` |

Après application des patchs, le profil se trouve directement dans `dm/games/0100B3600AE9A000/` de nxnative : la construction le trouve seule, il n'y a rien à copier à la main.

## À savoir

- `game.tsv` contient `pad_layout touch`. Cette ligne sert à la manette du patch 05. Sans le patch 05, `dm/games/game.py` refuse le profil (« pad_layout touch needs op_mode handheld ») : c'est vérifié.
- Le `README.md` du profil est celui du profil eShop `0100BC300CB48000` de nxnative, recopié tel quel. Son titre et son contenu parlent de la version eShop.
- `patches.py` s'applique à toute construction de ce jeu. Pour reconstruire la collection complète, le retirer (voir le README du dépôt).
- Le profil proposé séparément à nxnative ne contient pas `patches.py` ni `romfs_exclude_ffx.tsv`.
