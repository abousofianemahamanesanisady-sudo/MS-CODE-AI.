# MS CODE AI — espace de programmation assisté par IA

MS CODE AI est une évolution du noyau hybride FastAPI déjà présent dans ce dépôt. Cette branche ajoute une première interface web mobile, un espace de projets/fichiers et un routage vers plusieurs fournisseurs compatibles avec l'API de chat OpenAI.

> Cette version est une bêta de développement. Elle n'est pas encore équivalente à Claude Code : elle ne possède pas de terminal sandboxé, n'exécute pas les commandes du projet et n'applique pas seule les modifications proposées par l'IA.

## Fonctionnalités présentes dans cette branche

- Interface web française responsive, accessible à la racine / depuis un navigateur Android.
- Connexion à l'API avec une clé Bearer conservée dans la session du navigateur.
- Création et sélection de projets.
- Explorateur de fichiers, lecture et écriture de fichiers texte UTF-8.
- Limite de 512 Ko par fichier et 2 000 fichiers listés par projet.
- Protection contre les traversées de chemins et les liens symboliques dans le workspace.
- Assistant de programmation : envoie la demande et le fichier ouvert au modèle, puis affiche la proposition sans modifier de fichier.
- Routage automatique vers Ollama local, avec repli possible vers le nœud cloud auto-hébergé existant.
- Fournisseurs supplémentaires configurables si leur API est compatible avec /chat/completions.
- Tests unitaires et workflow GitHub Actions.

## Architecture

- **Gateway** : FastAPI, authentification et routes API.
- **Interface** : HTML/CSS/JavaScript servi par FastAPI à /.
- **Workspace** : stockage persistant des projets dans CODE_WORKSPACE_ROOT.
- **Runtime local** : Ollama compatible /api/chat.
- **Runtime cloud privé** : endpoint compatible OpenAI/vLLM/llama.cpp.
- **Fournisseurs API** : adaptateurs génériques compatibles OpenAI configurés côté serveur.
- **Media Workers** : points d'intégration image, audio et vidéo déjà présents dans le noyau, mais qui nécessitent encore des moteurs configurés.
- **MS CONNECT** : connecteur signé existant vers MS DIGITAL NETWORK.

Voir docs/HYBRID_ARCHITECTURE.md.

## Fournisseurs et modèles

Les fournisseurs API ne sont pas préconfigurés et aucune clé n'est incluse. Pour ajouter Groq, OpenRouter, NVIDIA NIM, Hugging Face ou un autre service, il faut vérifier dans sa documentation officielle qu'il expose une API compatible avec le format OpenAI Chat Completions, puis déclarer l'URL, la clé et les identifiants de modèles réellement disponibles.

Exemple de format à placer dans le fichier .env du serveur, sur une seule ligne :

    AI_PROVIDERS_JSON=[{"id":"provider1","base_url":"https://api.example.com/v1","api_key":"SECRET_SERVEUR","models":["model-id-1","model-id-2"]},{"id":"provider2","base_url":"https://api.other.example/v1","api_key":"AUTRE_SECRET","models":["model-id-3"]}]

Dans l'interface, le modèle se sélectionne sous la forme provider1/model-id-1. L'identifiant default utilise le routage edge-first existant. Les URL distantes doivent être HTTPS. Ne mets jamais la clé dans l'interface web, GitHub, un fichier du projet ou un message envoyé au modèle.

Les fournisseurs et les modèles ont leurs propres tarifs, quotas et règles. Une API compatible n'est pas nécessairement gratuite. Les noms de modèles changent : utilise les identifiants actuels publiés par chaque fournisseur, sans reprendre un ancien exemple sans vérification.

## Lancer sur un serveur Docker

1. Copier .env.example vers .env.
2. Remplacer les deux secrets d'exemple MSNEXUS_API_KEYS et ADMIN_API_KEY par des valeurs longues et différentes.
3. Configurer AI_PROVIDERS_JSON si tu utilises des fournisseurs API distants.
4. Démarrer l'API et le nœud Ollama : docker compose --profile local-ai up --build -d.
5. Télécharger un modèle Ollama compatible avec la mémoire du serveur : docker compose exec ollama ollama pull llama3.2:3b.
6. Vérifier https://TON_SERVEUR/health, puis ouvrir https://TON_SERVEUR/ dans le navigateur.
7. Saisir l'adresse du serveur et la clé API dans l'interface, puis créer un projet.

La clé API envoyée au navigateur donne accès aux routes /v1; ne l'utilise pas sur un appareil partagé. Pour un serveur public, active TLS/HTTPS, protège l'accès, limite les origines CORS et vérifie les journaux.

## Routes API principales

Toutes les routes /v1 suivantes exigent Authorization: Bearer TA_CLE_API.

- GET /v1/models : liste les modèles activés.
- POST /v1/chat/completions : chat compatible OpenAI.
- GET /v1/code/projects : liste les projets.
- POST /v1/code/projects : crée un projet avec le JSON {"name":"mon-projet"}.
- GET /v1/code/projects/{project}/files : liste les fichiers.
- GET /v1/code/projects/{project}/file?path=README.md : lit un fichier texte.
- PUT /v1/code/projects/{project}/file : écrit un fichier avec les champs path et content.
- POST /v1/code/assist : reçoit une demande, un modèle et jusqu'à 12 fichiers de contexte, puis retourne une suggestion non appliquée.

Les routes d'administration utilisent X-Admin-Key. Les secrets et les URL internes des fournisseurs ne sont pas envoyés à l'interface.

## Utilisation depuis Android

Le téléphone sert à ouvrir la plateforme web et à gérer le dépôt GitHub. Il ne fournit pas à lui seul un serveur permanent pour FastAPI, Docker, Ollama ou les modèles. Il faut donc un serveur compatible Docker ou un environnement cloud adapté. Voir docs/PHONE_ONLY_FREE_PLAN.md.

## Sécurité et limites

- Aucun terminal d'exécution libre n'est exposé.
- L'IA ne modifie pas les fichiers automatiquement.
- Les chemins de fichiers sont confinés au dossier de projet; les liens symboliques sont refusés.
- Les fichiers sont limités à 512 Ko.
- Les clés restent dans les variables d'environnement du serveur; ne les commite jamais.
- Les nœuds d'inférence doivent être protégés derrière TLS et, de préférence, un réseau privé.
- Ne lance pas de code provenant d'un modèle ou d'un dépôt inconnu sur le serveur principal.
- Les capacités image/audio/vidéo ne sont actives que si leurs moteurs sont réellement configurés.

## Tests

Depuis la racine du dépôt :

    python -m pip install -r requirements.txt
    pytest -q

GitHub Actions lance aussi les tests à chaque Pull Request et lors des pushs sur main.

## État de livraison

Cette branche prépare un premier MVP utilisable quand le backend est hébergé et configuré. Le résultat de CI doit être vert et le déploiement réel doit être vérifié avant de fusionner ou d'annoncer une mise en production.
