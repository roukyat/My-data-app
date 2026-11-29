# Projet Data Collection

Scraping (requests + BeautifulSoup) · bulletins PDF (pdfplumber) · nettoyage · base SQLite · application Streamlit · formulaires.

## Les fichiers (tout est dans ce dossier)
```
app.py                         l'application Streamlit (fond, menu, 5 pages)
outils.py                      le code : scraping, nettoyage, base (repris du notebook)
preparer_base.py               construit mes_donnees.db à partir des CSV de ce dossier
Examen_Data_Collection.ipynb   le notebook (Colab)
mes_donnees.db                 la base de données SQLite (tables livres, voitures, motos, climat)
climat.csv, climat_brut.csv    bulletins nettoyés / bruts
Bulletin/                      les PDF (bulletin2020/ et Bulletin2021/)
formulaires/                   Kobo (.xlsx), Google Forms (.gs), sitemaps Web Scraper
requirements.txt               dépendances
```
Les fichiers `livres.csv`, `voitures.csv`, `motos.csv` (produits par le notebook) et les exports de
Web Scraper (`livres_webscraper.csv`, `voitures_webscraper.csv`, `motos_webscraper.csv`) se mettent ici aussi.

## Marche à suivre
1. **Notebook** : exécutez `Examen_Data_Collection.ipynb` dans Google Colab. Il produit `mes_donnees.db`,
   `livres.csv`, `voitures.csv`, `motos.csv`, `climat.csv` et `climat_brut.csv`. Copiez-les dans ce dossier.
2. **Base** : `python preparer_base.py` recrée `mes_donnees.db` à partir des CSV (utile si vous n'avez que les CSV).
3. **Application** : `pip install -r requirements.txt` puis `streamlit run app.py`.
4. **Web Scraper (no-code)** : exportez les 3 CSV bruts (sitemaps dans `formulaires/web_scraper/`).
5. **Formulaires** : créez-les avec `formulaires/` (voir `GUIDE_FORMULAIRES.md`), puis collez les 2 liens en haut de `app.py`.

## Déploiement
Poussez ce dossier sur GitHub (avec `mes_donnees.db`, `livres.csv`, `voitures.csv`, `motos.csv`, `climat.csv`), puis https://share.streamlit.io, fichier `app.py`.
Pas besoin de Chrome : le scraping utilise requests et BeautifulSoup.
