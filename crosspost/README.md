# Collectina Post

Publie une vidéo verticale sur TikTok, Instagram Reels et YouTube Shorts en un clic, directement
avec les API officielles (sans service tiers). Rien ne part sans « Je valide ✅ » puis une confirmation.

Guide de branchement des comptes : [GUIDE.md](GUIDE.md).

## Fonctionnement
- Le navigateur envoie la vidéo directement dans Vercel Blob (`api/upload.ts`).
- Onglet Comptes : connexion OAuth à chaque réseau (`api/connect.ts`, `api/callback/*`).
  Les jetons sont chiffrés (AES-256-GCM, clé `TOKEN_SECRET`) avant d'être rangés dans Blob.
- `api/publish.ts` publie sur un réseau ; `api/status.ts` suit Instagram et TikTok ;
  `api/cleanup.ts` supprime la vidéo temporaire quand tout est publié.
- Code de chaque réseau : `api/_platforms.ts`. Historique : localStorage du navigateur.

## Variables d'environnement (Vercel)
- `APP_PASSWORD` : mot de passe de l'app.
- `TOKEN_SECRET` : clé de chiffrement des connexions (déjà créée).
- `APP_URL` : https://collectina-post.vercel.app (déjà créée).
- `BLOB_READ_WRITE_TOKEN` : stockage Blob relié (déjà fait).
- `META_APP_ID`, `META_APP_SECRET`, `META_CONFIG_ID` (Instagram, connexion unifiée)
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
- `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`, et `TIKTOK_AUDITED=true` après l'audit TikTok.

## Développement
npm install && npm run build
