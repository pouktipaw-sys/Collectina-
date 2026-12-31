# Projet Collectina — récap pour reprise

Objectif : monter des vidéos courtes (cartes Pokémon, ex. Nymphali) pour Insta, TikTok et Shorts.
Rien n'est publié sans la validation de l'utilisatrice.

## Matériel
- Pas de Mac. Vidéos sur le téléphone, transférées par câble vers le PC Windows (DESKTOP-EJIBMPL).
- Outil de montage Kenzo : `C:\Users\Vega\Downloads\kenzo-monteur` (PC Windows, pas accessible depuis une session cloud).
- Disque C: presque plein : travailler dans `D:\collectina-hf`.
- Gros plans des cartes (IMG_1558 à 1563) : sur l'autre PC « Displayz » (Bureau > morji video).
- Compte Higgsfield payant.
- Le rendu HD est lent : toujours faire d'abord un aperçu basse qualité (`--preview` dans le script).
- Depuis une session cloud : les fichiers doivent être glissés dans le chat. Le connecteur Google Drive
  refuse les fichiers de plus de 10 Mo.

## Style (DA)
- Rose et cute, montage très dynamique et pro.
- S'inspirer sans jamais copier un modèle.
- Pas de zooms moches, pas d'effet derrière les cartes (pas de nom géant derrière) : rester simple.
- Sa VRAIE voix, nettoyée des ratés, avec une musique de fond douce.
- **Ses vocaux (règle du 31/12)** : quand elle répète une phrase (bug, reprise), prendre TOUJOURS la DERNIÈRE prise ; couper net sans jamais couper un mot ; garder seulement le pertinent ; s'il manque des réactions sur les cartes, les reprendre d'un ancien vocal de la même vidéo. Jamais de clone de voix (ElevenLabs ou autre).
- Garder l'ordre exact de la vidéo d'origine et utiliser les vrais rushs de chaque carte. Ne pas inventer de scènes.
- **Jamais deux fois la même carte** (règle du 23/12) : chaque jeu ou vidéo utilise des cartes jamais montrées dans une vidéo précédente,
  et uniquement des cartes **gradées** (slabs). Ses photos arrivent dans le chat. Déjà utilisées : Grodoudou, Groudon, Psykokwak, Goupix,
  Xerneas, Givrali VMAX (Devine la carte, et les aperçus de jeux du 23/12) ; Forgerette, Mélofée, Métalosse, Nymphali (Golden Museum) ;
  les cartes du déballage ASMR (dont Wailord, Manaphy, Karaclée) ; les 12 slabs de Trouve l'intrus v2 (Mewtwo EX CN, Électhor ex, Mew FR, Méga-Amphinobi, Givrali VSTAR, Nymphali ex, Méga-Gardevoir, Mew ex CN, Méga-Dracolosse, Zekrom de N, Méga-Dracaufeu X, Magicarpe chromatique) ; Victini, Mewtwo ex 30th, Flambino (retour SFG n°3 du 24/12) ; Oratoria, Évoli SVP173, Brindibou, Marisson (déballage ASMR n°2 du 24/12) ; Magicarpe Triplet Beat, Tiplouf (jeu de mémoire du 24/12, qui RE-montre Karaclée, Groudon, Xerneas, Goupix : ses rushs) ; Lakmécygne, Dragmara, Magirêve (déballage ASMR n°3 du 28/12) ; Pyroli obscur 1997, Créfollet, Clamiral (test d'intuition du 30/12, qui RE-montre Dragmara, Méga-Gardevoir, Zekrom de N, Flambino avec son accord). Tenir cette liste à jour.
- Éléments maison (vidéo de référence collectina-HD-leger.mp4) : cadre néon rose, sous-titres mot par mot
  avec mots clés en rose, stickers en biais, pastille de note, bandeau nom de carte, transition spirale
  violette avec lettres qui rebondissent, carte « bulletin » de fin, « abonne-toi ».

## Où on en est
- Collectina Full HD vertical 60 i/s finie : collectina-HD2.mp4 (Téléchargements) + collectina-HD2-leger.mp4.
- Version Nymphali finie : nymphali-final-leger.mp4 (« 30 ANS » corrigé, fin sur « abonne-toi »).
- Montage « retour gradation Nymphali » terminé : nymphali-retour-SFG-leger.mp4.
- Miniatures TikTok v1 à v4, scripts de voix off, voix (1-ultimo, 2-morjiane A/B, 4-morji).
- Session cloud du 15/12 : montage « Golden Museum » (vote entre 3 Nymphali) dans
  `montage/collectina_golden_museum.mp4` (55 s, voix nettoyée, bêtisier). Pas encore de musique de fond.
- Session cloud du 22/12 : vidéo 3 « déballage ASMR » VALIDÉE (v8) : `montage/collectina_asmr_deballage_HD.mp4` (1080x1920, 22 s).
  Plan : `outils/plans/asmr_deballage.py` (hook 5 cartes, coupes courtes, DA rose, son des rushs adouci, lumière tamisée,
  jamais la carte retournée). IMG_1786 renvoyé en 1080x1920 (9 morceaux 1222_23-1 à 9, recollés) : HD nette refaite le 22/12.
  Miniature ASMR VALIDÉE : `montage/miniature_asmr_deballage.jpg` (script `outils/mini_asmr.py`). Légende proposée dans le chat du 22/12.
  Vidéo 1 (Golden Museum s2) : validée, HD pas encore rendue.
  Vidéo 2 « Devine la carte » v4 (`outils/montage_devine_v4.py`, aperçu `montage/devine/apercu_devine_v4.mp4`) : ses photos nettes
  (`montage/devine/cartes/`), tic-tac de chrono ; à SA demande : intro voix IA « morjinho swag », noms voix IA « Collectina ».
  En attente de son avis (elle trouvait l'intro hachée : corrigé).
- Session du 23/12 : jeux (`outils/jeux_commun.py`, `jeu_*.py`, `defis_devine.py` au style Devine la carte ; aperçus dans `montage/jeux/`).
  Ils utilisent encore les 6 cartes de Devine la carte : à refaire avec ses nouvelles photos de slabs. Textes de voix : `montage/jeux/textes_voix_jeux.md`.
- Session du 24/12 : retour de colis SFG n°3 (Victini 9.5, Mewtwo ex 9.5, Flambino 10), plan `outils/plans/retour_sfg_3.py`,
  aperçu `montage/retour_sfg_3_apercu.mp4` (62 s, sa vraie voix). Rush « 1224 (1).mp4 » (250 Mo, non commité). En attente de son avis.
- Session du 24/12 (suite) : déballage ASMR n°2 (Oratoria 9.5, Évoli 9.5, Brindibou 9.5, Marisson 9), plan `outils/plans/asmr_deballage_2.py`,
  aperçu `montage/asmr_deballage_2_apercu.mp4` (21 s, fin assombrie) + VIDÉO 2 version longue `plans/asmr_deballage_2_long.py` → `montage/asmr_deballage_2_long_apercu.mp4` (66 s). Rushs « 1224 (2)(1)-1/-2.mp4 » filmés à l'envers (retournés), IMG_1833 (4K).
  Ronflement grave du PC coupé (passe-haut 300 Hz + débruitage). En attente de son avis.
- Session du 24/12 (suite) : JEU DE MÉMOIRE filmé par elle (6 slabs, 5 s pour retenir, révélations), sa vraie voix, plan `outils/plans/jeu_memoire.py`,
  aperçu `montage/jeu_memoire_apercu.mp4` (65 s) : elle l'a trouvé « guez », demande un MOTION DESIGN plus rapide →
  `outils/jeu_memoire_motion.py` → `montage/jeu_memoire_motion_apercu.mp4` (55 s, slabs animés découpés de sa grille 4K). v2 sans « Salut toi… », v3 SANS SA VOIX (texte à l'écran + musique ; MEMO_VOIX=1 pour la remettre). Rushs IMG_1841/1842.MOV (4K) + « 1224 (3)(1)-1/-2.mp4 ».
  28/12 : voix IA Collectina demandée mais 4 crédits ElevenLabs (recharge ~13/01) ; elle veut le MÊME motion design que Devine la carte →
  `outils/jeu_memoire_devine.py` → `montage/jeu_memoire_devine_apercu.mp4` (35 s, sans voix ; polices/cartes Devine dans scratchpad/dvs). VALIDÉ (« c'est bon »). HD rendue : `montage/jeu_memoire_devine.mp4` (version SANS voix, choisie le 28/12 : elle n'aime pas sa voix).
  Test avec SA voix : `MEMO_VOIX=1` → `montage/jeu_memoire_devine_voix_apercu.mp4` (51 s, minutage calé sur ses phrases). Le DÉBUT (intro, « Retiens-les bien », « À toi de jouer », 1re question) vient de son nouvel enregistrement `montage/jeu_memoire/voix_debut.m4a` ; le reste garde sa voix des rushs : elle n'aime pas.
  HD sans voix : « horrible », mais « le début de mon audio était passable » → `MEMO_VOIX=debut` : SEULEMENT son nouvel enregistrement du début, le reste sans voix → `montage/jeu_memoire_devine_debutvoix_apercu.mp4` (37 s) ; puis « Retiens-les bien » enlevé à sa demande (36,6 s) ; puis « Celle-là, c'était qui ? » enlevé aussi (36,4 s) → HD `montage/jeu_memoire_devine_debutvoix.mp4`.
- Session du 28/12 : déballage ASMR n°3, colis SFG (Lakmécygne 9.5, Dragmara 9, Magirêve 9.5), rushs « 1228-1 à 9.mp4 » (presque muets :
  petits bruits remontés), plan `outils/plans/asmr_deballage_3.py` → `montage/asmr_deballage_3_apercu.mp4`.
  v2 à sa demande : SANS musique, « full ASMR » : oiseaux + brise synthétisés (`outils/oiseaux.py`), ralenti 0,65 (`SPEED` du moteur), plans longs, pas de flash (32 s) : ralenti « dégueulasse ».
  v3 : vitesse normale, « mouvements longs » = 7 longs plans sans cuts rapides (40 s), oiseaux sans musique.
  v4 : oiseaux synthétisés « dégueulasses » → VRAI chœur d'oiseaux (domaine public, archive.org aporee_49854_56860) `montage/asmr_deballage_3/oiseaux_rusava.wav` + réduction de bruit forte sur les bruits des rushs.
  v5 : « bruits de nature » : rivière + oiseaux (domaine public, archive.org aporee_65630_75798) mélangée au chœur → `montage/asmr_deballage_3/nature.wav`. En attente de son avis.
- Session du 30/12 : TEST D'INTUITION, vocaux 53-59 nettoyés (`montage/test_intuition/voix_*.wav`), rushs IMG_1877-1884,
  plan `outils/plans/test_intuition.py` → `montage/test_intuition_apercu.mp4`. v2 à sa demande : MI-montage Collectina (rushs) MI-motion design des jeux (intro, questions, 3-2-1, fin au style Devine ; slabs découpés dans `montage/test_intuition/slabs/`), 60 s. En attente de son avis.
- Session du 31/12 : OPENING DYNAMIQUE de 3 boosters japonais MEGA (rushs IMG_1889-1891, son des rushs coupé : une autre voix la guide),
  plan `outils/plans/opening_mega.py` → `montage/opening_mega_apercu.mp4`. Extension « Aura Seeker » (ハドウシーカー, M7). Musique ElevenLabs « dégueu » → 4 musiques CC0 proposées (`montage/musiques/`, pas encore choisie : « Sweet You » en attendant). Texte à dire `montage/opening_mega/a_dire.md` ; v2 avec SA voix (vocal 62 nettoyé, sous-titres mot par mot), 54 s ; v3 sans ses ratés ; v4 FLUIDE (37 s) : plus de plan répété ni d'autres mains, puis v5 avec SA voix des vocaux 63-64 (dernières prises) + « bof », « allez » et la fin du vocal 62 : `montage/opening_mega/voix_v4.wav` (+ .json), 42 s ; v6 : « tu cut trop » → 1 plan de ~2 s par carte, ratés enlevés, réactions carte par carte à enregistrer (`a_dire.md`, `CARTES_VOIX` dans le plan), 54 s. ; v7 : une réaction d'elle sur CHAQUE carte (prises dans ses vocaux 62-64), dernière carte vue en entier, fin qui continue sur le rush IMG_1889 (plus d'image figée), 54 s. ; v8 : « une carte = une réaction », chaque réaction démarre pile à l'arrivée de sa carte (plans recalés sur les vrais changements de carte), holo raccourci à « Ah, un holo, pas mal », 53 s. En attente.
  Test d'intuition v3 : SES questions (1997, Mesprit, une ex, notée 10) ; vocal « Laquelle est Mesprit ? » pas encore reçu.
- À faire : valider la version finale, écrire les légendes, publier sur les 3 réseaux.

## Agent monteur
- Agent `monteur-collectina` (`.claude/agents/monteur-collectina.md`) : DA, règles et méthode. L'utiliser pour tout montage.
- Moteur : `outils/collectina/` (style, audio, rendu, montage). Une vidéo = un plan dans `outils/plans/`.
- Transition maison : la « bulle » (d'après la vidéo retour gradation SFG), `style.bubble_transition`.
- Voix clonée « POUK vraie voix » (ElevenLabs) : seulement si l'utilisatrice la demande.

## Outils (dossier `outils/`)
- `montage_golden_museum.py` : rendu complet (Python + PIL + ffmpeg). Les chemins des rushs pointent vers
  les fichiers envoyés dans la session du 15/12 : à adapter.
- `voix_fluide.py` : recolle les bonnes prises de voix avec fondus, bruit de fond et tempo +7 %.
- `transcrire.py` : transcription mot par mot (faster-whisper) pour les sous-titres.
- Polices : Fredoka et Luckiest Guy (paquets npm @fontsource).
