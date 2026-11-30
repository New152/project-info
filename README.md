# Radio Map
Application web modulaire permettant de rechercher, localiser et écouter des stations de radio du monde entier en direct. L’historique des recherches est sauvegardé au format JSON.

## Déploiement en ligne — Hugging Face Spaces
Le site est déployé et hébergé publiquement sur Hugging Face Spaces :
https://nadd999-radio-map.static.hf.space

## API utilisée
Radio Browser API (gratuite, sans clé) — https://api.radio-browser.info

## Architecture (3 modules)
- `api.py` : requêtes HTTP (`requests.get`) et gestion des erreurs réseau
- `donnees.py` : lecture et sauvegarde de l’historique des recherches au format JSON
- `produit.py` : serveur Flask reliant les modules à l’interface web
