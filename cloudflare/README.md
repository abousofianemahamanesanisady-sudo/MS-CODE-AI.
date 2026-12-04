# MS CODE AI — Cloudflare Worker

Ce déploiement est une application Workers native, séparée du backend Python du dépôt. Il utilise D1 pour les projets, conversations et métadonnées, R2 pour les fichiers et pièces jointes, et Workers AI pour les modèles intégrés.

## Déploiement Cloudflare

Le Worker est configuré par `wrangler.jsonc` et `worker.js`. Les liaisons sont :
- `AI` : Workers AI.
- `DB` : D1 `ms-code-ai-db`.
- `UPLOADS` : R2 `ms-code-ai-uploads`.

Secrets à créer dans le Worker, jamais à ajouter au dépôt :
- `APP_ACCESS_KEY` : mot de passe privé pour ouvrir l'application.
- `PROVIDER_ENCRYPTION_KEY` : clé de chiffrement des clés API fournisseurs.

## Modèles intégrés et bascule

La liste embarquée comporte :
- `@cf/qwen/qwen3.8-27b` — code, raisonnement, appels d'outils et vision déclarés dans le catalogue.
- `@cf/openai/gpt-oss-20b` — raisonnement, appels d'outils.
- `@cf/meta/llama-3.3-70b-instruct-fp8-fast` — appels d'outils.

Si un modèle échoue, le Worker tente les modèles suivants puis les fournisseurs API ajoutés dans l'interface. Le basculement dépend de comptes indépendants et de leurs quotas. Il ne rend pas les appels illimités ni gratuits. Les prix et disponibilités peuvent changer; vérifier le tableau de bord Workers AI et les conditions de chaque fournisseur avant usage.

Les fournisseurs externes sont ajoutés sous forme d'API compatibles OpenAI Chat Completions. Leur secret est chiffré avec AES-GCM côté Worker et n'est jamais renvoyé au navigateur.

## Capacités actives

- Chat et historique des conversations.
- Création et sélection de projets.
- Lecture, création, modification et suppression de fichiers texte.
- Recherche textuelle dans le projet.
- Pièces jointes stockées dans R2 (limite 8 Mo par fichier).
- Fichiers texte légers transmis au modèle comme contexte.
- Outils de manipulation de fichiers appelés par le modèle.

## Limites connues

Le terminal Linux reste désactivé dans cette livraison. L'exécution de commandes de projets nécessite Cloudflare Sandbox/Containers et son image de conteneur associée. Ne pas remplacer le retour désactivé de `run_command` par une exécution dans le Worker. Un Worker seul n'est pas un shell Linux persistant.

Les pièces jointes sont stockées dans R2; seuls les fichiers texte de petite taille sont extraits comme contexte. Les images, archives et autres formats binaires ne sont pas encore décodés ni inspectés par l'IA.

## Sécurité

- La clé de l'application est requise sur toutes les routes API.
- Les clés API fournisseurs sont chiffrées AES-GCM dans D1.
- Les secrets restent dans les paramètres secrets Cloudflare.
- Les chemins `..`, absolus, séparateurs Windows et chemins ambigus sont refusés.
- Les opérations fichiers sont bornées à 1 Mo par fichier texte; le listing est limité.
- L'outil de suppression n'est appelé que sur demande explicite du prompt.
- Aucun terminal n'est actif dans cette version.

## Test

Après le déploiement, ouvre l'URL `https://ms-code-ai.msdigitalnetwork.workers.dev` dans Chrome Android. Entre la valeur `APP_ACCESS_KEY`, crée un projet, ajoute un fournisseur ou sélectionne un modèle intégré, puis demande à l'agent de créer ou modifier un fichier.
