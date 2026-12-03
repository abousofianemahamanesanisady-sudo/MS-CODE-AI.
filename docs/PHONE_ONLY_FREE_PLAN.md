# MS CODE AI — guide Android sans ordinateur

## Ce que fait le téléphone

Le téléphone Android peut ouvrir GitHub, modifier les fichiers, suivre la Pull Request et utiliser l'interface MS CODE AI dans Chrome. Il ne peut pas servir simplement d'hébergement permanent pour FastAPI + Docker + Ollama et plusieurs modèles lourds.

## Mise en service depuis Android

1. Ouvre la Pull Request de la branche feature/code-agent-workspace.
2. Vérifie que le contrôle GitHub Actions MS CODE AI tests termine sans erreur.
3. Quand les tests sont verts et que tu as examiné les modifications, fusionne la Pull Request dans main depuis GitHub.
4. Choisis un hébergement qui peut exécuter Docker Compose ou une application Python persistante. Cloudflare Pages seul ne lance pas ce backend FastAPI.
5. Sur le serveur, crée .env à partir de .env.example. Change les deux clés d'exemple et configure les modèles/fournisseurs dont tu possèdes les accès.
6. Démarre avec docker compose --profile local-ai up --build -d, puis vérifie /health.
7. Ouvre l'URL HTTPS du serveur dans Chrome Android. Connecte-toi avec l'URL du serveur et la clé Bearer MSNEXUS_API_KEYS.
8. Crée un projet, crée ou ouvre un fichier, demande une analyse au modèle et enregistre manuellement les modifications que tu as vérifiées.

Les quotas gratuits, la durée de veille, les ressources CPU/RAM et les règles de déploiement dépendent de l'hébergeur choisi. Ne pars pas du principe qu'un service gratuit permet d'exécuter un modèle 24 h/24.

## Ajouter un fournisseur de modèles

Le serveur accepte plusieurs fournisseurs qui exposent une API compatible OpenAI Chat Completions. Dans .env, renseigne AI_PROVIDERS_JSON avec un tableau JSON, par exemple :

    AI_PROVIDERS_JSON=[{"id":"provider1","base_url":"https://api.example.com/v1","api_key":"SECRET_SERVEUR","models":["model-id"]}]

Remplace l'URL et le nom du modèle avec les valeurs officielles du fournisseur. Les URL distantes doivent être en HTTPS. La sélection se fait avec provider1/model-id.

Ne colle pas les clés de fournisseurs dans l'interface web, dans le dépôt GitHub, ni dans un fichier de projet. Elles doivent rester sur le serveur.

## Limites actuelles

- L'assistant peut analyser le code et proposer des corrections.
- Les fichiers texte peuvent être créés, lus et enregistrés depuis l'interface.
- L'assistant n'applique pas ses suggestions à ta place.
- Il n'y a pas de terminal, d'exécution de tests du projet ni de déploiement automatique.
- Les fonctions image, audio et vidéo dépendent toujours de moteurs distincts configurés sur le serveur.

Un environnement de développement cloud ouvert depuis Android peut aider à exécuter les tests, mais les quotas gratuits et la disponibilité ne sont pas garantis.
