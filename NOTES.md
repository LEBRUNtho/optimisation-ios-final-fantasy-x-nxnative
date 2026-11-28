# Technical notes

[English](#english) | [Français](#français)

## English

Working notes on the port of *FINAL FANTASY X* (Switch cartridge *FINAL FANTASY X/X-2 HD Remaster*) to iPhone, iPhone Duo and iPad with nxnative. They describe what was found in the game, what the patches do and how they were tested. Unless stated otherwise, addresses are relative to the FINAL FANTASY X module (`ffx_phyreApp_2015.nro`) or to the `main` of version 1.0.0 of the cartridge.

### 1. Purpose and status

- Game: cartridge `0100B3600AE9A000`, version 1.0.0, without update. The eShop version (`0100BC300CB48000`) already has a profile in nxnative; the cartridge profile is a copy of it (patch 00).
- Tool: nxnative, commit `c56ec4d7e411662949a199e87d41aef6d7b64e2c`.
- What works in the state described here, seen on an iPhone 17 Pro Max: direct start on FINAL FANTASY X, title screen, loading a game, field, dialogue choices, menus (Items, Status, character change), won battle with target, Swap, Defend and Wakka's Overdrive, pause under the gear menu, controller settings. No `[RED]` line and no crash during these tests.
- Also verified on a real device: the game videos with the reduced image, and Lulu's Overdrive in a real battle.
- What was not seen: see section 8.

### 2. The game, technically

- SDK 5.4.0, PhyreEngine (Virtuos), FMOD, NVN graphics API.
- Initial modules: `main`, `subsdk0` (NintendoSDK_movie) and `sdk`. The collection launcher, FINAL FANTASY X, X-2, Last Mission and the effects live in 1,432 NRO modules registered by NRR files. FINAL FANTASY X: `ffx_phyreApp_2015.nro` and 583 effect modules (`nro/magicFiles/FFX/`).
- Data image (RomFS) of the cartridge: 28.9 GB, including VBF archives (magic `SRYK`) of 2 to 6.5 GB, the videos of FFX (5.0 GB) and of X-2 (5.0 GB), and two videos of the « Will » bonus (3.9 GB).
- The game has a touch system (`TouchManager`), but only the Quick Heal and Quick Configuration menus register with it. Menus and battles do not read the touch screen: hence a controller drawn by the app, which presses the game's buttons.
- Japanese button layout: A confirms, B cancels.

### 3. FINAL FANTASY X alone

#### 3.1 Skipping the launcher (`patches.py`)

`nnMain` (main+0x3eb0) keeps the program to launch in w21, set to 0 (the launcher) by `0x40cc: mov w21, wzr`. A loop loads the wanted module through `LoadAndRun<…>` (one copy per program), runs it, then reads the next command in the structure the module returns. The launcher prepares nothing FFX depends on: window, NVN device, allocator and save belong to `main`, and each module creates its own FMOD system.

Two 4 byte words are enough, applied by `patch_nso.py` before the rewrite (original bytes checked):

- `0x40cc`: `f5031f2a` becomes `35008052` (`mov w21, #1`): FINAL FANTASY X first;
- `0x4124`: `ab000094` becomes `c3010094` (`bl 0x4830` instead of `bl 0x43d0`): the in-game reset (L+R+ZL+ZR+−++), which returns 0, restarts FFX instead of the launcher.

On Mac, the first FFX logo arrives about 3.5 to 4 s after launch, against about 20 s with the launcher.

Side effect: `patch_nso.py` loads the profile's `patches.py` for every build of this game. As long as it is there, the full collection also starts on FFX.

`hle_ffx_touch.c` also contains a thread that picks FFX in the launcher list if the launcher appears (older than `patches.py`). With `patches.py`, the launcher does not appear and this thread stops by itself after three minutes. Without `patches.py`, it would pick FFX in place of the player, except with `DM_FFX_LAUNCHER=1`.

#### 3.2 The reduced image (`--romfs-exclude`)

- Only whole files are removed from the image; no VBF archive is rewritten.
- Removed: the launcher (its module and `metamenu.vbf`), X-2 and Last Mission (`FFX2_Data.vbf`, videos, 845 modules), the « Will » bonus (its module and its two videos), `END_us.mp4`, the Korean and Chinese fonts of the pause menu.
- Kept: `FFX_Data.vbf`, the FFX videos, the whole `Common_Data.vbf` (2.2 GB, partly shared with X-2, impossible to split without rewriting it), the rest of the pause menu, and `copyright_FFX.raw` and `copyright_launcher.raw` (`main` opens them itself; a failure to open triggers an assertion).
- The list was drawn up from the files actually read during play on Mac (`DM_FSLOG` log, tools in `outils/romfs/`) and from reading the code.
- Measured figures: image of 11,647,726,405 bytes (1,308 files); 584 NRO modules in the app table instead of 1,432; app executable of 1.31 GB instead of 2.58 GB; installed app of 1.60 GB; IPA of 291 MB.
- The image identity (`romfs.id`) changes: the app built with `--romfs-exclude ffx` only accepts the reduced image.

#### 3.3 The case of `END_us.mp4`

The list of videos FFX reads depends on the « master version » of `LocalizationManager`, taken from the system language. The tested version was built with third party IPS patches (Japanese voices) that swap these lists: in French, FFX then reads the Japanese list, which names `END_asia.mp4` and never `END_us.mp4`. The latter (1.04 GB) was therefore removed.

Without these patches, or with `DM_LANG=ja`, the list read could name `END_us.mp4` at the end of the game. This is not verified. When in doubt, remove the `END_us.mp4` line from `romfs_exclude_ffx.tsv`. The end of the game has not been seen in any configuration.

### 4. The controller and its interface with the host

#### 4.1 Principle

The app draws a full controller (« Tactile » (Touch) layout in the gear menu, the default one for this game). The host (`hle_ffx_touch.c`) reads the game state in memory and tells the app what the game shows; the app displays the buttons that make sense at that moment, and the host passes them to the game as a player 1 controller (`dm_script_state2` in `hle_hid.c`, combined with a possible physical controller). The game makes every change itself: nothing is written into its memory, except the random encounters switch (4.6).

While the full controller is shown, a touch on the picture does nothing.

#### 4.2 What the game shows (`dm_ffx_context`)

- -1: not this collection; 0: a program the layer does not know (launcher, X-2); 1: field; 2: menu; 3: battle.
- Battle: `btl+0x10 == 1` (battle status). Menu: a menu flag, or a « CloudUI » screen of the remaster (load, save). Then, any screen that has drawn the pointing hand less than one second ago counts as a menu: title screen, dialogue choice windows.
- The pointing hand is drawn by three functions only (`TkMn2DrawCrossCursor`, `TkMn2DrawCrossCmdCursor`, `TkMn2DrawStatiCursor`), always called through the module's PLT. `loader.c` passes their jump slots to `dm_ffx_slot`, which points them to a small shim (registers x16 and x17 only, no stack): it records the arguments in a ring, then calls the game function.
- A few screens draw their cursor differently (save list, sphere grid, help). Their state is static data without a symbol; each address is checked once against the `adrp` pair of an exported function that uses it. If the check fails, the screen is left as is.

#### 4.3 Buttons by context

| Context | Left thumb | Right thumb | Plates | « ••• » drawer |
|---|---|---|---|---|
| Field | floating stick (where the thumb lands, in the left 45 %) | « Action » (A) | Pause, Menu, Retour | Aide, Passer, Marcher (switch that keeps B pressed) |
| Menu | D-pad | « Valider » (A) | Pause, Retour (Perso ◀ ▶ if there is room) | Perso ◀, Perso ▶, Page ▲, Page ▼, Aide, État |
| Battle | D-pad | « Valider » (A) | Pause, Relève, Défense, Retour | CTB, Page ▲, Page ▼, Aide, Passer |
| Unknown program | D-pad | « Valider » (A) | Pause, Menu, Retour | L, R, ZL, ZR, Y, − |

The names come from the game's official French texts (list of controller functions of the HD port): Retour (Back), Aide (Help), Passer (Pass), Marcher (Walk), Perso (Character), État (Status), Relève (Swap), Défense (Defend), Valider (Confirm). A plate keeps its button pressed as long as the finger stays on it.

These French names are used when the game is built in French (`-l fr`, or French picked in the app's settings). In any other language, patch 06 shows English names instead, through one function, `dm_lang_french()` (the `DmText` choice of section 5): Back, Help, Walk, Char (Perso), Status, Switch (Relève), Confirm, Rotate (Lulu's Overdrive), More keys, and in the gear menu « Touch controls » (Button size: Normal, Small, Large; Button opacity; On-screen controls: Shown, Hidden) and « Boosters » (Random encounters). Since patch 11, the battle plate X reads Passer in French and Defend in English, the drawer's Y reads Sauter and Skip, and the Booster « Overdrive auto » reads « Auto Overdrive ». Action, Menu, Pause, Page, CTB, Stick and the button letters are the same in both languages. The English names were not checked against the game's own English texts. On the D-pad, a finger can slide from one arrow to another.

Placement: the D-pad and Valider at 54 % of the picture height, on the sides, moved as little as possible to avoid the plates, the gear, the camera notch and the game windows (battle command list, help line, party panel, turn order). Button size set on a unit that depends on the screen, with targets of at least 44 points. On iPad, the buttons stay in the band below the picture, at the bottom corners.

Settings in the gear menu: size (Normale, Petite, Grande: Normal, Small, Large), opacity (100, 70, 45, 25 %), controller shown or hidden. A long press on the gear hides or shows the controller. A connected physical controller makes the touch controller disappear. A small moon near the gear is a reminder that random encounters are turned off.

#### 4.4 The Overdrives

The input windows share a static block of the module, found through the anchor of `TOBtlGetTidusLimitWindowStatus`. During an input, a dedicated control is shown over the picture:

- Tidus (Swordplay) and Wakka (Slots): a yellow A button, pressed the instant the finger lands (Tidus's winning zone lasts only two frames).
- Auron (Bushido): a row of the buttons the combination asks for, in a fixed order; the player follows the order shown by the game.
- Lulu (Fury): a stick for the right thumb. It acts on both sticks, because it was not seen which one the game reads at that moment.

Wakka's Overdrive was played on the iPhone; Lulu's was validated in a real battle on a real device.

#### 4.5 Resetting the default buttons

The game keeps its button mapping in `save:/GameSettings` (line `ffxKeyBinding=` followed by 81 numbers); its Pause screen lets you change it. Numbers 19 to 23 hold the five main buttons (`12,13,11,14,15` by default). On the test device, Confirm and Cancel had ended up swapped by accidental touches in this screen: all the app's confirmations became cancellations. `dm_ffx_settings`, called by `hle_fs.c` when the save is mounted, resets these five numbers to default before the game reads the file. The rest of the file is not touched; an unexpected format leaves it as is.

#### 4.6 Random encounters

The « Rencontres aléatoires » (Random encounters) switch (« Boosters » section) toggles `EnableBattle`, which only `MsBattleEncountExe` reads. The encounter level of the PC version (`g_encounter_level`) was not kept: writing it to 0 crashed the game on Mac, trying to show an icon the Switch version does not have. Speed and auto battle go through the same icon: not tried.

#### 4.7 Test command

`DM_CTL` accepts a command `drag <x0> <y0> <x1> <y1> <secondes>` (a finger placed, moved, held then lifted), useful on Mac to try the gestures.

#### 4.8 The old abandoned layer

Before the full controller, the layer in `hle_ffx_touch.c` turned gestures on the picture into commands: swipe for the stick, tap for A, tap a line of a battle list or a fighter to choose it, tap a line of a menu to bring the hand there and confirm, zones at the edge of the picture for Menu, Back, Swap and Pause. After trying it on the devices, a full controller, with all buttons named, was preferred. This layer is not an offered feature.

It stayed in the file so that the tree matches the tested version. The full controller disables it (`dm_ffx_front_buttons(2)`) while it is shown. According to the code, the host falls back to it otherwise: 2D or 3D layout chosen in the gear menu, or physical controller connected. This case has not been tried. `DM_FFX_TOUCH=0` disables all of `hle_ffx_touch.c`, including what the full controller needs.

### 5. Gear menu, French, pause

- French: a `DmText` table (exact English text to its translation) in `LauncherSettings.swift`, chosen by the game language (`DM_LANG`). Texts without a translation stay in English. Sizes and dates follow the same language. The iCloud save dialogs have French sentences built separately (agreement « cet iPhone », « ce Mac »).
- Pause: when the menu opens, the game clock is frozen by a reason of its own (5, added to `GFZ_WAIT_MASK` in `hle_os.c`): the game threads that read the clock wait, as in the background. Sound is suspended by the same level as the background and interruptions. The picture stays the previous one. It is a level, not a counter: a double open or a close without open changes nothing.
- On the iPhone: 12 opens and 12 closes strictly alternated, identical picture while the menu is open, the game then resumes normally. Going to the background during the menu has not been tried, and the sound has not been listened to.
- On a menu type screen (the title), while the menu is open, the controller switches back to the field buttons: the frozen game no longer draws its hand. Everything comes back on closing.
- A rotation chosen in the menu turns the interface, but the game picture is only redrawn on resume.

### 6. GPU restarts and workaround

- Symptom: brief flickers, first seen in battle on the iPhone Duo.
- Found in the logs: command buffers rejected with `kIOGPUCommandBufferCallbackErrorInnocentVictim`, one for one with iOS `gpuEvent` reports (`restart_reason 12`, « DSF Pause Timeout », unknown process, no culprit named). It is a full GPU restart by the system, not a game error. About 1.5 per minute on the iPhone Duo, about 0.04 per minute on the iPhone 17 Pro Max, always in a 3D scene, never in the menus, in battle as in exploration.
- Before the workaround, the frame whose work had been discarded was still shown: a stale or incomplete frame for about 33 ms, very likely the flicker.
- The workaround (patch 04) records the interval of each rejected command buffer and does not present a frame queued during this interval: the previous frame stays one frame longer. It cannot prevent the restart itself.
- It has never been measured or observed by eye: during the tests of the version that includes it, no restart happened. It is active for all games; `DM_NVN_VICTIM_HIDE=0` disables it.

### 7. Building and testing

- Mac: path replayed without window or sound (startup, loading, walking, menus, battle), logs compared from one version to the next.
- iPhone 17 Pro Max: app installed and driven remotely, real touches injected by XCUITest, screenshots and logs reviewed after each step.
- iPhone Duo: previous versions played on the device. With a signing profile without « Extended Virtual Addressing », the full collection stopped one second after opening (« failed to reserve … address space »); with this capability, everything worked.
- Bench in the simulator (`dm/ios/tests/duo-ffx`, patch 08): 73 tests on the last run; two fail, already known from previous sessions: `testDockingDropsTheTapLayout` and `testProductionRootRelayoutsMetalAndInputDuringWindowResizing`. The first expects the Tactile layout to disappear in TV mode (read in the test), while this game keeps it on purpose (patch 05); the cause of the second was not looked for. The bench compiles `DmGamepad.m`, `front_ios.m`, `GameMenu.swift`, `LauncherSettings.swift` and `SaveSyncReport.swift` with stubs; it does not run the game and does not check the real presentation of the menu by UIKit.
- Test saves: games from another platform converted to the Switch format (8 byte date, then the body). Their date was outside the calendar and made `ToCalendarTime` crash: this is the fix in `hle_time.c` (patch 09). They are not provided.

### 8. Known limits

- Shops, blitzball and end of the game not tried.
- On the game's Pause screen, the drawer's « État » button opens the button configuration, where buttons can be remapped. The app restores the original mapping at the next launch (4.5), not during play.
- On iPhone, the D-pad slightly overlaps the picture (title logo, left edge of the menus).
- An error « no render target could get an MTLTexture » in the log each time the sphere grid is opened, with no visible effect.
- X-2, Last Mission and the « Will » bonus are not offered in this variant.
- Controller of this version never tried on a real iPhone Duo; iPad only in the simulator.
- Targeting all allies or all enemies, entering a name, quantities in shops: buttons not checked in game.
- The game's native « Soin rapide » (Quick Heal) gesture (swipe on the touch screen) is no longer available while the full controller is shown, since a touch on the picture does nothing.

### 9. Leads

- Try the controller of this version on a real iPhone Duo, and the game on an iPad.
- Play the end of the game with the reduced image, with and without voice patches, to settle the case of `END_us.mp4`.
- Remove the old gesture layer from `hle_ffx_touch.c`, or also disable it when the full controller is not shown.
- Offer `--romfs-exclude`, `--app-title`, `DM_NRO_PATCHES` and the `hle_time.c` fix to nxnative separately, as they do not depend on the game.
- Hide « État » on the game's Pause screen, to avoid the button configuration.

## Français

**Notes techniques**

Notes de travail du portage de *FINAL FANTASY X* (cartouche Switch *FINAL FANTASY X/X-2 HD Remaster*) sur iPhone, iPhone Duo et iPad avec nxnative. Elles décrivent ce qui a été relevé dans le jeu, ce que font les patchs et comment ils ont été essayés. Sauf mention contraire, les adresses sont relatives au module FINAL FANTASY X (`ffx_phyreApp_2015.nro`) ou au `main` de la version 1.0.0 de la cartouche.

### 1. Objet et état

- Jeu : cartouche `0100B3600AE9A000`, version 1.0.0, sans mise à jour. La version eShop (`0100BC300CB48000`) a déjà un profil dans nxnative ; le profil de la cartouche en est une copie (patch 00).
- Outil : nxnative, commit `c56ec4d7e411662949a199e87d41aef6d7b64e2c`.
- Ce qui marche dans l'état décrit ici, vu sur un iPhone 17 Pro Max : démarrage direct sur FINAL FANTASY X, écran titre, chargement d'une partie, terrain, dialogues à choix, menus (Objets, État, changement de personnage), combat gagné avec cible, Relève, Défense et Overdrive de Wakka, pause sous le menu de la roue crantée, réglages de la manette. Aucune ligne `[RED]` ni plantage pendant ces essais.
- Vérifiés aussi sur un appareil réel : les vidéos du jeu avec l'image réduite, et l'Overdrive de Lulu dans un vrai combat.
- Ce qui n'a pas été vu : voir la section 8.

### 2. Le jeu, techniquement

- SDK 5.4.0, PhyreEngine (Virtuos), FMOD, API graphique NVN.
- Modules initiaux : `main`, `subsdk0` (NintendoSDK_movie) et `sdk`. Le lanceur de la collection, FINAL FANTASY X, X-2, Last Mission et les effets vivent dans 1 432 modules NRO enregistrés par des fichiers NRR. FINAL FANTASY X : `ffx_phyreApp_2015.nro` et 583 modules d'effets (`nro/magicFiles/FFX/`).
- Image des données (RomFS) de la cartouche : 28,9 Go, dont des archives VBF (magie `SRYK`) de 2 à 6,5 Go, les vidéos de FFX (5,0 Go) et de X-2 (5,0 Go), et deux vidéos du bonus « Will » (3,9 Go).
- Le jeu a un système tactile (`TouchManager`), mais seuls les menus Soin rapide et Configuration rapide s'y inscrivent. Les menus et les combats ne lisent pas l'écran tactile : d'où une manette dessinée par l'app, qui appuie sur les touches du jeu.
- Disposition japonaise des boutons : A valide, B annule.

### 3. FINAL FANTASY X seul

#### 3.1 Le saut du lanceur (`patches.py`)

`nnMain` (main+0x3eb0) garde le programme à lancer dans w21, mis à 0 (le lanceur) par `0x40cc: mov w21, wzr`. Une boucle charge le module voulu par `LoadAndRun<…>` (une copie par programme), le lance, puis lit la commande suivante dans la structure que le module renvoie. Le lanceur ne prépare rien dont FFX dépende : fenêtre, appareil NVN, allocateur et sauvegarde appartiennent à `main`, et chaque module crée son propre système FMOD.

Deux mots de 4 octets suffisent, appliqués par `patch_nso.py` avant la réécriture (octets d'origine vérifiés) :

- `0x40cc` : `f5031f2a` devient `35008052` (`mov w21, #1`) : FINAL FANTASY X d'abord ;
- `0x4124` : `ab000094` devient `c3010094` (`bl 0x4830` au lieu de `bl 0x43d0`) : la réinitialisation en jeu (L+R+ZL+ZR+−++), qui renvoie 0, relance FFX au lieu du lanceur.

Sur Mac, le premier logo de FFX arrive vers 3,5 à 4 s après le lancement, contre environ 20 s avec le lanceur.

Effet de bord : `patch_nso.py` charge le `patches.py` du profil pour toute construction de ce jeu. Tant qu'il est là, la collection complète démarre elle aussi sur FFX.

`hle_ffx_touch.c` contient en plus un fil qui choisit FFX dans la liste du lanceur si celui-ci apparaît (antérieur à `patches.py`). Avec `patches.py`, le lanceur n'apparaît pas et ce fil s'arrête seul au bout de trois minutes. Sans `patches.py`, il choisirait FFX à la place du joueur, sauf avec `DM_FFX_LAUNCHER=1`.

#### 3.2 L'image réduite (`--romfs-exclude`)

- Seuls des fichiers entiers sont retirés de l'image ; aucune archive VBF n'est réécrite.
- Retirés : le lanceur (son module et `metamenu.vbf`), X-2 et Last Mission (`FFX2_Data.vbf`, vidéos, 845 modules), le bonus « Will » (son module et ses deux vidéos), `END_us.mp4`, les polices coréennes et chinoises du menu pause.
- Gardés : `FFX_Data.vbf`, les vidéos de FFX, `Common_Data.vbf` entier (2,2 Go, en partie partagé avec X-2, impossible à découper sans le réécrire), le reste du menu pause, et `copyright_FFX.raw` et `copyright_launcher.raw` (`main` les ouvre lui-même ; un échec d'ouverture déclenche une assertion).
- La liste a été dressée à partir des fichiers réellement lus pendant des parties sur Mac (journal `DM_FSLOG`, outils de `outils/romfs/`) et de la lecture du code.
- Chiffres mesurés : image de 11 647 726 405 octets (1 308 fichiers) ; 584 modules NRO dans la table de l'app au lieu de 1 432 ; exécutable de l'app de 1,31 Go au lieu de 2,58 Go ; app installée de 1,60 Go ; IPA de 291 Mo.
- L'identité de l'image (`romfs.id`) change : l'app construite avec `--romfs-exclude ffx` n'accepte que l'image réduite.

#### 3.3 Le cas de `END_us.mp4`

La liste des vidéos que lit FFX dépend de la « master version » de `LocalizationManager`, tirée de la langue du système. La version essayée était construite avec des patchs IPS tiers (voix japonaises) qui échangent ces listes : en français, FFX lit alors la liste japonaise, qui nomme `END_asia.mp4` et jamais `END_us.mp4`. Ce dernier (1,04 Go) a donc été retiré.

Sans ces patchs, ou avec `DM_LANG=ja`, la liste lue pourrait nommer `END_us.mp4` à la fin du jeu. Ce n'est pas vérifié. Dans le doute, retirer la ligne `END_us.mp4` de `romfs_exclude_ffx.tsv`. La fin du jeu n'a été vue dans aucune configuration.

### 4. La manette et son interface avec l'hôte

#### 4.1 Principe

L'app dessine une manette complète (disposition « Tactile » du menu de la roue, celle par défaut pour ce jeu). L'hôte (`hle_ffx_touch.c`) lit l'état du jeu en mémoire et dit à l'app ce que le jeu montre ; l'app affiche les touches qui ont un sens à ce moment, et l'hôte les transmet au jeu comme une manette de joueur 1 (`dm_script_state2` de `hle_hid.c`, combinée avec une manette physique éventuelle). Le jeu fait lui-même tout changement : rien n'est écrit dans sa mémoire, sauf l'interrupteur des combats aléatoires (4.6).

Tant que la manette complète est affichée, un toucher sur l'image ne fait rien.

#### 4.2 Ce que montre le jeu (`dm_ffx_context`)

- -1 : pas cette collection ; 0 : un programme que la couche ne connaît pas (lanceur, X-2) ; 1 : terrain ; 2 : menu ; 3 : combat.
- Combat : `btl+0x10 == 1` (statut du combat). Menu : un drapeau de menu, ou un écran « CloudUI » de la remasterisation (charger, sauvegarder). Ensuite, tout écran qui dessine la main pointée depuis moins d'une seconde compte comme un menu : écran titre, fenêtres de choix des dialogues.
- La main pointée est dessinée par trois fonctions seulement (`TkMn2DrawCrossCursor`, `TkMn2DrawCrossCmdCursor`, `TkMn2DrawStatiCursor`), toujours appelées par la PLT du module. `loader.c` passe leurs cases de saut à `dm_ffx_slot`, qui les fait pointer vers une petite cale (registres x16 et x17 seulement, sans pile) : elle note les arguments dans un anneau, puis appelle la fonction du jeu.
- Quelques écrans dessinent leur curseur autrement (liste des sauvegardes, sphérier, aide). Leur état est une donnée statique sans symbole ; chaque adresse est vérifiée une fois contre la paire `adrp` d'une fonction exportée qui l'utilise. Si la vérification échoue, l'écran est laissé tel quel.

#### 4.3 Les touches selon le contexte

| Contexte | Pouce gauche | Pouce droit | Plaques | Tiroir « ••• » |
|---|---|---|---|---|
| Terrain | stick flottant (là où le pouce se pose, dans les 45 % de gauche) | « Action » (A) | Pause, Menu, Retour | Aide, Passer, Marcher (interrupteur qui garde B appuyé) |
| Menu | croix | « Valider » (A) | Pause, Retour (Perso ◀ ▶ si la place le permet) | Perso ◀, Perso ▶, Page ▲, Page ▼, Aide, État |
| Combat | croix | « Valider » (A) | Pause, Relève, Défense, Retour | CTB, Page ▲, Page ▼, Aide, Passer |
| Programme inconnu | croix | « Valider » (A) | Pause, Menu, Retour | L, R, ZL, ZR, Y, − |

Les noms viennent des textes officiels du jeu en français (liste des fonctions de la manette du portage HD). Une plaque garde sa touche appuyée tant que le doigt reste dessus. Sur la croix, un doigt peut glisser d'une flèche à l'autre.

Ces noms français servent quand le jeu est construit en français (`-l fr`, ou français choisi dans les réglages de l'app). Dans toute autre langue, le patch 06 affiche des noms anglais à la place, par une seule fonction, `dm_lang_french()` (le choix de `DmText` de la section 5) : Back, Help, Walk, Char (Perso), Status, Switch (Relève), Confirm, Rotate (Overdrive de Lulu), More keys, et dans le menu de la roue « Touch controls » (Button size : Normal, Small, Large ; Button opacity ; On-screen controls : Shown, Hidden) et « Boosters » (Random encounters). Depuis le patch 11, la plaque X du combat s'appelle Passer en français et Defend en anglais, la touche Y du tiroir Sauter et Skip, et le Booster « Overdrive auto » devient « Auto Overdrive ». Action, Menu, Pause, Page, CTB, Stick et les lettres des touches sont les mêmes dans les deux langues. Les noms anglais n'ont pas été vérifiés sur les textes anglais du jeu.

Placement : la croix et Valider à 54 % de la hauteur de l'image, sur les côtés, déplacés le moins possible pour éviter les plaques, la roue, l'encoche de la caméra et les fenêtres du jeu (liste des commandes de combat, ligne d'aide, panneau de l'équipe, ordre des tours). Taille des touches réglée sur une unité qui dépend de l'écran, avec des cibles d'au moins 44 points. Sur iPad, les touches restent dans la bande sous l'image, aux coins bas.

Réglages dans le menu de la roue : taille (Normale, Petite, Grande), opacité (100, 70, 45, 25 %), manette affichée ou masquée. Un appui long sur la roue masque ou affiche la manette. Une manette physique branchée fait disparaître la manette tactile. Une petite lune près de la roue rappelle que les combats aléatoires sont coupés.

#### 4.4 Les Overdrive

Les fenêtres de saisie partagent un bloc statique du module, retrouvé par l'ancre de `TOBtlGetTidusLimitWindowStatus`. Pendant une saisie, une commande propre s'affiche par dessus l'image :

- Tidus (Escrime) et Wakka (Jackpot) : un bouton A jaune, appuyé à l'instant où le doigt se pose (la zone gagnante de Tidus ne dure que deux images).
- Auron (Arcanes) : une rangée des touches que la combinaison demande, dans un ordre fixe ; le joueur suit l'ordre affiché par le jeu.
- Lulu (Subjuguer) : un stick pour le pouce droit. Il agit sur les deux sticks, car on n'a pas vu lequel le jeu lit à ce moment.

L'Overdrive de Wakka a été joué sur l'iPhone ; celui de Lulu a été validé dans un vrai combat sur un appareil réel.

#### 4.5 La remise des touches par défaut

Le jeu garde l'affectation de ses touches dans `save:/GameSettings` (ligne `ffxKeyBinding=` suivie de 81 nombres) ; son écran Pause permet de la changer. Les nombres 19 à 23 portent les cinq boutons principaux (`12,13,11,14,15` par défaut). Sur l'appareil d'essai, Valider et Annuler s'étaient retrouvés échangés par des touchers involontaires dans cet écran : toutes les validations de l'app devenaient des annulations. `dm_ffx_settings`, appelée par `hle_fs.c` au montage de la sauvegarde, remet ces cinq nombres par défaut avant que le jeu lise le fichier. Le reste du fichier n'est pas touché ; un format inattendu le laisse tel quel.

#### 4.6 Les combats aléatoires

L'interrupteur « Rencontres aléatoires » (section « Boosters ») bascule `EnableBattle`, que seul `MsBattleEncountExe` lit. Le niveau de rencontres de la version PC (`g_encounter_level`) n'a pas été retenu : l'écrire à 0 plantait le jeu sur Mac, en voulant afficher une icône que la version Switch n'a pas. Vitesse et combat automatique passent par la même icône : non essayés.

#### 4.7 Commande de test

`DM_CTL` reçoit une commande `drag <x0> <y0> <x1> <y1> <secondes>` (un doigt posé, déplacé, tenu puis levé), utile sur Mac pour essayer les gestes.

#### 4.8 L'ancienne couche abandonnée

Avant la manette complète, la couche de `hle_ffx_touch.c` transformait les gestes sur l'image en commandes : glisser pour le stick, toucher pour A, toucher une ligne d'une liste de combat ou un combattant pour le choisir, toucher une ligne d'un menu pour y amener la main puis valider, zones au bord de l'image pour Menu, Retour, Relève et Pause. Après essai sur les appareils, une manette complète, avec toutes les touches nommées, a été préférée. Cette couche n'est pas une fonction proposée.

Elle est restée dans le fichier pour que l'arbre corresponde à la version essayée. La manette complète la coupe (`dm_ffx_front_buttons(2)`) tant qu'elle est affichée. D'après le code, l'hôte y retombe sinon : disposition 2D ou 3D choisie dans le menu de la roue, ou manette physique branchée. Ce cas n'a pas été essayé. `DM_FFX_TOUCH=0` coupe tout `hle_ffx_touch.c`, y compris ce dont la manette complète a besoin.

### 5. Menu de la roue, français, pause

- Français : une table `DmText` (texte anglais exact vers sa traduction) dans `LauncherSettings.swift`, choisie par la langue du jeu (`DM_LANG`). Les textes sans traduction restent en anglais. Tailles et dates suivent la même langue. Les dialogues des sauvegardes iCloud ont des phrases françaises construites à part (accord « cet iPhone », « ce Mac »).
- Pause : à l'ouverture du menu, l'horloge du jeu est gelée par une raison à elle (5, ajoutée à `GFZ_WAIT_MASK` dans `hle_os.c`) : les fils du jeu qui lisent l'horloge attendent, comme en arrière-plan. Le son est suspendu par le même niveau que l'arrière-plan et les interruptions. L'image reste celle d'avant. C'est un niveau, pas un compteur : une double ouverture ou une fermeture sans ouverture ne change rien.
- Sur l'iPhone : 12 ouvertures et 12 fermetures strictement alternées, image identique tant que le menu est ouvert, le jeu repart ensuite normalement. Le passage en arrière-plan pendant le menu n'a pas été essayé, et le son n'a pas été écouté.
- Sur un écran de type menu (le titre), pendant que le menu est ouvert, la manette repasse aux touches du terrain : le jeu figé ne dessine plus sa main. Tout revient à la fermeture.
- Une rotation choisie dans le menu tourne l'interface, mais l'image du jeu ne se redessine qu'à la reprise.

### 6. Redémarrages du GPU et parade

- Symptôme : de brefs clignotements, d'abord vus en combat sur l'iPhone Duo.
- Relevé dans les journaux : des command buffers rejetés avec `kIOGPUCommandBufferCallbackErrorInnocentVictim`, un pour un avec des rapports `gpuEvent` d'iOS (`restart_reason 12`, « DSF Pause Timeout », processus inconnu, aucun coupable désigné). C'est un redémarrage complet du GPU par le système, pas une erreur du jeu. Environ 1,5 par minute sur l'iPhone Duo, environ 0,04 par minute sur l'iPhone 17 Pro Max, toujours en scène 3D, jamais dans les menus, en combat comme en exploration.
- Avant la parade, l'image dont le travail avait été jeté était quand même affichée : une image périmée ou incomplète pendant environ 33 ms, très probablement le clignotement.
- La parade (patch 04) note l'intervalle de chaque command buffer rejeté et ne présente pas une image mise en file pendant cet intervalle : l'image d'avant reste une image de plus. Elle ne peut pas empêcher le redémarrage lui-même.
- Elle n'a jamais été mesurée ni observée à l'œil : pendant les essais de la version qui l'embarque, aucun redémarrage n'a eu lieu. Elle est active pour tous les jeux ; `DM_NVN_VICTIM_HIDE=0` la coupe.

### 7. Construction et essais

- Mac : parcours rejoué sans fenêtre ni son (démarrage, chargement, marche, menus, combat), journaux comparés d'une version à l'autre.
- iPhone 17 Pro Max : app installée et pilotée à distance, vrais touchers injectés par XCUITest, captures et journaux relus après chaque étape.
- iPhone Duo : versions précédentes jouées sur l'appareil. Avec un profil de signature sans « Extended Virtual Addressing », la collection complète s'arrêtait une seconde après l'ouverture (« failed to reserve … address space ») ; avec cette capacité, tout fonctionnait.
- Banc au simulateur (`dm/ios/tests/duo-ffx`, patch 08) : 73 tests lors du dernier passage ; deux échouent, déjà connus des séances précédentes : `testDockingDropsTheTapLayout` et `testProductionRootRelayoutsMetalAndInputDuringWindowResizing`. Le premier attend que la disposition Tactile disparaisse en mode TV (lu dans le test), alors que ce jeu la garde volontairement (patch 05) ; la cause du second n'a pas été cherchée. Le banc compile `DmGamepad.m`, `front_ios.m`, `GameMenu.swift`, `LauncherSettings.swift` et `SaveSyncReport.swift` avec des bouchons ; il ne fait pas tourner le jeu et ne vérifie pas la présentation réelle du menu par UIKit.
- Sauvegardes de test : parties venues d'une autre plateforme et converties au format Switch (date de 8 octets, puis le corps). Leur date sortait du calendrier et faisait planter `ToCalendarTime` : c'est le correctif de `hle_time.c` (patch 09). Elles ne sont pas fournies.

### 8. Limites connues

- Boutiques, blitzball et fin du jeu non essayés.
- Sur l'écran Pause du jeu, la touche « État » du tiroir ouvre la configuration des touches, où l'on peut réaffecter les boutons. L'app remet l'affectation d'origine au lancement suivant (4.5), pas pendant la partie.
- Sur iPhone, la croix déborde un peu sur l'image (logo du titre, bord gauche des menus).
- Une erreur « no render target could get an MTLTexture » au journal à chaque ouverture du sphérier, sans effet visible.
- X-2, Last Mission et le bonus « Will » ne sont pas proposés dans cette variante.
- Manette de cette version jamais essayée sur un iPhone Duo réel ; iPad seulement au simulateur.
- Viser tous les alliés ou tous les ennemis, la saisie d'un nom, les quantités en boutique : touches non relevées en jeu.
- Le geste natif « Soin rapide » du jeu (glisser sur l'écran tactile) n'est plus accessible tant que la manette complète est affichée, puisqu'un toucher sur l'image ne fait rien.

### 9. Pistes

- Essayer la manette de cette version sur un iPhone Duo réel, et le jeu sur un iPad.
- Jouer la fin du jeu avec l'image réduite, avec et sans patchs de voix, pour trancher le cas de `END_us.mp4`.
- Retirer l'ancienne couche de gestes de `hle_ffx_touch.c`, ou la couper aussi quand la manette complète n'est pas affichée.
- Proposer `--romfs-exclude`, `--app-title`, `DM_NRO_PATCHES` et le correctif de `hle_time.c` à nxnative séparément, car ils ne dépendent pas du jeu.
- Cacher « État » sur l'écran Pause du jeu, pour éviter la configuration des touches.
