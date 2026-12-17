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
- Sa VRAIE voix, nettoyée des ratés, avec une musique de fond douce. Jamais de clone de voix (ElevenLabs ou autre).
- Garder l'ordre exact de la vidéo d'origine et utiliser les vrais rushs de chaque carte. Ne pas inventer de scènes.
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
- App « Collectina Post » (dossier `crosspost/`) : publication en un clic TikTok / Insta / YouTube
  directement par les API officielles (plus d'Upload-Post). En ligne : https://collectina-post.vercel.app
  (projet Vercel collectina-post, équipe bebd, Blob relié, TOKEN_SECRET et APP_URL créés).
  Accès sans mot de passe : lien personnel `?cle=…` (clé = APP_PASSWORD sur Vercel, à ne jamais écrire ici).
  Branchement des comptes : `crosspost/GUIDE.md` (codes développeur de chaque réseau).
  Tant que TikTok et Google n'ont pas audité l'app, les vidéos TikTok et YouTube partent en privé.
- À faire : valider la version finale, écrire les légendes, publier sur les 3 réseaux.

## Outils (dossier `outils/`)
- `montage_golden_museum.py` : rendu complet (Python + PIL + ffmpeg). Les chemins des rushs pointent vers
  les fichiers envoyés dans la session du 15/12 : à adapter.
- `voix_fluide.py` : recolle les bonnes prises de voix avec fondus, bruit de fond et tempo +7 %.
- `transcrire.py` : transcription mot par mot (faster-whisper) pour les sous-titres.
- Polices : Fredoka et Luckiest Guy (paquets npm @fontsource).
