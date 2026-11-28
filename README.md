# iOS optimisation of Final Fantasy X (nxnative)

[English](#english) | [Français](#français)

## English

This repository gathers changes made to play *FINAL FANTASY X* on iPhone, iPhone Duo (foldable) and iPad, from the Switch cartridge *FINAL FANTASY X/X-2 HD Remaster* (ID `0100B3600AE9A000`, version 1.0.0) and the free tool [nxnative](https://github.com/seedds/nxnative) (MIT licence). NX2Apple is a graphical interface for this tool.

> **Good to know.** This repository is personal work. It was written for one specific version of the game and for a fixed commit of nxnative, and it is shared as is, with no follow-up and no warranty. Questions about nxnative itself should go to the nxnative project.

nxnative turns a Switch game you own a copy of into a native iOS app. Standard support for this cartridge (the game profile) is offered separately to nxnative. This repository only contains what goes beyond the interface provided by the tool, as patches to apply on a specific nxnative commit. It is not a full copy of the tool.

### Contents

- FINAL FANTASY X alone: the game starts without the collection launcher, and the game data image goes from 28.9 GB to 11.65 GB. X-2, Last Mission and the « Will » bonus are not offered in this variant.
- A general option `--romfs-exclude` to build a single game from a collection, with a table of NRO modules reduced to what remains in the image.
- A variable `DM_NRO_PATCHES` to apply IPS patches to the NRO modules during the build (no patch is provided; for Japanese voices, the undub by masagrator can be downloaded from [its GameBrew page](https://gamebrew.org/wiki/Final_Fantasy_X_X-2_Undub_Switch), see the section [Japanese voices](#japanese-voices-optional)).
- A touch controller specific to the game, in French when the game is built in French and in English otherwise, whose buttons follow what the game shows (field, menu, combat): stick or D-pad, « Action » (Action) or « Valider » (Confirm), Pause, Retour (Back), Menu, Relève (Swap), Défense (Defend), a « ••• » drawer for rare buttons, and controls for the Overdrives of Auron, Lulu, Tidus and Wakka. Layouts for iPhone, iPhone Duo folded and unfolded, and iPad.
- At launch, the game's five main buttons are reset to their original mapping if they were changed.
- The app in French (startup screen, gear menu, iCloud save dialogs), when the game is built in French. In any other language, the app keeps the English texts of nxnative.
- In the gear menu, two sections specific to the game: « Manette tactile » (Touch controller: size and opacity of the buttons, controller shown or hidden) and « Boosters » (Boosters: random encounters switch).
- The game pauses while the gear menu is open.
- A workaround for GPU restarts by iOS, which caused brief flickers.
- A general option `--app-title` for a full name different from the short name on the home screen.
- A test bench for the controller in the iOS simulator.

No screenshots: the only available images of the controller show it over a picture of the game.

### Devices and test status

| Device | What was tried |
|---|---|
| iPhone 17 Pro Max | version described here validated on a real device, with real touches: startup, title screen, loading a game, field, dialogue choices, menus, won battle, Wakka's Overdrive (the press on its yellow button was checked with the previous version), pause under the gear menu (picture frozen, sound not listened to), controller settings |
| iPhone Duo (folded and unfolded) | the previous versions (game profile, then FINAL FANTASY X alone) were played on a real device; the controller was then played there in a version before patch 11; the « Overdrive auto » Booster has not been tried there yet |
| iPad | controller layout seen in the simulator only; the game has never run on an iPad |

Also verified on a real device: the game videos with the reduced image, and Lulu's Overdrive in a real battle.

The game profile notes that an iPhone 15 (A16 chip) stops at the game's first BC3 texture ([issue #704](https://github.com/seedds/nxnative/issues/704) of nxnative): this device is not supported.

### The patches

They all apply on nxnative at commit `c56ec4d7e411662949a199e87d41aef6d7b64e2c`, in the order of the table.

| Patch | Subject | Depends on |
|---|---|---|
| `patchs/amont/00-profil-cartouche.patch` | cartridge profile `dm/games/0100B3600AE9A000/`, without `patches.py` or `romfs_exclude_ffx.tsv`; part of the standard support offered to nxnative, provided here so it can be built in the meantime | none to apply; 05 for `game.py` to accept it |
| `patchs/01-romfs-exclude.patch` | option `--romfs-exclude`, `subset()` in `romfs_image.py`, reduced NRO table | none |
| `patchs/02-ffx-seul.patch` | `patches.py` (launcher skip) and `romfs_exclude_ffx.tsv` | 00 and 01 to be useful |
| `patchs/03-nro-patches-ips.patch` | variable `DM_NRO_PATCHES` | none |
| `patchs/04-parade-redemarrages-gpu.patch` | workaround for GPU restarts | none |
| `patchs/05-manette-ffx.patch` | game controller, interface with the host (`hle_ffx_touch.c`), Overdrives, reset of the default buttons | none |
| `patchs/06-francais-menu-pause.patch` | French for the app, language of the controller labels, game sections in the gear menu, pause under the menu | 05 |
| `patchs/07-app-title.patch` | option `--app-title` | 06 (neighbouring lines) |
| `patchs/08-banc-simulateur.patch` | test bench `dm/ios/tests/duo-ffx` | 05 and 06 |
| `patchs/09-correctifs-hote.patch` | save date outside the calendar, names of the image entries in `DM_FSLOG` | none |
| `patchs/10-pause-seulement-plus.patch` | on the game's Pause screen, the on-screen controller only passes the + button | 05 |
| `patchs/11-overdrive-auto-et-libelles.patch` | labels « Passer » (Pass) and « Sauter » (Skip), « Overdrive auto » Booster (one switch per character; Lulu's switch was never checked) | 05, 06 and 10 |
| `patchs/12-stick-de-lulu.patch` | Lulu's Overdrive: the host follows the rotation of the finger and turns the game's stick by quarter turns; checked by simulation outside the game, then in a real battle on a real device | 05 and 11 |

Each patch starts with a few lines of description. Applied in this order on the base commit, the series gives back exactly the tree that was used to build the tested version.

Two points to know before applying:

- **Patch 02 prevents rebuilding the full collection.** `patch_nso.py` applies the profile's `patches.py` to every build of this game, with or without `--romfs-exclude`. As long as this file is there, a build of the collection also starts on FINAL FANTASY X, without launcher. To go back to the collection: remove `dm/games/0100B3600AE9A000/patches.py` and rebuild (without `--romfs-exclude`).
- **`hle_ffx_touch.c` (patch 05) still contains an old layer « touch the menu lines and the targets », ABANDONED.** It is not an offered feature. It was replaced by the full controller, which disables this layer while it is shown. It stayed in the file so that the tree matches the tested version. According to the code (not tried), the host falls back to it when the full controller is not shown: 2D or 3D layout chosen in the menu, or physical controller connected. A touch on the picture then becomes a game command. See `NOTES.md`, section 4.8.

The `profil/` folder explains where the profile files are (all of them are in the patches).

### Applying and building

Requirements: a Mac with Xcode and what nxnative needs (see its documentation), and your own legal copy of the cartridge with its keys.

```sh
git clone https://github.com/seedds/nxnative
cd nxnative
git checkout c56ec4d7e411662949a199e87d41aef6d7b64e2c
for p in <ce dépôt>/patchs/amont/00-profil-cartouche.patch <ce dépôt>/patchs/0[1-9]-*.patch <ce dépôt>/patchs/1[0-9]-*.patch; do
  git apply --check "$p" && git apply "$p" || break
done
```

(`<ce dépôt>` is the path to this repository.)

Then build the app:

```sh
python3 scripts/build_ipa_from_nsp.py <dossier contenant le jeu> -k <prod.keys> \
  --romfs separate --romfs-exclude ffx -l fr --no-show-fps \
  --bundle-id com.example.ffx --app-name FFX --app-title "FINAL FANTASY X" \
  -o <sortie.ipa> --progress lines
```

- `--romfs separate`: the game data stay outside the IPA; the reduced image (`RomFS.ffx.img`, 11.65 GB) is copied once into the app, by cable, with the `scripts/push_romfs.sh` command shown at the end of the build.
- `--romfs-exclude ffx`: FINAL FANTASY X alone (patches 01 and 02). Without this option and without `patches.py`, you get the full collection (28.9 GB).
- `-l fr`: game, app and controller labels in French. With any other language (`-l en-US` for example, or no `-l`), the controller labels and the game sections of the gear menu are in English, and the app keeps the English texts of nxnative. The controller follows the game language the app starts with: the one given to `-l`, or the one picked later in the app's settings.
- `--bundle-id`: replace with your own identifier. Signing the IPA is done with your own means. The tested version was signed with a profile that has the « Extended Virtual Addressing » capability: without it, the full collection stopped right at startup, for lack of address space for its 1,432 NRO modules. For FINAL FANTASY X alone (584 modules), the test without this capability was not done.
- `--app-name FFX --app-title "FINAL FANTASY X"`: « FINAL FANTASY X » would be cut off under the icon. Without `--icon`, the icon is the collection's, read from the copy of the game.
- The tested version was built with `DM_NRO_PATCHES` pointing to third party IPS patches (Japanese voices), not provided here. The file `romfs_exclude_ffx.tsv` takes this into account for one file: see `NOTES.md`, section 3.3.

#### Japanese voices (optional)

To play with the texts in your language and the Japanese voices, the tested version uses the undub by masagrator: [Final Fantasy X/X-2 Undub](https://gamebrew.org/wiki/Final_Fantasy_X_X-2_Undub_Switch) (version of 28/04/2019). All credit for this patch goes to its author. It is not redistributed here: it can be downloaded from its page.

Once the archive is extracted, only the three `.ips` files in the folder `Atmosphere/nro_patches/FFX_undub/` are used. Point the build to them:

```sh
DM_NRO_PATCHES=<dossier décompressé>/Atmosphere/nro_patches \
  python3 scripts/build_ipa_from_nsp.py ...
```

Without this variable, the game keeps the voices of its original version.

### Known issues, not fixed

- Shops, blitzball and the end of the game have not been tried.
- The game's « Config. de la manette » (Controller settings) page remaps a button as soon as a button is pressed, and this setting stays recorded in the options save. Since patch 10, the on-screen controller can no longer lead there (only the + button passes during the pause). A physical controller is not filtered. The app restores the original mapping at the next launch.
- On iPhone, the D-pad slightly overlaps the picture.
- The log shows an error « no render target could get an MTLTexture » each time the sphere grid is opened, with no visible effect.
- X-2 is not offered in this variant.
- The workaround for GPU restarts has never been seen at work (see `NOTES.md`, section 6).

Details and leads are in `NOTES.md`.

### What this repository does not contain

No game file (no ROM, no RomFS, no NRO module, no extracted shader), no key, no IPA, no save, no IPS patch, no screenshot of the game and no icon taken from the game. You need your own legal copy of the cartridge.

The profile in patch 00 contains shader hash tables and internal file paths of the game, like the other nxnative profiles.

### Tools

- `outils/romfs/`: list the files of an nxnative RomFS image (`liste.py`, `index.py`), the content of the game's VBF archives (`vbf.py`), and the files actually read according to a `DM_FSLOG` log (`lus.py`, with patch 09). This is how the list in `romfs_exclude_ffx.tsv` was drawn up.
- `outils/journal/chrono.py`: dates each command buffer error in a host log, to match it with the iOS `gpuEvent` reports.

### Licence

MIT, like nxnative, whose code these patches modify. See `LICENSE`.

*FINAL FANTASY* is a trademark of Square Enix. This repository has no link with Square Enix, Nintendo or the authors of nxnative.

## Français

**Optimisation iOS de Final Fantasy X (nxnative)**

Ce dépôt rassemble des modifications faites pour jouer à *FINAL FANTASY X* sur iPhone, iPhone Duo (pliant) et iPad, à partir de la cartouche Switch *FINAL FANTASY X/X-2 HD Remaster* (ID `0100B3600AE9A000`, version 1.0.0) et de l'outil libre [nxnative](https://github.com/seedds/nxnative) (licence MIT). NX2Apple est une interface graphique de cet outil.

> **À savoir.** Ce dépôt est un travail personnel. Il a été écrit pour une version précise du jeu et pour un commit figé de nxnative, et il est partagé tel quel, sans suivi ni garantie. Les questions sur nxnative lui-même sont à poser au projet nxnative.

nxnative transforme un jeu Switch dont on possède une copie en application iOS native. Le support standard de cette cartouche (profil du jeu) est proposé séparément à nxnative. Ce dépôt contient seulement ce qui sort de l'interface prévue par l'outil, sous forme de patchs à appliquer sur un commit précis de nxnative. Ce n'est pas une copie complète de l'outil.

### Contenu

- FINAL FANTASY X seul : le jeu démarre sans le lanceur de la collection, et l'image des données du jeu passe de 28,9 Go à 11,65 Go. X-2, Last Mission et le bonus « Will » ne sont pas proposés dans cette variante.
- Une option générale `--romfs-exclude` pour construire un seul jeu d'une collection, avec une table des modules NRO réduite à ce qui reste dans l'image.
- Une variable `DM_NRO_PATCHES` pour appliquer des patchs IPS aux modules NRO pendant la construction (aucun patch n'est fourni ; pour les voix japonaises, l'undub de masagrator se télécharge depuis [sa page GameBrew](https://gamebrew.org/wiki/Final_Fantasy_X_X-2_Undub_Switch), voir la section [« Voix japonaises »](#voix-japonaises-facultatif)).
- Une manette tactile propre au jeu, en français quand le jeu est construit en français et en anglais sinon, dont les touches suivent ce que montre le jeu (terrain, menu, combat) : stick ou croix, « Action » ou « Valider », Pause, Retour, Menu, Relève, Défense, un tiroir « ••• » pour les touches rares, et des commandes pour les Overdrive d'Auron, Lulu, Tidus et Wakka. Dispositions pour iPhone, iPhone Duo plié et déplié, et iPad.
- Au lancement, les cinq touches principales du jeu sont remises à leur affectation d'origine si elles ont été changées.
- L'app en français (écran de démarrage, menu de la roue crantée, dialogues des sauvegardes iCloud), quand le jeu est construit en français. Dans toute autre langue, l'app garde les textes anglais de nxnative.
- Dans le menu de la roue crantée, deux sections propres au jeu : « Manette tactile » (taille et opacité des touches, manette affichée ou masquée) et « Boosters » (interrupteur des combats aléatoires).
- Le jeu se met en pause tant que le menu de la roue crantée est ouvert.
- Une parade aux redémarrages du GPU par iOS, qui causaient de brefs clignotements.
- Une option générale `--app-title` pour un nom complet différent du nom court de l'écran d'accueil.
- Un banc d'essai de la manette au simulateur iOS.

Pas de captures : les seules images disponibles de la manette la montrent sur une image du jeu.

### Appareils et état des essais

| Appareil | Ce qui a été essayé |
|---|---|
| iPhone 17 Pro Max | version décrite ici validée sur un appareil réel, avec de vrais touchers : démarrage, écran titre, chargement d'une partie, terrain, dialogues à choix, menus, combat gagné, Overdrive de Wakka (l'appui sur sa touche jaune a été vérifié avec la version d'avant), pause sous le menu de la roue (image figée, son non écouté), réglages de la manette |
| iPhone Duo (plié et déplié) | les versions précédentes (profil du jeu, puis FINAL FANTASY X seul) ont été jouées sur un appareil réel ; la manette y a ensuite été jouée dans une version antérieure au patch 11 ; le Booster « Overdrive auto » n'y a pas encore été essayé |
| iPad | disposition de la manette vue au simulateur seulement ; le jeu n'a jamais tourné sur un iPad |

Vérifiés aussi sur un appareil réel : les vidéos du jeu avec l'image réduite, et l'Overdrive de Lulu dans un vrai combat.

Le profil du jeu signale qu'un iPhone 15 (puce A16) s'arrête à la première texture BC3 du jeu ([issue #704](https://github.com/seedds/nxnative/issues/704) de nxnative) : cet appareil n'est pas pris en charge.

### Les patchs

Tous s'appliquent sur nxnative au commit `c56ec4d7e411662949a199e87d41aef6d7b64e2c`, dans l'ordre du tableau.

| Patch | Sujet | Dépend de |
|---|---|---|
| `patchs/amont/00-profil-cartouche.patch` | profil de la cartouche `dm/games/0100B3600AE9A000/`, sans `patches.py` ni `romfs_exclude_ffx.tsv` ; fait partie du support standard proposé à nxnative, fourni ici pour pouvoir construire en attendant | aucun pour s'appliquer ; 05 pour que `game.py` l'accepte |
| `patchs/01-romfs-exclude.patch` | option `--romfs-exclude`, `subset()` de `romfs_image.py`, table des NRO réduite | aucun |
| `patchs/02-ffx-seul.patch` | `patches.py` (saut du lanceur) et `romfs_exclude_ffx.tsv` | 00 et 01 pour servir |
| `patchs/03-nro-patches-ips.patch` | variable `DM_NRO_PATCHES` | aucun |
| `patchs/04-parade-redemarrages-gpu.patch` | parade aux redémarrages du GPU | aucun |
| `patchs/05-manette-ffx.patch` | manette du jeu, interface avec l'hôte (`hle_ffx_touch.c`), Overdrive, remise des touches par défaut | aucun |
| `patchs/06-francais-menu-pause.patch` | français de l'app, langue des libellés de la manette, sections du jeu dans le menu de la roue, pause sous le menu | 05 |
| `patchs/07-app-title.patch` | option `--app-title` | 06 (lignes voisines) |
| `patchs/08-banc-simulateur.patch` | banc d'essai `dm/ios/tests/duo-ffx` | 05 et 06 |
| `patchs/09-correctifs-hote.patch` | date de sauvegarde hors calendrier, noms des entrées d'image dans `DM_FSLOG` | aucun |
| `patchs/10-pause-seulement-plus.patch` | sur l'écran Pause du jeu, la manette à l'écran ne transmet que la touche + | 05 |
| `patchs/11-overdrive-auto-et-libelles.patch` | libellés « Passer » et « Sauter », Booster « Overdrive auto » (un interrupteur par personnage ; celui de Lulu n'a jamais été vérifié) | 05, 06 et 10 |
| `patchs/12-stick-de-lulu.patch` | Overdrive de Lulu : l'hôte suit la rotation du doigt et fait tourner le stick du jeu par quarts de tour ; vérifié par simulation hors jeu, puis dans un vrai combat sur un appareil réel | 05 et 11 |

Chaque patch commence par quelques lignes de description. Appliquée dans cet ordre sur le commit de base, la série redonne exactement l'arbre qui a servi à construire la version essayée.

Deux points à connaître avant d'appliquer :

- **Le patch 02 empêche de reconstruire la collection complète.** `patch_nso.py` applique le `patches.py` du profil à toute construction de ce jeu, avec ou sans `--romfs-exclude`. Tant que ce fichier est là, une construction de la collection démarre elle aussi sur FINAL FANTASY X, sans lanceur. Pour revenir à la collection : retirer `dm/games/0100B3600AE9A000/patches.py` et reconstruire (sans `--romfs-exclude`).
- **`hle_ffx_touch.c` (patch 05) contient encore une ancienne couche « toucher les lignes des menus et les cibles », ABANDONNÉE.** Ce n'est pas une fonction proposée. Elle a été remplacée par la manette complète, qui coupe cette couche tant qu'elle est affichée. Elle est restée dans le fichier pour que l'arbre corresponde à la version essayée. D'après le code (pas essayé), l'hôte y retombe quand la manette complète n'est pas affichée : disposition 2D ou 3D choisie dans le menu, ou manette physique branchée. Un toucher sur l'image devient alors une commande du jeu. Voir `NOTES.md`, section 4.8.

Le dossier `profil/` explique où se trouvent les fichiers du profil (tous sont dans les patchs).

### Appliquer et construire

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
- `-l fr` : jeu, app et libellés de la manette en français. Avec toute autre langue (`-l en-US` par exemple, ou sans `-l`), les libellés de la manette et les sections du jeu dans le menu de la roue sont en anglais, et l'app garde les textes anglais de nxnative. La manette suit la langue du jeu au démarrage de l'app : celle donnée à `-l`, ou celle choisie ensuite dans les réglages de l'app.
- `--bundle-id` : à remplacer par son propre identifiant. La signature de l'IPA se fait avec ses propres moyens. La version essayée était signée avec un profil qui a la capacité « Extended Virtual Addressing » : sans elle, la collection complète s'arrêtait dès le démarrage, faute d'espace d'adressage pour ses 1 432 modules NRO. Pour FINAL FANTASY X seul (584 modules), l'essai sans cette capacité n'a pas été fait.
- `--app-name FFX --app-title "FINAL FANTASY X"` : « FINAL FANTASY X » serait coupé sous l'icône. Sans `--icon`, l'icône est celle de la collection, lue dans la copie du jeu.
- La version essayée a été construite avec `DM_NRO_PATCHES` pointant vers des patchs IPS tiers (voix japonaises), non fournis ici. Le fichier `romfs_exclude_ffx.tsv` en tient compte pour un fichier : voir `NOTES.md`, section 3.3.

#### Voix japonaises (facultatif)

Pour jouer avec les textes dans sa langue et les voix japonaises, la version essayée utilise l'undub de masagrator : [Final Fantasy X/X-2 Undub](https://gamebrew.org/wiki/Final_Fantasy_X_X-2_Undub_Switch) (version du 28/04/2019). Tout le mérite de ce patch revient à son auteur. Il n'est pas redistribué ici : il se télécharge depuis sa page.

Une fois l'archive décompressée, seuls les trois fichiers `.ips` du dossier `Atmosphere/nro_patches/FFX_undub/` servent. Les indiquer à la construction :

```sh
DM_NRO_PATCHES=<dossier décompressé>/Atmosphere/nro_patches \
  python3 scripts/build_ipa_from_nsp.py ...
```

Sans cette variable, le jeu garde les voix de sa version d'origine.

### Défauts connus, non corrigés

- Les boutiques, le blitzball et la fin du jeu n'ont pas été essayés.
- La page « Config. de la manette » du jeu réaffecte un bouton dès qu'on appuie sur une touche, et ce réglage reste enregistré dans la sauvegarde des options. Depuis le patch 10, la manette à l'écran ne peut plus y mener (seule la touche + passe pendant la pause). Une manette physique n'est pas filtrée. L'app remet l'affectation d'origine au lancement suivant.
- Sur iPhone, la croix déborde un peu sur l'image.
- Le journal montre une erreur « no render target could get an MTLTexture » à chaque ouverture du sphérier, sans effet visible.
- X-2 n'est pas proposé dans cette variante.
- La parade aux redémarrages du GPU n'a jamais été vue à l'œuvre (voir `NOTES.md`, section 6).

Le détail et les pistes sont dans `NOTES.md`.

### Ce que ce dépôt ne contient pas

Aucun fichier du jeu (ni ROM, ni RomFS, ni module NRO, ni shader extrait), aucune clé, aucune IPA, aucune sauvegarde, aucun patch IPS, aucune capture du jeu et aucune icône tirée du jeu. Il faut sa propre copie légale de la cartouche.

Le profil du patch 00 contient des tables d'empreintes de shaders et des chemins de fichiers internes du jeu, comme les autres profils de nxnative.

### Outils

- `outils/romfs/` : lister les fichiers d'une image RomFS de nxnative (`liste.py`, `index.py`), le contenu des archives VBF du jeu (`vbf.py`), et les fichiers réellement lus d'après un journal `DM_FSLOG` (`lus.py`, avec le patch 09). C'est ainsi qu'a été dressée la liste de `romfs_exclude_ffx.tsv`.
- `outils/journal/chrono.py` : date chaque erreur de command buffer d'un journal de l'hôte, pour la rapprocher des rapports `gpuEvent` d'iOS.

### Licence

MIT, comme nxnative, dont ces patchs modifient le code. Voir `LICENSE`.

*FINAL FANTASY* est une marque de Square Enix. Ce dépôt n'a aucun lien avec Square Enix, Nintendo ni les auteurs de nxnative.
