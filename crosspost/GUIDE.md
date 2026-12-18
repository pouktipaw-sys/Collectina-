# Guide de configuration de « crossloader » (administration)

Ce guide sert une seule fois, à l'administratrice du service. Pour chaque réseau, on crée une
« app développeur » (gratuite), on copie 2 codes dans Vercel, et le réseau devient disponible pour
**tous les utilisateurs** : chacun n'a plus qu'à cliquer sur **Connecter** dans l'onglet **Comptes**.

⚠️ Pour que d'autres personnes que toi puissent publier, chaque réseau doit valider l'app
(Meta : « App Review » de `instagram_business_content_publish` ; Google : vérification de l'app ;
TikTok : audit Content Posting API). Avant ça, seuls les comptes ajoutés comme testeurs marchent.

Adresse du service : https://collectina-post.vercel.app

**Les 3 adresses de retour** (à coller quand on te demande une « Redirect URI ») :

- Instagram : `https://collectina-post.vercel.app/api/callback/instagram`
- YouTube : `https://collectina-post.vercel.app/api/callback/youtube`
- TikTok : `https://collectina-post.vercel.app/api/callback/tiktok`

**Où mettre les codes** : vercel.com → projet **collectina-post** → **Settings** →
**Environment Variables** → **Add**. Après avoir ajouté des codes : **Deployments** → les « … » du
dernier déploiement → **Redeploy**.

Ne colle jamais ces codes dans le chat.

---

## 1. Instagram (le plus simple, publie en public tout de suite)

Avant : ton compte Instagram doit être **Professionnel** (Paramètres → Type de compte → Créateur)
et **public**.

Meta impose la « connexion unifiée » aux nouvelles apps : il faut un **portefeuille business**
(gratuit, pas besoin d'entreprise immatriculée), mais **pas** de Page Facebook.

1. Crée un portefeuille business sur **business.facebook.com** (nom au choix, ton nom, ton e-mail).
2. Va sur **developers.facebook.com** → **Mes apps** → **Créer une app**, cas d'usage
   **« Gérer les messages et le contenu sur Instagram »** (Instagram API), et associe l'app au portefeuille.
3. Dans l'app : **Cas d'utilisation** → API Instagram → **Personnaliser** →
   **Configuration de l'API avec la connexion unifiée**.
4. **Créer une configuration** : variante *Général*, jeton *SUAT*, élément *Compte Instagram*,
   autorisations au minimum `instagram_basic` et `instagram_content_publish`.
5. **URL de redirection** : colle l'adresse de retour Instagram (voir en haut) et enregistre.
6. **Paramètres de l'app → De base** : URL de confidentialité
   `https://collectina-post.vercel.app/confidentialite`, conditions `…/conditions`.
7. **Rôles de l'app** : ajoute ton compte en testeur.
8. Dans Vercel : `META_APP_ID` = ID de l'app, `META_APP_SECRET` = clé secrète de l'app
   (Paramètres → De base), `META_CONFIG_ID` = ID de la configuration. Redeploy.
9. Dans l'app : **Comptes** → Instagram → **Connecter** → **Autoriser**.

---

## 2. YouTube

1. Va sur **console.cloud.google.com** → crée un projet « crossloader ».
2. **API et services** → **Bibliothèque** → cherche **YouTube Data API v3** → **Activer**.
3. **API et services** → **Écran de consentement OAuth** (ou « Google Auth Platform ») :
   - type **Externe**, nom « crossloader », ton e-mail ;
   - page d'accueil `https://collectina-post.vercel.app`, confidentialité
     `https://collectina-post.vercel.app/confidentialite`, conditions
     `https://collectina-post.vercel.app/conditions` ;
   - **Audience** → ajoute ton adresse Gmail (celle de ta chaîne) dans **Utilisateurs test** ;
   - puis clique **Publier l'application** (« En production »). Sinon Google te déconnecte
     tous les 7 jours. Google affichera « application non validée » quand tu te connectes :
     clique **Paramètres avancés** → **Accéder à crossloader**. C'est normal, c'est ton app.
4. **Identifiants** → **Créer des identifiants** → **ID client OAuth** → type **Application Web** :
   - **URI de redirection autorisés** → colle l'adresse de retour YouTube.
5. Copie l'**ID client** et le **Code secret du client**.
6. Dans Vercel : `GOOGLE_CLIENT_ID` et `GOOGLE_CLIENT_SECRET`. Redeploy.
7. Dans l'app : **Comptes** → YouTube → **Connecter**.

⚠️ Tant que Google n'a pas fait l'audit de l'app, YouTube met les vidéos envoyées par l'app
en **privé**. Il suffit de les passer en public dans YouTube Studio. Pour lever ce blocage : formulaire
« YouTube API Services – Audit and Quota Extension » (gratuit, quelques semaines).

---

## 3. TikTok

1. Va sur **developers.tiktok.com** → connecte-toi → **Manage apps** → **Connect an app**.
2. Remplis la fiche : nom « crossloader », catégorie, description, icône, et :
   - Terms of Service URL : `https://collectina-post.vercel.app/conditions`
   - Privacy Policy URL : `https://collectina-post.vercel.app/confidentialite`
   - Web/Desktop URL : `https://collectina-post.vercel.app`
3. **Add products** → ajoute **Login Kit** et **Content Posting API**.
   - Dans Content Posting API, active **Direct Post**.
   - Dans Login Kit, colle l'adresse de retour TikTok dans **Redirect URI** (Web).
4. **Scopes** : coche `user.info.basic` et `video.publish`.
5. Copie le **Client key** et le **Client secret**.
6. Dans Vercel : `TIKTOK_CLIENT_KEY` et `TIKTOK_CLIENT_SECRET`. Redeploy.
7. Dans l'app : **Comptes** → TikTok → **Connecter** (en attendant la vérification, active le
   **Sandbox** de TikTok et ajoute ton compte comme « Target user »).
8. Envoie l'app en vérification (**Submit for review**). TikTok demande une **vidéo de démo** :
   filme ton écran pendant une publication complète (choix de la vidéo → réglages TikTok →
   « Je valide » → « Publier partout » → vidéo visible sur TikTok). L'app affiche déjà tout ce que
   TikTok exige (ton pseudo, le choix de visibilité, commentaires/duos/collages, contenu
   commercial, acceptation des règles).

⚠️ Tant que TikTok n'a pas validé l'app (« audit ») :
- ton **compte TikTok doit être en mode privé** pour pouvoir publier ;
- les vidéos sont publiées en **privé** (« Moi uniquement »).

Une fois l'audit accepté, ajoute `TIKTOK_AUDITED` = `true` dans Vercel et redeploy :
l'app publiera alors en public.

---

## En cas de souci

- « … manque sur Vercel » : une variable n'est pas remplie, ou tu n'as pas fait Redeploy.
- « reconnecte ton compte » : onglet **Comptes** → **Reconnecter**.
- Le **Mode manuel (secours)** sous chaque réseau marche toujours : copier la légende et ouvrir l'appli.
