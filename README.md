# Compte à rebours du Nouvel An — version Petit Prince

Une petite app Python (tkinter, aucune dépendance) pour compter les secondes avant 2026, stylée et farcie d'easter eggs.

## Fonctionnalités

- Countdown stylé jusqu'au 1er janvier, image du Petit Prince en fond (cherchée dans tes Téléchargements), ciel étoilé qui scintille et particules de poussière d'étoiles
- Blagues de devs, citations de Saint-Exupéry, et rares citations d'autres auteurs (Hugo, Camus, Descartes, Lao Tseu, Confucius)
- Compteur final excitant : gros chiffres 10 → 1 avec flashs, zoom, bips et explosions de particules, 0 affiché une seconde, puis BONNE ANNÉE et feu d'artifice
- Un bouton caché (un point quasi invisible en bas à droite) pour basculer en mode ultra-rapide : saute à T-6s pour vérifier le dernier seconde sans bug, reclique pour restaurer
- Des easter eggs partout : code Konami, et d'autres qui ne demandent qu'à être découverts

## Lancement

```bash
python compte_a_rebour.py
```

Pour l'image de fond (et la popup du renard), l'app cherche `petit_prince.png` dans ton dossier **Téléchargements** (`Downloads` ou `Téléchargements`) ; si elle n'y est pas, elle cherche à côté du script. Télécharge `petit_prince.png` depuis ce repo dans tes Téléchargements pour l'avoir en fond.

## Générer un .exe Windows

Le plus simple : la PR active le workflow **Build EXE Windows** (GitHub Actions, runner Windows).
Après fusion sur `main`, le workflow compile l'app avec PyInstaller et publie `compte_a_rebour.exe`
en artifact téléchargeable depuis l'onglet **Actions** du repository.

Pour builder toi-même sur ton PC Windows :

```bat
build_exe.bat
```

L'exe se trouve ensuite dans `dist\compte_a_rebour.exe` (fichier unique, image incluse).

## Tests

La logique est testable sans écran :

```bash
python compte_a_rebour.py --test
python test_headless.py
```

`test_headless.py` pilote toute l'app avec un faux tkinter et un faux temps : countdown normal, mode ultra-rapide, zéro, fête, easter eggs et particules.
