# Compte à rebours du Nouvel An — version Petit Prince

Une petite app Python (tkinter, aucune dépendance) pour compter les secondes avant 2026, stylée et farcie d'easter eggs.

## Fonctionnalités

- Countdown stylé jusqu'au 1er janvier, image du Petit Prince en fond (cherchée dans tes Téléchargements), ciel de 140 étoiles qui scintillent et particles en forme d étincelles avec fondu de couleur
- Effets grandioses : chiffres qui pop en grossissant avec flash d écran et couleurs arc-en-ciel, confettis en pluie et feu d artifice géant pendant la fête, texte BONNE ANNÉE qui vibre et change de couleur
- Citations de Saint-Exupéry en grande variété (pioche sans remise : jamais deux fois la même avant d'avoir tout vu), rares proverbes et citations d'autres auteurs — plus aucune citation sur l'argent — avec un style qui s'intensifie à l'approche de l'échéance : tailles et couleurs du compteur, messages en italique, particules et scintillement des étoiles de plus en plus présents, explosion à chaque changement de palier
- Musique de Nouvel An : mélodie de boîte à musique originale générée au vol (WAV synthétisé, aucune dépendance), jouée en boucle les 10 dernières secondes et pendant la fête — sous Windows via `winsound`
- Compteur final excitant : gros chiffres 10 → 1 avec flashs, zoom, bips et explosions de particules, 0 affiché une seconde, puis BONNE ANNÉE et feu d'artifice
- Vérification anti-bug en mode ultra-rapide (saute à T-6s pour tester le dernier seconde) : **bouton caché** en bas à droite **ou** touches **Haut, Bas, Haut, Bas** ; reclique ou refais la séquence pour restaurer
- Des easter eggs partout : code Konami, et d'autres qui ne demandent qu'à être découverts
- Liste des temps forts de **2027 en France** (source : Wikipédia, article « 2027 ») : affichée à la fin de la fête de minuit, ou ouvrable à tout moment avec **F2** ou en tapant **2027**

## Lancement

```bash
python compte_a_rebour.py
```

L'app se lance en **plein écran**. `F11` bascule en fenêtré, `Échap` quitte le plein écran.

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
