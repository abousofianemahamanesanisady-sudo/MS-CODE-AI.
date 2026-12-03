# MS CODE AI — Agent de programmation multi-modèles

**MS CODE AI** reprend le moteur hybride edge + cloud auto-hébergé du dépôt, et le fait évoluer vers un espace de développement assisté par IA. Le dépôt conserve son historique Git et ses composants existants; le renommage du dépôt GitHub lui-même se fait séparément dans Settings > General.

## Objectif

Construire un agent de programmation utilisable depuis un navigateur Android : analyser un projet, expliquer le code, proposer des modifications, générer des fichiers et, lorsque le runtime d'exécution est configuré, tester les changements. L'agent ne doit pas prétendre avoir modifié ou testé des fichiers sans confirmation du moteur.

## Architecture conservée

- **Gateway** : API FastAPI, authentification et contrats d'API.
- **Runtime** : registre des modèles et routage edge-first.
- **Edge** : Ollama sur une machine ou un serveur privé.
- **Cloud** : endpoint vLLM/llama.cpp auto-hébergé et privé, en secours.
- **Media Workers** : moteurs distincts pour image, audio et vidéo.
- **MS CONNECT** : adaptateur HMAC existant vers MS DIGITAL NETWORK.

Voir [docs/HYBRID_ARCHITECTURE.md](docs/HYBRID_ARCHITECTURE.md).

## Fournisseurs et modèles

Le moteur actuel utilise principalement des modèles open source auto-hébergés via Ollama et un endpoint compatible vLLM/llama.cpp. Il ne contient pas encore un système complet d'intégration multi-API Groq/OpenRouter/Hugging Face/NVIDIA; ces connecteurs sont une évolution à développer. Les licences, disponibilités, limites et frais éventuels dépendent de chaque fournisseur. « Open weights » ne signifie pas automatiquement API gratuite.

## Déploiement

Le backend est une application Python/FastAPI empaquetée avec Docker. Il ne se déploie pas directement comme un Cloudflare Worker. Un Worker Cloudflare existant porte encore le nom historique `ms-nexus-ai`; son URL et ses routes ne sont pas modifiées par ce rebranding.

Pour comprendre les options depuis Android, lire [docs/PHONE_ONLY_FREE_PLAN.md](docs/PHONE_ONLY_FREE_PLAN.md). Un téléphone peut piloter l'interface, mais ne fournit pas les ressources d'un serveur permanent pour exécuter des modèles et des outils de développement.

## Démarrer le runtime texte sur un serveur Docker

1. Copier `.env.example` vers `.env` et remplacer les valeurs d'exemple par des secrets uniques.
2. Démarrer l'API et le nœud edge : `docker compose --profile local-ai up --build -d`.
3. Télécharger le modèle de test : `docker compose exec ollama ollama pull llama3.2:3b`.
4. Vérifier `/health`, puis appeler `/v1/chat/completions` avec une clé Bearer.
5. Vérifier l'état des moteurs avec `GET /admin/runtime` et l'en-tête `X-Admin-Key`.

Le routage actuel ne fournit pas encore à lui seul un agent de code complet avec explorateur de fichiers, terminal sandboxé, patchs et tests automatiques. Ces capacités doivent être implémentées et testées avant de présenter le produit comme équivalent à Claude Code.

## Sécurité

- Ne jamais committer `.env`, clés API, jetons ou mots de passe.
- Garder les nœuds d'inférence derrière un réseau privé/VPN et TLS.
- Ne pas exposer les routes d'administration sans authentification forte.
- Exécuter les commandes de l'agent dans un environnement isolé, avec répertoires autorisés et limites de ressources.
- Les données privées ne sont pas automatiquement utilisées pour l'entraînement.

## État réel

Cette version est le rebranding initial et la base runtime existante. Elle n'est pas encore un agent de programmation complet, et aucune nouvelle interface d'édition, sandbox ou capacité de déploiement n'est revendiquée comme achevée. Les tests et le déploiement restent à valider.


## Premières fonctions de l'espace de code (branche de développement)

- `GET /v1/code/projects` : liste les projets.
- `POST /v1/code/projects` avec `{"name":"mon-projet"}` : crée un espace.
- `GET /v1/code/projects/{project}/files` : liste les fichiers.
- `GET /v1/code/projects/{project}/file?path=README.md` : lit un fichier UTF-8.
- `PUT /v1/code/projects/{project}/file` avec `{"path":"README.md","content":"..."}` : enregistre un fichier.
- `POST /v1/code/assist` : demande une proposition de code avec contexte; ne modifie aucun fichier automatiquement.

Toutes ces routes nécessitent la clé Bearer API. Les chemins sont confinés au dossier de projet, les liens symboliques sont refusés et les fichiers sont limités à 512 Ko. Le terminal d'exécution n'est volontairement pas activé : il doit être fourni par un sandbox isolé avant toute exécution de commandes non fiables.
