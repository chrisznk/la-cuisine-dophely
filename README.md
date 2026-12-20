# La Cuisine d'Ophély

Le site des recettes de pâtisserie d'Ophély ([@lacuisinedophely](https://www.instagram.com/lacuisinedophely/)).

- `docs/` : le site, servi par GitHub Pages. Ne pas modifier à la main : il est généré.
- `build/` : le générateur (`build_site.py`), la feuille de style et le script du site.
- `img/` : les photos sources.
- `build/fonts/` : les polices Montserrat et Cormorant Garamond, hébergées avec le site (SIL Open Font License, textes dans `OFL-*.txt`).

Pour regénérer la version en ligne :

```
python build/build_site.py --final --base=/la-cuisine-dophely/ --out=docs --noindex
```

`--noindex` demande aux moteurs de recherche de ne pas lister le site. On l'enlève quand les mentions légales sont complètes et le nom de domaine branché.

Les recettes, les photos et les vidéos appartiennent à Ophély.
