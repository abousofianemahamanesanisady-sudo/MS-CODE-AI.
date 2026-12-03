# MS CODE AI — utilisation depuis Android

## Rôle du téléphone

Le téléphone Android sert à consulter le dépôt, piloter le projet et utiliser l'interface web. Il n'est pas recommandé comme serveur permanent pour héberger un grand modèle, un terminal d'agent et les workers multimédias.

## Ce qui peut être fait sans ordinateur

1. Modifier le code et suivre les versions dans GitHub depuis le navigateur.
2. Utiliser un environnement cloud de développement compatible avec le projet, sous réserve des quotas gratuits.
3. Déployer une interface statique sur Cloudflare Pages.
4. Adapter séparément une petite passerelle Cloudflare Workers si nécessaire.
5. Ajouter un endpoint d'inférence distant uniquement après vérification des coûts, limites et conditions du fournisseur.

## Limites techniques

Le backend actuel est FastAPI avec Docker Compose et Ollama. Il ne peut pas être lancé tel quel dans Cloudflare Workers. Le portage d'une passerelle légère vers Workers est un travail séparé. Un hébergement gratuit ne garantit pas une disponibilité permanente ni des calculs illimités.

## Sécurité

Ne jamais publier les clés API, jetons, mots de passe ou fichiers `.env` dans GitHub ou dans le JavaScript client. Utiliser des secrets d'environnement côté serveur. N'exposer aucune fonction terminal/fichier avant d'avoir un sandbox, une authentification et une liste de répertoires autorisés.

## Ressource Cloudflare historique

Le Worker existant conserve son identifiant historique `ms-nexus-ai` et son URL `https://ms-nexus-ai.msdigitalnetwork.workers.dev`. Ce rebranding du dépôt ne le renomme ni ne le redéploie.
