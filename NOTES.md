# Notes techniques

Notes de travail du portage de *FINAL FANTASY X* (cartouche Switch *FINAL FANTASY X/X-2 HD Remaster*) sur iPhone, iPhone Duo et iPad avec nxnative. Elles décrivent ce qui a été relevé dans le jeu, ce que font les patchs et comment ils ont été essayés. Sauf mention contraire, les adresses sont relatives au module FINAL FANTASY X (`ffx_phyreApp_2015.nro`) ou au `main` de la version 1.0.0 de la cartouche.

## 1. Objet et état

- Jeu : cartouche `0100B3600AE9A000`, version 1.0.0, sans mise à jour. La version eShop (`0100BC300CB48000`) a déjà un profil dans nxnative ; le profil de la cartouche en est une copie (patch 00).
- Outil : nxnative, commit `c56ec4d7e411662949a199e87d41aef6d7b64e2c`.
- Ce qui marche dans l'état décrit ici, vu sur un iPhone 17 Pro Max : démarrage direct sur FINAL FANTASY X, écran titre, chargement d'une partie, terrain, dialogues à choix, menus (Objets, État, changement de personnage), combat gagné avec cible, Relève, Défense et Overdrive de Wakka, pause sous le menu de la roue crantée, réglages de la manette. Aucune ligne `[RED]` ni plantage pendant ces essais.
- Ce qui n'a pas été vu : voir la section 8.

## 2. Le jeu, techniquement

- SDK 5.4.0, PhyreEngine (Virtuos), FMOD, API graphique NVN.
- Modules initiaux : `main`, `subsdk0` (NintendoSDK_movie) et `sdk`. Le lanceur de la collection, FINAL FANTASY X, X-2, Last Mission et les effets vivent dans 1 432 modules NRO enregistrés par des fichiers NRR. FINAL FANTASY X : `ffx_phyreApp_2015.nro` et 583 modules d'effets (`nro/magicFiles/FFX/`).
- Image des données (RomFS) de la cartouche : 28,9 Go, dont des archives VBF (magie `SRYK`) de 2 à 6,5 Go, les vidéos de FFX (5,0 Go) et de X-2 (5,0 Go), et deux vidéos du bonus « Will » (3,9 Go).
- Le jeu a un système tactile (`TouchManager`), mais seuls les menus Soin rapide et Configuration rapide s'y inscrivent. Les menus et les combats ne lisent pas l'écran tactile : d'où une manette dessinée par l'app, qui appuie sur les touches du jeu.
- Disposition japonaise des boutons : A valide, B annule.

## 3. FINAL FANTASY X seul

### 3.1 Le saut du lanceur (`patches.py`)

`nnMain` (main+0x3eb0) garde le programme à lancer dans w21, mis à 0 (le lanceur) par `0x40cc: mov w21, wzr`. Une boucle charge le module voulu par `LoadAndRun<…>` (une copie par programme), le lance, puis lit la commande suivante dans la structure que le module renvoie. Le lanceur ne prépare rien dont FFX dépende : fenêtre, appareil NVN, allocateur et sauvegarde appartiennent à `main`, et chaque module crée son propre système FMOD.

Deux mots de 4 octets suffisent, appliqués par `patch_nso.py` avant la réécriture (octets d'origine vérifiés) :

- `0x40cc` : `f5031f2a` devient `35008052` (`mov w21, #1`) : FINAL FANTASY X d'abord ;
- `0x4124` : `ab000094` devient `c3010094` (`bl 0x4830` au lieu de `bl 0x43d0`) : la réinitialisation en jeu (L+R+ZL+ZR+−++), qui renvoie 0, relance FFX au lieu du lanceur.

Sur Mac, le premier logo de FFX arrive vers 3,5 à 4 s après le lancement, contre environ 20 s avec le lanceur.

Effet de bord : `patch_nso.py` charge le `patches.py` du profil pour toute construction de ce jeu. Tant qu'il est là, la collection complète démarre elle aussi sur FFX.

`hle_ffx_touch.c` contient en plus un fil qui choisit FFX dans la liste du lanceur si celui-ci apparaît (antérieur à `patches.py`). Avec `patches.py`, le lanceur n'apparaît pas et ce fil s'arrête seul au bout de trois minutes. Sans `patches.py`, il choisirait FFX à la place du joueur, sauf avec `DM_FFX_LAUNCHER=1`.

### 3.2 L'image réduite (`--romfs-exclude`)

- Seuls des fichiers entiers sont retirés de l'image ; aucune archive VBF n'est réécrite.
- Retirés : le lanceur (son module et `metamenu.vbf`), X-2 et Last Mission (`FFX2_Data.vbf`, vidéos, 845 modules), le bonus « Will » (son module et ses deux vidéos), `END_us.mp4`, les polices coréennes et chinoises du menu pause.
- Gardés : `FFX_Data.vbf`, les vidéos de FFX, `Common_Data.vbf` entier (2,2 Go, en partie partagé avec X-2, impossible à découper sans le réécrire), le reste du menu pause, et `copyright_FFX.raw` et `copyright_launcher.raw` (`main` les ouvre lui-même ; un échec d'ouverture déclenche une assertion).
- La liste a été dressée à partir des fichiers réellement lus pendant des parties sur Mac (journal `DM_FSLOG`, outils de `outils/romfs/`) et de la lecture du code.
- Chiffres mesurés : image de 11 647 726 405 octets (1 308 fichiers) ; 584 modules NRO dans la table de l'app au lieu de 1 432 ; exécutable de l'app de 1,31 Go au lieu de 2,58 Go ; app installée de 1,60 Go ; IPA de 291 Mo.
- L'identité de l'image (`romfs.id`) change : l'app construite avec `--romfs-exclude ffx` n'accepte que l'image réduite.

### 3.3 Le cas de `END_us.mp4`

La liste des vidéos que lit FFX dépend de la « master version » de `LocalizationManager`, tirée de la langue du système. La version essayée était construite avec des patchs IPS tiers (voix japonaises) qui échangent ces listes : en français, FFX lit alors la liste japonaise, qui nomme `END_asia.mp4` et jamais `END_us.mp4`. Ce dernier (1,04 Go) a donc été retiré.

Sans ces patchs, ou avec `DM_LANG=ja`, la liste lue pourrait nommer `END_us.mp4` à la fin du jeu. Ce n'est pas vérifié. Dans le doute, retirer la ligne `END_us.mp4` de `romfs_exclude_ffx.tsv`. La fin du jeu n'a été vue dans aucune configuration.

## 4. La manette et son interface avec l'hôte

### 4.1 Principe

L'app dessine une manette complète (disposition « Tactile » du menu de la roue, celle par défaut pour ce jeu). L'hôte (`hle_ffx_touch.c`) lit l'état du jeu en mémoire et dit à l'app ce que le jeu montre ; l'app affiche les touches qui ont un sens à ce moment, et l'hôte les transmet au jeu comme une manette de joueur 1 (`dm_script_state2` de `hle_hid.c`, combinée avec une manette physique éventuelle). Le jeu fait lui-même tout changement : rien n'est écrit dans sa mémoire, sauf l'interrupteur des combats aléatoires (4.6).

Tant que la manette complète est affichée, un toucher sur l'image ne fait rien.

### 4.2 Ce que montre le jeu (`dm_ffx_context`)

- -1 : pas cette collection ; 0 : un programme que la couche ne connaît pas (lanceur, X-2) ; 1 : terrain ; 2 : menu ; 3 : combat.
- Combat : `btl+0x10 == 1` (statut du combat). Menu : un drapeau de menu, ou un écran « CloudUI » de la remasterisation (charger, sauvegarder). Ensuite, tout écran qui dessine la main pointée depuis moins d'une seconde compte comme un menu : écran titre, fenêtres de choix des dialogues.
- La main pointée est dessinée par trois fonctions seulement (`TkMn2DrawCrossCursor`, `TkMn2DrawCrossCmdCursor`, `TkMn2DrawStatiCursor`), toujours appelées par la PLT du module. `loader.c` passe leurs cases de saut à `dm_ffx_slot`, qui les fait pointer vers une petite cale (registres x16 et x17 seulement, sans pile) : elle note les arguments dans un anneau, puis appelle la fonction du jeu.
- Quelques écrans dessinent leur curseur autrement (liste des sauvegardes, sphérier, aide). Leur état est une donnée statique sans symbole ; chaque adresse est vérifiée une fois contre la paire `adrp` d'une fonction exportée qui l'utilise. Si la vérification échoue, l'écran est laissé tel quel.

### 4.3 Les touches selon le contexte

| Contexte | Pouce gauche | Pouce droit | Plaques | Tiroir « ••• » |
|---|---|---|---|---|
| Terrain | stick flottant (là où le pouce se pose, dans les 45 % de gauche) | « Action » (A) | Pause, Menu, Retour | Aide, Passer, Marcher (interrupteur qui garde B appuyé) |
| Menu | croix | « Valider » (A) | Pause, Retour (Perso ◀ ▶ si la place le permet) | Perso ◀, Perso ▶, Page ▲, Page ▼, Aide, État |
| Combat | croix | « Valider » (A) | Pause, Relève, Défense, Retour | CTB, Page ▲, Page ▼, Aide, Passer |
| Programme inconnu | croix | « Valider » (A) | Pause, Menu, Retour | L, R, ZL, ZR, Y, − |

Les noms viennent des textes officiels du jeu en français (liste des fonctions de la manette du portage HD). Une plaque garde sa touche appuyée tant que le doigt reste dessus. Sur la croix, un doigt peut glisser d'une flèche à l'autre.

Placement : la croix et Valider à 54 % de la hauteur de l'image, sur les côtés, déplacés le moins possible pour éviter les plaques, la roue, l'encoche de la caméra et les fenêtres du jeu (liste des commandes de combat, ligne d'aide, panneau de l'équipe, ordre des tours). Taille des touches réglée sur une unité qui dépend de l'écran, avec des cibles d'au moins 44 points. Sur iPad, les touches restent dans la bande sous l'image, aux coins bas.

Réglages dans le menu de la roue : taille (Normale, Petite, Grande), opacité (100, 70, 45, 25 %), manette affichée ou masquée. Un appui long sur la roue masque ou affiche la manette. Une manette physique branchée fait disparaître la manette tactile. Une petite lune près de la roue rappelle que les combats aléatoires sont coupés.

### 4.4 Les Overdrive

Les fenêtres de saisie partagent un bloc statique du module, retrouvé par l'ancre de `TOBtlGetTidusLimitWindowStatus`. Pendant une saisie, une commande propre s'affiche par dessus l'image :

- Tidus (Escrime) et Wakka (Jackpot) : un bouton A jaune, appuyé à l'instant où le doigt se pose (la zone gagnante de Tidus ne dure que deux images).
- Auron (Arcanes) : une rangée des touches que la combinaison demande, dans un ordre fixe ; le joueur suit l'ordre affiché par le jeu.
- Lulu (Subjuguer) : un stick pour le pouce droit. Il agit sur les deux sticks, car on n'a pas vu lequel le jeu lit à ce moment.

L'Overdrive de Wakka a été joué sur l'iPhone ; celui de Lulu n'a jamais été atteint dans un vrai combat.

### 4.5 La remise des touches par défaut

Le jeu garde l'affectation de ses touches dans `save:/GameSettings` (ligne `ffxKeyBinding=` suivie de 81 nombres) ; son écran Pause permet de la changer. Les nombres 19 à 23 portent les cinq boutons principaux (`12,13,11,14,15` par défaut). Sur l'appareil du joueur, Valider et Annuler s'étaient retrouvés échangés par des touchers involontaires dans cet écran : toutes les validations de l'app devenaient des annulations. `dm_ffx_settings`, appelée par `hle_fs.c` au montage de la sauvegarde, remet ces cinq nombres par défaut avant que le jeu lise le fichier. Le reste du fichier n'est pas touché ; un format inattendu le laisse tel quel.

### 4.6 Les combats aléatoires

L'interrupteur « Rencontres aléatoires » (section « Boosters ») bascule `EnableBattle`, que seul `MsBattleEncountExe` lit. Le niveau de rencontres de la version PC (`g_encounter_level`) n'a pas été retenu : l'écrire à 0 plantait le jeu sur Mac, en voulant afficher une icône que la version Switch n'a pas. Vitesse et combat automatique passent par la même icône : non essayés.

### 4.7 Commande de test

`DM_CTL` reçoit une commande `drag <x0> <y0> <x1> <y1> <secondes>` (un doigt posé, déplacé, tenu puis levé), utile sur Mac pour essayer les gestes.

### 4.8 L'ancienne couche abandonnée

Avant la manette complète, la couche de `hle_ffx_touch.c` transformait les gestes sur l'image en commandes : glisser pour le stick, toucher pour A, toucher une ligne d'une liste de combat ou un combattant pour le choisir, toucher une ligne d'un menu pour y amener la main puis valider, zones au bord de l'image pour Menu, Retour, Relève et Pause. Après essai sur les appareils, le joueur a préféré une manette complète, avec toutes les touches nommées. Cette couche n'est pas une fonction proposée.

Elle est restée dans le fichier pour que l'arbre corresponde à la version essayée. La manette complète la coupe (`dm_ffx_front_buttons(2)`) tant qu'elle est affichée. D'après le code, l'hôte y retombe sinon : disposition 2D ou 3D choisie dans le menu de la roue, ou manette physique branchée. Ce cas n'a pas été essayé. `DM_FFX_TOUCH=0` coupe tout `hle_ffx_touch.c`, y compris ce dont la manette complète a besoin.

## 5. Menu de la roue, français, pause

- Français : une table `DmText` (texte anglais exact vers sa traduction) dans `LauncherSettings.swift`, choisie par la langue du jeu (`DM_LANG`). Les textes sans traduction restent en anglais. Tailles et dates suivent la même langue. Les dialogues des sauvegardes iCloud ont des phrases françaises construites à part (accord « cet iPhone », « ce Mac »).
- Pause : à l'ouverture du menu, l'horloge du jeu est gelée par une raison à elle (5, ajoutée à `GFZ_WAIT_MASK` dans `hle_os.c`) : les fils du jeu qui lisent l'horloge attendent, comme en arrière-plan. Le son est suspendu par le même niveau que l'arrière-plan et les interruptions. L'image reste celle d'avant. C'est un niveau, pas un compteur : une double ouverture ou une fermeture sans ouverture ne change rien.
- Sur l'iPhone : 12 ouvertures et 12 fermetures strictement alternées, image identique tant que le menu est ouvert, le jeu repart ensuite normalement. Le passage en arrière-plan pendant le menu n'a pas été essayé, et le son n'a pas été écouté.
- Sur un écran de type menu (le titre), pendant que le menu est ouvert, la manette repasse aux touches du terrain : le jeu figé ne dessine plus sa main. Tout revient à la fermeture.
- Une rotation choisie dans le menu tourne l'interface, mais l'image du jeu ne se redessine qu'à la reprise.

## 6. Redémarrages du GPU et parade

- Symptôme : de brefs clignotements, d'abord vus en combat sur l'iPhone Duo.
- Relevé dans les journaux : des command buffers rejetés avec `kIOGPUCommandBufferCallbackErrorInnocentVictim`, un pour un avec des rapports `gpuEvent` d'iOS (`restart_reason 12`, « DSF Pause Timeout », processus inconnu, aucun coupable désigné). C'est un redémarrage complet du GPU par le système, pas une erreur du jeu. Environ 1,5 par minute sur l'iPhone Duo, environ 0,04 par minute sur l'iPhone 17 Pro Max, toujours en scène 3D, jamais dans les menus, en combat comme en exploration.
- Avant la parade, l'image dont le travail avait été jeté était quand même affichée : une image périmée ou incomplète pendant environ 33 ms, très probablement le clignotement.
- La parade (patch 04) note l'intervalle de chaque command buffer rejeté et ne présente pas une image mise en file pendant cet intervalle : l'image d'avant reste une image de plus. Elle ne peut pas empêcher le redémarrage lui-même.
- Elle n'a jamais été mesurée ni observée à l'œil : pendant les essais de la version qui l'embarque, aucun redémarrage n'a eu lieu. Elle est active pour tous les jeux ; `DM_NVN_VICTIM_HIDE=0` la coupe.

## 7. Construction et essais

- Mac : parcours rejoué sans fenêtre ni son (démarrage, chargement, marche, menus, combat), journaux comparés d'une version à l'autre.
- iPhone 17 Pro Max : app installée et pilotée à distance, vrais touchers injectés par XCUITest, captures et journaux relus après chaque étape.
- iPhone Duo : versions précédentes jouées par le joueur. Avec un profil de signature sans « Extended Virtual Addressing », la collection complète s'arrêtait une seconde après l'ouverture (« failed to reserve … address space ») ; avec cette capacité, tout fonctionnait.
- Banc au simulateur (`dm/ios/tests/duo-ffx`, patch 08) : 73 tests lors du dernier passage ; deux échouent, déjà connus des séances précédentes : `testDockingDropsTheTapLayout` et `testProductionRootRelayoutsMetalAndInputDuringWindowResizing`. Le premier attend que la disposition Tactile disparaisse en mode TV (lu dans le test), alors que ce jeu la garde volontairement (patch 05) ; la cause du second n'a pas été cherchée. Le banc compile `DmGamepad.m`, `front_ios.m`, `GameMenu.swift`, `LauncherSettings.swift` et `SaveSyncReport.swift` avec des bouchons ; il ne fait pas tourner le jeu et ne vérifie pas la présentation réelle du menu par UIKit.
- Sauvegardes de test : parties venues d'une autre plateforme et converties au format Switch (date de 8 octets, puis le corps). Leur date sortait du calendrier et faisait planter `ToCalendarTime` : c'est le correctif de `hle_time.c` (patch 09). Elles ne sont pas fournies.

## 8. Limites connues

- Aucune vidéo du jeu n'a été jouée avec l'image réduite.
- Overdrive de Lulu jamais atteint dans un vrai combat.
- Boutiques, blitzball et fin du jeu non essayés.
- Sur l'écran Pause du jeu, la touche « État » du tiroir ouvre la configuration des touches, où l'on peut réaffecter les boutons. L'app remet l'affectation d'origine au lancement suivant (4.5), pas pendant la partie.
- Sur iPhone, la croix déborde un peu sur l'image (logo du titre, bord gauche des menus).
- Une erreur « no render target could get an MTLTexture » au journal à chaque ouverture du sphérier, sans effet visible.
- X-2, Last Mission et le bonus « Will » ne sont pas proposés dans cette variante.
- Manette de cette version jamais essayée sur un iPhone Duo réel ; iPad seulement au simulateur.
- Viser tous les alliés ou tous les ennemis, la saisie d'un nom, les quantités en boutique : touches non relevées en jeu.
- Le geste natif « Soin rapide » du jeu (glisser sur l'écran tactile) n'est plus accessible tant que la manette complète est affichée, puisqu'un toucher sur l'image ne fait rien.

## 9. Pistes

- Essayer la manette de cette version sur un iPhone Duo réel, et le jeu sur un iPad.
- Jouer les vidéos et la fin du jeu avec l'image réduite, avec et sans patchs de voix, pour trancher le cas de `END_us.mp4`.
- Retirer l'ancienne couche de gestes de `hle_ffx_touch.c`, ou la couper aussi quand la manette complète n'est pas affichée.
- Proposer `--romfs-exclude`, `--app-title`, `DM_NRO_PATCHES` et le correctif de `hle_time.c` à nxnative séparément, car ils ne dépendent pas du jeu.
- Cacher « État » sur l'écran Pause du jeu, pour éviter la configuration des touches.
