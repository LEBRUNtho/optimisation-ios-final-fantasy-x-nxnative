# Optimisation iOS de Final Fantasy X (nxnative)

Ce dépôt rassemble des modifications faites pour jouer à *FINAL FANTASY X* sur iPhone, iPhone Duo (pliant) et iPad, à partir de la cartouche Switch *FINAL FANTASY X/X-2 HD Remaster* (ID `0100B3600AE9A000`, version 1.0.0) et de l'outil libre [nxnative](https://github.com/seedds/nxnative) (licence MIT). NX2Apple est une interface graphique de cet outil.

> **À savoir.** Ce dépôt est un travail personnel. Il a été écrit pour une version précise du jeu et pour un commit figé de nxnative, et il est partagé tel quel, sans suivi ni garantie. Les questions sur nxnative lui-même sont à poser au projet nxnative.

nxnative transforme un jeu Switch dont on possède une copie en application iOS native. Le support standard de cette cartouche (profil du jeu) est proposé séparément à nxnative. Ce dépôt contient seulement ce qui sort de l'interface prévue par l'outil, sous forme de patchs à appliquer sur un commit précis de nxnative. Ce n'est pas une copie complète de l'outil.

## Contenu

- FINAL FANTASY X seul : le jeu démarre sans le lanceur de la collection, et l'image des données du jeu passe de 28,9 Go à 11,65 Go. X-2, Last Mission et le bonus « Will » ne sont pas proposés dans cette variante.
- Une option générale `--romfs-exclude` pour construire un seul jeu d'une collection, avec une table des modules NRO réduite à ce qui reste dans l'image.
- Une variable `DM_NRO_PATCHES` pour appliquer des patchs IPS aux modules NRO pendant la construction (aucun patch n'est fourni).
- Une manette tactile propre au jeu, en français, dont les touches suivent ce que montre le jeu (terrain, menu, combat) : stick ou croix, « Action » ou « Valider », Pause, Retour, Menu, Relève, Défense, un tiroir « ••• » pour les touches rares, et des commandes pour les Overdrive d'Auron, Lulu, Tidus et Wakka. Dispositions pour iPhone, iPhone Duo plié et déplié, et iPad.
- Au lancement, les cinq touches principales du jeu sont remises à leur affectation d'origine si elles ont été changées.
- L'app en français (écran de démarrage, menu de la roue crantée, dialogues des sauvegardes iCloud), quand le jeu est construit en français.
- Dans le menu de la roue crantée, deux sections propres au jeu : « Manette tactile » (taille et opacité des touches, manette affichée ou masquée) et « Boosters » (interrupteur des combats aléatoires).
- Le jeu se met en pause tant que le menu de la roue crantée est ouvert.
- Une parade aux redémarrages du GPU par iOS, qui causaient de brefs clignotements.
- Une option générale `--app-title` pour un nom complet différent du nom court de l'écran d'accueil.
- Un banc d'essai de la manette au simulateur iOS.

Pas de captures : les seules images disponibles de la manette la montrent sur une image du jeu.

## Appareils et état des essais

| Appareil | Ce qui a été essayé |
|---|---|
| iPhone 17 Pro Max | version décrite ici validée sur un appareil réel, avec de vrais touchers : démarrage, écran titre, chargement d'une partie, terrain, dialogues à choix, menus, combat gagné, Overdrive de Wakka (l'appui sur sa touche jaune a été vérifié avec la version d'avant), pause sous le menu de la roue (image figée, son non écouté), réglages de la manette |
| iPhone Duo (plié et déplié) | les versions précédentes (profil du jeu, puis FINAL FANTASY X seul) ont été jouées sur un appareil réel par le joueur ; la manette y a ensuite été jouée par le joueur dans une version précédant le patch 11 ; le Booster « Overdrive auto » n'y a pas encore été essayé |
| iPad | disposition de la manette vue au simulateur seulement ; le jeu n'a jamais tourné sur un iPad |

Le profil du jeu signale qu'un iPhone 15 (puce A16) s'arrête à la première texture BC3 du jeu ([issue #704](https://github.com/seedds/nxnative/issues/704) de nxnative) : cet appareil n'est pas pris en charge.

## Les patchs

Tous s'appliquent sur nxnative au commit `c56ec4d7e411662949a199e87d41aef6d7b64e2c`, dans l'ordre du tableau.

| Patch | Sujet | Dépend de |
|---|---|---|
| `patchs/amont/00-profil-cartouche.patch` | profil de la cartouche `dm/games/0100B3600AE9A000/`, sans `patches.py` ni `romfs_exclude_ffx.tsv` ; fait partie du support standard proposé à nxnative, fourni ici pour pouvoir construire en attendant | aucun pour s'appliquer ; 05 pour que `game.py` l'accepte |
| `patchs/01-romfs-exclude.patch` | option `--romfs-exclude`, `subset()` de `romfs_image.py`, table des NRO réduite | aucun |
| `patchs/02-ffx-seul.patch` | `patches.py` (saut du lanceur) et `romfs_exclude_ffx.tsv` | 00 et 01 pour servir |
| `patchs/03-nro-patches-ips.patch` | variable `DM_NRO_PATCHES` | aucun |
| `patchs/04-parade-redemarrages-gpu.patch` | parade aux redémarrages du GPU | aucun |
| `patchs/05-manette-ffx.patch` | manette du jeu, interface avec l'hôte (`hle_ffx_touch.c`), Overdrive, remise des touches par défaut | aucun |
| `patchs/06-francais-menu-pause.patch` | français de l'app, sections du jeu dans le menu de la roue, pause sous le menu | 05 |
| `patchs/07-app-title.patch` | option `--app-title` | 06 (lignes voisines) |
| `patchs/08-banc-simulateur.patch` | banc d'essai `dm/ios/tests/duo-ffx` | 05 et 06 |
| `patchs/09-correctifs-hote.patch` | date de sauvegarde hors calendrier, noms des entrées d'image dans `DM_FSLOG` | aucun |
| `patchs/10-pause-seulement-plus.patch` | sur l'écran Pause du jeu, la manette à l'écran ne transmet que la touche + | 05 |
| `patchs/11-overdrive-auto-et-libelles.patch` | libellés « Passer » et « Sauter », Booster « Overdrive auto » (un interrupteur par personnage ; jamais vérifié pour Lulu) | 05, 06 et 10 |
| `patchs/12-stick-de-lulu.patch` | Overdrive de Lulu : l'hôte suit la rotation du doigt et fait tourner le stick du jeu par quarts de tour ; vérifié par simulation hors jeu, pas encore dans le jeu | 05 et 11 |

Chaque patch commence par quelques lignes de description. Appliquée dans cet ordre sur le commit de base, la série redonne exactement l'arbre qui a servi à construire la version essayée.

Deux points à connaître avant d'appliquer :

- **Le patch 02 empêche de reconstruire la collection complète.** `patch_nso.py` applique le `patches.py` du profil à toute construction de ce jeu, avec ou sans `--romfs-exclude`. Tant que ce fichier est là, une construction de la collection démarre elle aussi sur FINAL FANTASY X, sans lanceur. Pour revenir à la collection : retirer `dm/games/0100B3600AE9A000/patches.py` et reconstruire (sans `--romfs-exclude`).
- **`hle_ffx_touch.c` (patch 05) contient encore une ancienne couche « toucher les lignes des menus et les cibles », ABANDONNÉE.** Ce n'est pas une fonction proposée. Elle a été remplacée par la manette complète, qui coupe cette couche tant qu'elle est affichée. Elle est restée dans le fichier pour que l'arbre corresponde à la version essayée. D'après le code (pas essayé), l'hôte y retombe quand la manette complète n'est pas affichée : disposition 2D ou 3D choisie dans le menu, ou manette physique branchée. Un toucher sur l'image devient alors une commande du jeu. Voir `NOTES.md`, section 4.8.

Le dossier `profil/` explique où se trouvent les fichiers du profil (tous sont dans les patchs).

## Appliquer et construire

Prérequis : un Mac avec Xcode et ce qu'il faut pour nxnative (voir sa documentation), et sa propre copie légale de la cartouche avec ses clés.

```sh
git clone https://github.com/seedds/nxnative
cd nxnative
git checkout c56ec4d7e411662949a199e87d41aef6d7b64e2c
for p in <ce dépôt>/patchs/amont/00-profil-cartouche.patch <ce dépôt>/patchs/0[1-9]-*.patch <ce dépôt>/patchs/1[0-9]-*.patch; do
  git apply --check "$p" && git apply "$p" || break
done
```

Puis construire l'application :

```sh
python3 scripts/build_ipa_from_nsp.py <dossier contenant le jeu> -k <prod.keys> \
  --romfs separate --romfs-exclude ffx -l fr --no-show-fps \
  --bundle-id com.example.ffx --app-name FFX --app-title "FINAL FANTASY X" \
  -o <sortie.ipa> --progress lines
```

- `--romfs separate` : les données du jeu restent hors de l'IPA ; l'image réduite (`RomFS.ffx.img`, 11,65 Go) se copie une fois dans l'application, par câble, avec la commande `scripts/push_romfs.sh` affichée à la fin de la construction.
- `--romfs-exclude ffx` : FINAL FANTASY X seul (patchs 01 et 02). Sans cette option et sans `patches.py`, on obtient la collection complète (28,9 Go).
- `-l fr` : jeu et app en français, langue des libellés de la manette.
- `--bundle-id` : à remplacer par son propre identifiant. La signature de l'IPA se fait avec ses propres moyens. La version essayée était signée avec un profil qui a la capacité « Extended Virtual Addressing » : sans elle, la collection complète s'arrêtait dès le démarrage, faute d'espace d'adressage pour ses 1 432 modules NRO. Pour FINAL FANTASY X seul (584 modules), l'essai sans cette capacité n'a pas été fait.
- `--app-name FFX --app-title "FINAL FANTASY X"` : « FINAL FANTASY X » serait coupé sous l'icône. Sans `--icon`, l'icône est celle de la collection, lue dans la copie du jeu.
- La version essayée a été construite avec `DM_NRO_PATCHES` pointant vers des patchs IPS tiers (voix japonaises), non fournis ici. Le fichier `romfs_exclude_ffx.tsv` en tient compte pour un fichier : voir `NOTES.md`, section 3.3.

### Voix japonaises (facultatif)

Pour jouer avec les textes dans sa langue et les voix japonaises, la version essayée utilise l'undub de masagrator : [Final Fantasy X/X-2 Undub](https://gamebrew.org/wiki/Final_Fantasy_X_X-2_Undub_Switch) (version du 28/04/2019). Tout le mérite de ce patch revient à son auteur. Il n'est pas redistribué ici : il se télécharge depuis sa page.

Une fois l'archive décompressée, seuls les trois fichiers `.ips` du dossier `Atmosphere/nro_patches/FFX_undub/` servent. Les indiquer à la construction :

```sh
DM_NRO_PATCHES=<dossier décompressé>/Atmosphere/nro_patches \
  python3 scripts/build_ipa_from_nsp.py ...
```

Sans cette variable, le jeu garde les voix de sa version d'origine.

## Défauts connus, non corrigés

- Aucune vidéo du jeu n'a été jouée avec l'image réduite.
- L'Overdrive de Lulu n'a jamais été atteint dans un vrai combat.
- Les boutiques, le blitzball et la fin du jeu n'ont pas été essayés.
- La page « Config. de la manette » du jeu réaffecte un bouton dès qu'on appuie sur une touche, et ce réglage reste enregistré dans la sauvegarde des options. Depuis le patch 10, la manette à l'écran ne peut plus y mener (seule la touche + passe pendant la pause). Une manette physique n'est pas filtrée. L'app remet l'affectation d'origine au lancement suivant.
- Sur iPhone, la croix déborde un peu sur l'image.
- Le journal montre une erreur « no render target could get an MTLTexture » à chaque ouverture du sphérier, sans effet visible.
- X-2 n'est pas proposé dans cette variante.
- La parade aux redémarrages du GPU n'a jamais été vue à l'œuvre (voir `NOTES.md`, section 6).

Le détail et les pistes sont dans `NOTES.md`.

## Ce que ce dépôt ne contient pas

Aucun fichier du jeu (ni ROM, ni RomFS, ni module NRO, ni shader extrait), aucune clé, aucune IPA, aucune sauvegarde, aucun patch IPS, aucune capture du jeu et aucune icône tirée du jeu. Il faut sa propre copie légale de la cartouche.

Le profil du patch 00 contient des tables d'empreintes de shaders et des chemins de fichiers internes du jeu, comme les autres profils de nxnative.

## Outils

- `outils/romfs/` : lister les fichiers d'une image RomFS de nxnative (`liste.py`, `index.py`), le contenu des archives VBF du jeu (`vbf.py`), et les fichiers réellement lus d'après un journal `DM_FSLOG` (`lus.py`, avec le patch 09). C'est ainsi qu'a été dressée la liste de `romfs_exclude_ffx.tsv`.
- `outils/journal/chrono.py` : date chaque erreur de command buffer d'un journal de l'hôte, pour la rapprocher des rapports `gpuEvent` d'iOS.

## Licence

MIT, comme nxnative, dont ces patchs modifient le code. Voir `LICENSE`.

*FINAL FANTASY* est une marque de Square Enix. Ce dépôt n'a aucun lien avec Square Enix, Nintendo ni les auteurs de nxnative.
