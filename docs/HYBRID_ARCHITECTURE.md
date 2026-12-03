# MS CODE AI — Architecture hybride

## Principe

MS CODE AI réutilise une passerelle FastAPI et un runtime hybride. Il peut appeler un moteur Ollama contrôlé par le projet, un nœud cloud privé compatible OpenAI, ou des fournisseurs API compatibles OpenAI déclarés côté serveur.

## Couches

1. **Gateway** : FastAPI, authentification Bearer et contrats API.
2. **Interface mobile** : HTML/CSS/JavaScript servi à la racine /.
3. **Workspace** : projets et fichiers texte isolés par répertoire, chemins contrôlés, limite de 512 Ko par fichier.
4. **Runtime local** : Ollama via /api/chat.
5. **Runtime cloud privé** : nœud compatible OpenAI Chat Completions configuré comme secours du runtime local.
6. **Fournisseurs API** : liste AI_PROVIDERS_JSON, avec identifiant, URL HTTPS, secret et modèles autorisés.
7. **Media Workers** : intégrations séparées pour image, audio et vidéo; chacune nécessite un moteur valide.
8. **MS CONNECT** : connecteur existant vers MS DIGITAL NETWORK.

## Routage texte

- model=default : Ollama local en premier; si le moteur local échoue et qu'un endpoint cloud privé est configuré, le routeur tente le nœud cloud.
- model=provider-id/model-id : le routeur envoie la requête vers le fournisseur API correspondant.
- La liste des modèles expose uniquement les modèles distants déclarés dans la configuration et marque les autres runtimes selon leur configuration.

## Interface et opérations fichiers

L'interface propose une connexion, la création de projets, une liste de fichiers, un éditeur texte et un assistant. Les routes de workspace sont protégées par la clé API. Les chemins absolus, traversées .. et liens symboliques sont refusés. Les suggestions IA sont retournées pour validation manuelle; aucun fichier n'est remplacé automatiquement.

## Évolution vers un agent autonome

Ces fonctions ne sont pas incluses dans le MVP actuel :

- application contrôlée de patchs avec aperçu/diff et confirmation;
- terminal sandboxé avec limites CPU, mémoire, durée et réseau;
- exécution de tests dans le sandbox et restitution des journaux;
- historique des sessions et restauration de versions;
- déploiement et intégration continue pilotés depuis l'interface.

Le terminal exige un environnement isolé dédié. Ne pas exécuter du code généré dans le conteneur API ou sur l'hôte principal.

## Sécurité

- Secrets fournisseurs conservés côté serveur, jamais dans le navigateur.
- URL distante HTTPS obligatoire pour les fournisseurs compatibles.
- Workspace limité au répertoire configuré.
- Authentification sur toutes les routes de l'espace de code.
- TLS recommandé pour l'API publique; limiter les origines CORS et l'accès aux routes d'administration.
- Les instructions contenues dans les fichiers d'un projet sont traitées comme des données non fiables.

## Limites

Cette version est une base de programmation assistée et non un remplacement complet de Claude Code. Elle ne possède pas de terminal, ne teste pas les projets et n'applique pas automatiquement les changements. Les performances dépendent de l'hébergement, du modèle, des quotas et du nombre de requêtes.
