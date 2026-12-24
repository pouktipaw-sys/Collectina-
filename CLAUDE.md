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
- Voix : sa vraie voix nettoyée, ou sa voix IA (clone ElevenLabs « morjinho swag », sans tags happy/excited) quand elle le demande.
  Peu de paroles, plutôt du motion design travaillé. Musique de fond douce.
- Garder l'ordre exact de la vidéo d'origine et utiliser les vrais rushs de chaque carte. Ne pas inventer de scènes.
- PAS de cadre néon (elle trouve ça moche).
- Éléments maison (vidéo de référence collectina-HD-leger.mp4) : sous-titres mot par mot
  avec mots clés en rose, stickers en biais, pastille de note, bandeau nom de carte, transition spirale
  violette avec lettres qui rebondissent, carte « bulletin » de fin, « abonne-toi ».

## Où on en est
- Collectina Full HD vertical 60 i/s finie : collectina-HD2.mp4 (Téléchargements) + collectina-HD2-leger.mp4.
- Version Nymphali finie : nymphali-final-leger.mp4 (« 30 ANS » corrigé, fin sur « abonne-toi »).
- Montage « retour gradation Nymphali » terminé : nymphali-retour-SFG-leger.mp4.
- Miniatures TikTok v1 à v4, scripts de voix off, voix (1-ultimo, 2-morjiane A/B, 4-morji).
- Session cloud du 15/12 : montage « Golden Museum » (vote entre 3 Nymphali) dans
  `montage/collectina_golden_museum.mp4` (55 s, voix nettoyée, bêtisier). Pas encore de musique de fond.
- App « crossloader » (dossier `crosspost/`, ex-Collectina Post) : service ouvert à tous pour publier en un clic
  sur TikTok / Insta / YouTube via les API officielles. Comptes e-mail + mot de passe, lien de connexion
  rapide, look neutre (indigo). En ligne : https://crossloader.online (projet Vercel collectina-post,
  équipe bebd). Configuration des réseaux (une seule fois) : `crosspost/GUIDE.md`.
  Pour d'autres utilisateurs : il faut l'App Review Meta, la vérification Google et l'audit TikTok.
  TikTok : app validée le 23/12 (clé de production en place sur Vercel). Audit Direct Post demandé ; tant qu'il
  n'est pas accepté, les posts restent « Moi uniquement » (compte privé). Après l'audit : TIKTOK_AUDITED=true.
  Envois programmés (24/12) : /api/schedule + /api/cron (réveil cron-job.org toutes les 5 min, clé CRON_SECRET sur Vercel).
  Stats admin (ADMIN_EMAILS) dans l'onglet Comptes ; visiteurs : Vercel Analytics. Interface FR / EN.
- Session du 21/12 : « Devine la carte » (6 cartes gradées SFG, 3 indices, flou qui se lève), DA « carnet de collection »
  (papier crème, encre noire, accent orange, pas de néon : elle trouve le néon rose moche). Script `outils/montage_devine.py`,
  aperçu `montage/devine/apercu_devine.mp4`.
  v2 « pop motion » inspirée d'une pub Pinterest (fond couleur par carte, dessins blancs au trait, coulée de couleur) :
  `outils/montage_devine_v2.py`, aperçu `montage/devine/apercu_devine_v2.mp4`. Cartes découpées d'une photo de groupe : photos individuelles à demander pour la HD.
- À faire : valider la version finale, écrire les légendes, publier sur les 3 réseaux.

## Outils (dossier `outils/`)
- `montage_golden_museum.py` : rendu complet (Python + PIL + ffmpeg). Les chemins des rushs pointent vers
  les fichiers envoyés dans la session du 15/12 : à adapter.
- `voix_fluide.py` : recolle les bonnes prises de voix avec fondus, bruit de fond et tempo +7 %.
- `transcrire.py` : transcription mot par mot (faster-whisper) pour les sous-titres.
- Polices : Fredoka et Luckiest Guy (paquets npm @fontsource).
