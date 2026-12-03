# MS CODE AI — Architecture hybride

## Principe

MS CODE AI réutilise une passerelle FastAPI et un runtime edge-first pour router les requêtes vers des modèles open source exécutés sur des machines contrôlées par le projet. Un endpoint cloud privé compatible vLLM/llama.cpp peut servir de secours.

## Couches existantes

1. **Gateway** : API FastAPI, authentification et contrats d'API.
2. **Runtime** : registre de modèles et adaptateurs texte.
3. **Edge Runtime** : Ollama sur un ordinateur ou serveur.
4. **Cloud Runtime** : nœud GPU auto-hébergé, par exemple vLLM.
5. **Media Workers** : points d'intégration séparés pour image, audio et vidéo; ils nécessitent encore des moteurs configurés.
6. **MS CONNECT** : connecteur signé existant vers MS DIGITAL NETWORK.

## Parcours d'une requête

Client → clé API → Gateway → Runtime local Ollama → réponse. Le routage vers le nœud cloud dépend de sa configuration et de la disponibilité du nœud edge.

## Évolution nécessaire pour un véritable agent de code

Le runtime actuel ne doit pas être confondu avec un agent autonome complet. Les composants suivants restent à développer et vérifier :

- gestionnaire de projets et explorateur de fichiers;
- lecture et écriture de fichiers avec contrôle des chemins autorisés;
- génération de patchs avec aperçu et validation;
- terminal sandboxé avec limites CPU, mémoire, durée et réseau;
- exécution des tests et restitution des journaux;
- interface web mobile et historique des tâches;
- intégrations multi-fournisseurs additionnelles (Groq, OpenRouter, Hugging Face, NVIDIA) si leurs API et licences le permettent.

## Sécurité

Exécuter le terminal dans un conteneur isolé, limiter les dossiers accessibles, ne jamais exposer les secrets au modèle ou au navigateur, appliquer une authentification forte et conserver un journal des opérations. Utiliser un réseau privé/VPN et TLS pour les nœuds d'inférence.

## Limites

Cette architecture constitue une base runtime et non un produit équivalent à Claude Code déjà terminé. Les capacités image/audio/vidéo ne sont actives que si leurs workers existent et sont configurés. Les performances dépendent du matériel et de la concurrence.
