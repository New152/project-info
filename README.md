# Radio Map

Application web Flask pour rechercher, filtrer et écouter des stations de radio du monde entier. Les stations proviennent de l’API publique Radio Browser. L’historique des recherches est sauvegardé localement dans `historique.json`.

## Lancer l’application

```bash
python -m pip install -r requirements.txt
python produit.py
```

Ouvrir ensuite `http://127.0.0.1:5000`. Pour un serveur de production, utiliser par exemple :

```bash
gunicorn --bind 0.0.0.0:${PORT:-5000} produit:app
```

## Déploiement existant

Le déploiement public précédemment configuré est indiqué ici : https://nadd999-radio-map.static.hf.space

## Fonctionnalités

- Recherche de stations par nom, genre, pays ou région.
- Affichage des stations les plus écoutées et filtrage par pays.
- Lecture directe des flux, avec relais serveur basé sur l’identifiant de station si le navigateur ne peut pas lire le flux directement.
- Historique local des recherches, limité aux 20 entrées les plus récentes.

## Modules

- `api.py` : appels Radio Browser, recherche, listes de stations et résolution sécurisée des flux par identifiant de station.
- `donnees.py` : chargement et sauvegarde atomique de l’historique JSON.
- `produit.py` : routes Flask et liaison avec l’interface.
- `templates/index.html` : interface web et lecteur audio.

L’API Radio Browser est publique et ne nécessite pas de clé : https://api.radio-browser.info

## Tests

```bash
python -m unittest discover -s tests -v
```
