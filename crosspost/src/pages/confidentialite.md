# Politique de confidentialité — crossloader

*Dernière mise à jour : 17 décembre 2026*

« crossloader » est un service qui permet à chaque utilisateur de publier ses propres vidéos sur TikTok,
Instagram et YouTube depuis une seule page.

## Données utilisées

- **Compte** : adresse e-mail et mot de passe (stocké uniquement sous forme chiffrée irréversible).
- **Vidéos et légendes** que l'utilisateur choisit de publier. La vidéo est stockée temporairement
  (Vercel Blob) le temps de l'envoi, puis supprimée une fois publiée.
- **Jetons d'accès** fournis par TikTok, Instagram (Meta) et YouTube (Google) après autorisation de
  l'utilisateur. Ils sont chiffrés (AES-256) et servent uniquement à publier les vidéos qu'il demande.
- **Informations de profil de base** : nom d'utilisateur ou nom de chaîne, pour afficher le compte connecté.
- L'historique des publications reste dans le navigateur de l'utilisateur.

## Ce que nous ne faisons pas

- Aucune donnée n'est vendue, partagée ou utilisée à des fins publicitaires.
- Aucune donnée d'autres personnes n'est collectée.
- Aucune publication n'est faite sans une validation explicite de l'utilisateur.

## Données de TikTok, Meta et Google

Les données reçues via les API de TikTok, Meta et Google servent uniquement à publier les vidéos de
l'utilisateur sur ses propres comptes, dans le respect des conditions de ces plateformes (notamment la
politique des données utilisateur des services d'API Google, y compris ses exigences d'utilisation limitée).

## Suppression

Depuis l'onglet « Comptes », chaque réseau peut être déconnecté à tout moment, ce qui supprime le jeton
correspondant. L'accès peut aussi être retiré depuis les paramètres de chaque réseau. Pour supprimer
entièrement un compte « crossloader », contacte-nous.
