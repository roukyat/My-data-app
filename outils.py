"""outils.py — le code du projet dans un seul fichier.

Les fonctions de scraping et les étapes de nettoyage sont celles du notebook
(Examen_Data_Collection.ipynb) : requests + BeautifulSoup pour les 3 sites, pdfplumber pour les bulletins.

  1. Réglages            4. Nettoyage (mêmes étapes que le notebook)
  2. Scraping des sites  5. Base de données SQLite (mes_donnees.db)
  3. Bulletins PDF
"""
import os
import re
import sqlite3
import time
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import pdfplumber
from bs4 import BeautifulSoup as bs
from requests import get

# ============================================================================ 1. RÉGLAGES
DOSSIER = Path(__file__).resolve().parent          # le dossier du projet : tout est ici
DB_PATH = DOSSIER / "mes_donnees.db"
DOSSIER_BULLETINS = DOSSIER / "Bulletin"           # contient bulletin2020/ et Bulletin2021/

# source -> (nom de la table, nom du fichier CSV nettoyé, titre affiché)
SOURCES = {
    "livres": "Books to Scrape",
    "voitures": "Gaaraas (voitures)",
    "motos": "Dakar-Auto (motos et scooters)",
    "climat": "Bulletins météo ANACIM",
}
MAX_PAGES = {"livres": 50, "voitures": 13, "motos": 55}   # pages réelles de chaque site

# entête : présente le programme comme un navigateur (certains sites refusent les robots)
entete = {"User-Agent": "Mozilla/5.0"}


def texte(balise):
    """Le texte d'une balise, ou None si la balise n'existe pas."""
    return balise.text.strip() if balise is not None else None


# ============================================================================ 2. SCRAPING DES SITES
def scrape_books(nb_pages=100):
    """Récupère les données des livres sur les pages du catalogue et renvoie un DataFrame."""
    df = pd.DataFrame()
    echecs = []  # liens des livres impossibles à lire
    derniere_erreur = None

    for index_page in range(1, nb_pages + 1):
        # url
        url = f'https://books.toscrape.com/catalogue/page-{index_page}.html'
        try:
            page_source = get(url, headers=entete, timeout=30)  # récupération de contenu de la page
        except Exception:
            print('page', index_page, 'inaccessible')
            continue
        if page_source.status_code == 404:  # il n'y a plus de page
            break
        if page_source.status_code != 200:
            print('page', index_page, 'à relancer, code', page_source.status_code)
            continue
        soup_page = bs(page_source.content, 'html.parser')

        # récupération des conteneurs (containers)
        containers = soup_page.find_all('li', class_='col-xs-6 col-sm-4 col-md-3 col-lg-3')

        # Récupérer les infos sur tous les containers
        data = []
        for container in containers:
            # récupérer du container
            url_container = urljoin(url, container.find('a')['href'])

            # 3 tentatives : une coupure ne doit pas faire perdre un livre
            for tentative in range(3):
                try:
                    container_src = get(url_container, headers=entete, timeout=30)
                    soup_container = bs(container_src.content, 'html.parser')

                    # le tableau : chaque ligne a un <th> (le nom) et un seul <td> (la valeur)
                    lignes = soup_container.find('table', class_='table table-striped').find_all('tr')
                    infos = {tr.find('th').text.strip(): tr.find('td').text.strip() for tr in lignes}

                    # title
                    title = soup_container.find('h1').text
                    # price : on garde seulement les chiffres et le point
                    price = re.sub(r'[^0-9.]', '', soup_container.find('p', 'price_color').text)
                    # instock et nombre de produits en stock
                    gen_info = soup_container.find('p', 'instock availability').text.strip().split()
                    instock = ' '.join(gen_info[:2])
                    nombre = re.search(r'\d+', ' '.join(gen_info[2:]))
                    number_product = nombre.group() if nombre else '0'
                    # Note du produit
                    note = soup_container.find('p', class_='star-rating')['class'][1]
                    # nombre de reviews
                    nb_reviews = infos['Number of reviews']
                    # description (2 livres n'en ont pas)
                    bloc = soup_container.find('div', id='product_description')
                    description = bloc.find_next_sibling('p').text if bloc is not None else None
                    # Type de produit (catégorie)
                    category = soup_container.find('ul', class_='breadcrumb').find_all('a')[2].text
                    # Tax
                    tax = infos['Tax']
                    # image
                    url_image = urljoin(url_container, soup_container.find('img')['src'])

                    dic = {
                        'title': title,
                        'price': price,
                        'instock': instock,
                        'url_image': url_image,
                        'number_product': number_product,
                        'note': note,
                        'nb_reviews': nb_reviews,
                        'description': description,
                        'category': category,
                        'tax': tax,
                    }
                    data.append(dic)
                    break
                except Exception as e:
                    derniere_erreur = repr(e)
                    time.sleep(2)
            else:
                echecs.append(url_container)

        # dataframe
        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)

    print(len(df), 'livres lus,', len(echecs), 'échec(s)')
    if echecs and derniere_erreur:
        print('dernière erreur rencontrée :', derniere_erreur)
    return df


def scrape_cars(nb_pages=100):
    """Récupère les annonces de voitures (Gaaraas) et renvoie un DataFrame.
    La boucle s'arrête seule : après la dernière page, il n'y a plus d'annonces."""
    df = pd.DataFrame()
    index_page = 1
    pannes = 0
    erreurs = []  # annonces impossibles à lire

    while index_page <= nb_pages and pannes < 5:
        # url
        url = f'https://www.gaaraas.com/fr/users/dakar-auto?page={index_page}'
        try:
            page_source = get(url, headers=entete, timeout=30)  # récupération de contenu de la page
        except Exception:
            pannes += 1
            time.sleep(5)
            continue
        if page_source.status_code != 200:  # le site est parfois lent ou en panne : on attend et on réessaie
            pannes += 1
            time.sleep(5)
            continue
        soup_page = bs(page_source.content, 'html.parser')

        # récupération des conteneurs (containers)
        containers = soup_page.find_all('a', 'common-ad-card')
        if containers == []:  # plus d'annonces : dernière page dépassée
            break

        # Récupérer les infos sur tous les containers
        data = []
        for container in containers:
            try:
                dic = {
                    'title': texte(container.h4),
                    'price': texte(container.select_one('.ad-vehicle-price .value')),
                    'mileage': texte(container.select_one('.ad-vehicle-mileage .value')),
                    'gearbox': texte(container.select_one('.transmission')),
                    'region': texte(container.select_one('.location')),
                }
                data.append(dic)
            except Exception as e:
                erreurs.append(repr(e))

        # dataframe
        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)
        index_page += 1
        time.sleep(1)  # laisse respirer le site

    if erreurs:
        print(len(erreurs), 'annonce(s) ignorée(s), première erreur :', erreurs[0])
    print('arrêt à la page', index_page, ',', pannes, 'panne(s) :', df.shape)
    return df


def scrape_motos(nb_pages=100):
    """Récupère les annonces de motos et scooters (Dakar-Auto) et renvoie un DataFrame.
    Après la dernière page, le site renvoie une erreur 404."""
    df = pd.DataFrame()
    index_page = 1
    pannes = 0

    while index_page <= nb_pages and pannes < 5:
        # url
        url = f'https://dakar-auto.com/senegal/motos-and-scooters-3?page={index_page}'
        try:
            page_source = get(url, headers=entete, timeout=30)  # récupération de contenu de la page
        except Exception:
            pannes += 1
            time.sleep(5)
            continue
        if page_source.status_code == 404:  # il n'y a plus de page
            print('dernière page :', index_page - 1)
            break
        if page_source.status_code != 200:
            print('page', index_page, 'à relancer, code', page_source.status_code)
            pannes += 1
            time.sleep(5)
            continue
        soup_page = bs(page_source.content, 'html.parser')

        # récupération des conteneurs (containers)
        containers = soup_page.find_all('div', 'listing-card')

        # Récupérer les infos sur tous les containers
        # (on ne prend NI le nom NI le téléphone du vendeur : données personnelles)
        data = []
        for container in containers:
            try:
                dic = {
                    'title': ' '.join(container.h2.text.split()),
                    'type': container.h4.find(string=True).strip(),
                    'state': texte(container.h4.small),
                    'price': ' '.join(container.h3.text.split()),
                    'district': texte(container.select_one('.town-suburb')),
                    'city': texte(container.select_one('.province')),
                    'photos': texte(container.select_one('.listing-card__images-count')),
                    'ref': texte(container.select_one('.listing-card__attribute')),
                    'km': ' '.join([li.text.strip() for li in container.select('.listing-card__attribute')[1:]]),
                }
                data.append(dic)
            except Exception as e:
                print('annonce ignorée page', index_page, e)

        # dataframe
        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)
        index_page += 1
        time.sleep(1)

    print(df.shape)
    return df


# ============================================================================ 3. BULLETINS PDF
def scrape_bulletins(dossier=DOSSIER_BULLETINS, page_tableau=8):
    """Lit le tableau de la page 8 de chaque bulletin PDF et renvoie un DataFrame.
    L'année est lue dans le nom du dossier, le mois dans le nom du fichier."""
    dossier = str(dossier)
    colonnes = ["station", "tmax_maxmax", "tmax_minmax", "tmin_maxmin", "tmin_minmin"]
    df = pd.DataFrame()

    for nom_dossier in sorted(os.listdir(dossier)):
        chemin_dossier = f'{dossier}/{nom_dossier}'
        annee = re.search(r'\d{4}', nom_dossier)
        if not os.path.isdir(chemin_dossier) or annee is None:
            continue  # on ignore ce qui n'est pas un dossier d'année
        annee = int(annee.group())

        for nom in sorted(os.listdir(chemin_dossier)):
            if not nom.lower().endswith('.pdf'):
                continue
            try:
                with pdfplumber.open(f'{chemin_dossier}/{nom}') as pdf:
                    if len(pdf.pages) < page_tableau:
                        raise ValueError(f'{len(pdf.pages)} pages seulement')
                    tables = pdf.pages[page_tableau - 1].extract_tables()
                if not tables:
                    raise ValueError('aucun tableau sur la page ' + str(page_tableau))
                tableau = tables[0]
                # on saute les 2 lignes d'en-tête et on garde les lignes à 5 colonnes
                lignes = [ligne[:5] for ligne in tableau[2:] if len(ligne) >= 5 and ligne[0]]
                DF = pd.DataFrame(lignes, columns=colonnes)
                DF['year'] = annee
                DF['month'] = nom.lower().replace('climato_', '').replace('.pdf', '')
                df = pd.concat([df, DF], axis=0).reset_index(drop=True)
            except Exception as e:
                print('bulletin ignoré :', nom_dossier, nom, e)

    return df


# ============================================================================ 4. NETTOYAGE
# Chaque fonction reprend, dans l'ordre, les cellules de nettoyage du notebook.
def nettoyer_livres(df_livres):
    df_livres = df_livres.copy()
    # prix et taxe : '51.77' et '£0.00' -> nombres
    df_livres['price'] = df_livres['price'].astype('float')
    df_livres['tax'] = df_livres['tax'].astype(str).str.replace(r'[^0-9.]', '', regex=True).astype('float')

    # stock et nombre de reviews
    df_livres['number_product'] = df_livres['number_product'].astype('int')
    df_livres['nb_reviews'] = df_livres['nb_reviews'].astype('int')

    # 'Three' -> 3
    df_livres['note'] = df_livres['note'].replace({'One': '1', 'Two': '2', 'Three': '3',
                                                   'Four': '4', 'Five': '5'}).astype('int')

    # descriptions manquantes
    df_livres = df_livres.fillna({'description': 'Non renseignée'})
    return df_livres


def nettoyer_voitures(df_voitures):
    df_voitures = df_voitures.copy()
    df_voitures['title'] = df_voitures['title'].str.replace('‒', '-')

    # une annonce n'a pas d'année : on met '0' devant pour garder le même format partout
    sans_annee = ~df_voitures['title'].str[:4].str.isnumeric().fillna(False).astype(bool)
    df_voitures.loc[sans_annee, 'title'] = '0 ' + df_voitures['title']

    # '2010 Dacia Sandero' -> 3 colonnes
    df_voitures[['year', 'brand', 'model']] = df_voitures['title'].str.split(' ', n=2, expand=True)

    # Land Rover est une marque en deux mots
    land = df_voitures['brand'] == 'Land'
    df_voitures.loc[land, 'brand'] = 'Land Rover'
    df_voitures.loc[land, 'model'] = df_voitures['model'].str.replace('Rover ', '', n=1, regex=False)

    # 'CFA 2 200 000' et '160 000 km' -> nombres ('Négociable' devient une valeur manquante)
    for col in ['price', 'mileage']:
        chiffres = (df_voitures[col].str.replace('CFA', '', regex=False).str.replace('km', '', regex=False)
                    .str.replace(' ', '', regex=False).str.replace('\xa0', '', regex=False).str.strip())
        df_voitures[col] = pd.to_numeric(chiffres, errors='coerce')

    df_voitures['year'] = df_voitures['year'].astype('int')

    # 0 = non renseigné, puis médiane comme dans le cours
    for col in ['year', 'mileage']:
        df_voitures[col] = df_voitures[col].replace(0, float('nan'))
    for col in ['year', 'price', 'mileage']:
        df_voitures[col] = df_voitures[col].fillna(df_voitures[col].median()).astype('int')

    return df_voitures.drop(columns=['title'])


def nettoyer_motos(df_motos, seuil_prix=50000):
    """seuil_prix : en dessous, le prix n'est pas un vrai prix (remplacé par la médiane du même type)."""
    df_motos = df_motos.copy()
    # les annonces qui apparaissent deux fois
    df_motos = df_motos.drop_duplicates(subset=['ref']).reset_index(drop=True)

    # 'Honda X-ADV 2024' : le dernier mot est l'année, le premier est la marque
    mots = df_motos['title'].str.split()
    df_motos['year'] = mots.str[-1]
    df_motos['brand'] = mots.str[0].str.upper()
    df_motos['model'] = mots.str[1:-1].str.join(' ')

    # le site écrit 0 quand l'année est inconnue : on la laisse vide
    df_motos['year'] = pd.to_numeric(df_motos['year'], errors='coerce').replace(0, float('nan'))

    # '3 700 000 F CFA' -> 3700000 (on garde seulement les chiffres ; 'NC' devient une valeur manquante)
    df_motos['price'] = pd.to_numeric(df_motos['price'].str.replace(r'\D', '', regex=True), errors='coerce')

    # un prix sous le seuil n'est pas un vrai prix : médiane du même type (Motos ou Scooters)
    df_motos.loc[df_motos['price'] < seuil_prix, 'price'] = float('nan')
    mediane_type = df_motos.groupby('type')['price'].transform('median')
    df_motos['price'] = df_motos['price'].fillna(mediane_type).fillna(df_motos['price'].median()).astype('int')

    df_motos['photos'] = pd.to_numeric(df_motos['photos'], errors='coerce').fillna(0).astype('int')
    df_motos['district'] = df_motos['district'].str.replace(',', '', regex=False).str.title()

    # plus de la moitié des kilométrages sont vides : on supprime la colonne
    return df_motos.drop(columns=['km', 'title'])


TEMP = ["tmax_maxmax", "tmax_minmax", "tmin_maxmin", "tmin_minmin"]


def nettoyer_climat(df_climat):
    df_climat = df_climat.copy()
    # un seul nom par station
    df_climat['station'] = df_climat['station'].replace({
        'Kedougou': 'Kédougou', 'Linguere': 'Linguère', 'Ranerou': 'Ranérou', 'Thies': 'Thiès',
        'Tamba': 'Tambacounda', 'Stlouis': 'Saint Louis'})

    # convertir les variables ('NP' = Non Parvenu devient une valeur manquante)
    for col in TEMP:
        df_climat[col] = pd.to_numeric(df_climat[col].astype(str).str.replace(',', '.', regex=False),
                                       errors='coerce')

    # les valeurs invraisemblables (fautes de frappe dans les PDF) deviennent manquantes
    df_climat.loc[df_climat['tmax_minmax'] < 12, 'tmax_minmax'] = float('nan')
    df_climat.loc[df_climat['tmin_maxmin'] > 35, 'tmin_maxmin'] = float('nan')

    # remplacer par la médiane de toutes les stations du même mois
    for col in TEMP:
        mediane = df_climat.groupby(['year', 'month'])[col].transform('median')
        df_climat[col] = df_climat[col].fillna(mediane)
    return df_climat


NETTOYAGE = {"livres": nettoyer_livres, "voitures": nettoyer_voitures,
             "motos": nettoyer_motos, "climat": nettoyer_climat}
SCRAPERS = {"livres": scrape_books, "voitures": scrape_cars, "motos": scrape_motos}


# ============================================================================ 5. BASE DE DONNÉES SQLITE
TABLES = ["livres", "voitures", "motos", "climat"]


def ecrire_table(df, table):
    """Remplace la table `table` de mes_donnees.db par le DataFrame df (comme dans le notebook)."""
    connexion = sqlite3.connect(DB_PATH)
    if table == "voitures":      # table créée à la main avec CREATE TABLE puis INSERT (comme dans le cours)
        curseur = connexion.cursor()
        curseur.execute('DROP TABLE IF EXISTS voitures')
        curseur.execute('''CREATE TABLE voitures (price INTEGER, mileage INTEGER, gearbox TEXT, region TEXT,
                           year INTEGER, brand TEXT, model TEXT)''')
        lignes = df[['price', 'mileage', 'gearbox', 'region', 'year', 'brand', 'model']]
        curseur.executemany('INSERT INTO voitures VALUES (?,?,?,?,?,?,?)',
                            list(lignes.itertuples(index=False, name=None)))
        connexion.commit()
    else:                        # les autres tables avec to_sql
        df.to_sql(table, connexion, index=False, if_exists='replace')
    connexion.close()


def lire(table):
    """Lit une table. DataFrame vide si la base ou la table n'existe pas encore."""
    if not DB_PATH.exists():
        return pd.DataFrame()
    connexion = sqlite3.connect(DB_PATH)
    try:
        return pd.read_sql_query(f'SELECT * FROM {table}', connexion)
    except Exception:
        return pd.DataFrame()
    finally:
        connexion.close()


def compter():
    """Nombre de lignes de chaque table."""
    return {t: len(lire(t)) for t in TABLES}


def sauver_source(table, df_propre):
    """Écrit le CSV nettoyé (ex. livres.csv) dans le dossier du projet ET la table SQL."""
    df_propre.to_csv(DOSSIER / f"{table}.csv", index=False)
    ecrire_table(df_propre, table)
