# Collectina Post

Publie une vidéo verticale sur TikTok, Instagram Reels et YouTube Shorts en un clic, via Upload-Post.
Rien ne part sans le bouton « Je valide ✅ » puis une confirmation.

## Fonctionnement
- Le navigateur envoie la vidéo directement dans Vercel Blob (`api/upload.ts`).
- `api/publish.ts` transmet le lien de la vidéo et les légendes à Upload-Post (la clé reste sur le serveur).
- `api/status.ts` suit l'avancement ; la vidéo temporaire est supprimée quand tout est publié.
- L'historique est gardé dans le navigateur (localStorage).

## Variables d'environnement (Vercel → Settings → Environment Variables)
- `APP_PASSWORD` : mot de passe pour ouvrir l'app.
- `UPLOAD_POST_API_KEY` : clé API Upload-Post.
- `UPLOAD_POST_USER` : nom du profil Upload-Post où sont connectés TikTok, Instagram et YouTube.
- `BLOB_READ_WRITE_TOKEN` : ajouté automatiquement en reliant un stockage Blob au projet.

## Développement
npm install && npm run build
