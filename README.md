# Tournoi MVC (console)

Petit programme de gestion de tournois d'échecs (console) implémentant un simple appariement Swiss.

Pré-requis

- Python 3.8+
- (optionnel) Créer un environnement virtuel et installer les dépendances :

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install -r requirements.txt
```

Exécution

```powershell
python main.py
```

Générer un rapport flake8-html

```powershell
python -m pip install -r requirements.txt
python flake8_report.py

Sauvegarde et chargement

Le programme utilise TinyDB pour persister deux tables dans `data/db.json` :

- `players` : contient la liste sérialisée des joueurs (ordre conservé)
- `tournaments` : contient la sérialisation du tournoi courant

Installez les dépendances puis lancez le programme. Pour réinitialiser la base, supprimez `data/db.json`.
```
