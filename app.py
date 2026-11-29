import unicodedata

import pandas as pd
import plotly.express as px
import streamlit as st

from outils import (DOSSIER, MAX_PAGES, NETTOYAGE, SCRAPERS, SOURCES, compter, lire,
                    sauver_source, scrape_bulletins)


KOBO_URL = "https://ee.kobotoolbox.org/x/r8t070gq"
GOOGLE_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSdUE5qWKK2hiX17V1tzgrdaIGmCoc-5d1OnxuxOlZnskCjBIw/viewform"


st.set_page_config(page_title="MY DATA APP", layout="wide")


MARINE = "#14213d"
MARINE_CLAIR = "#24365e"
MARRON = "#b08968"
MARRON_CLAIR = "#d9c2a3"
CREME = "#f6f0e6"
CREME_FONCE = "#ebe1d1"
PALETTE = [MARINE, "#8b5e34", "#3d5a99", "#b08968", "#5b6b8c", "#6b4423", "#2b3f6b", "#a47c4f"]

st.markdown(f"""
<style>
html, body, [class*="css"], .stApp {{ font-family: 'Segoe UI', Helvetica, Arial, sans-serif; }}
.stApp {{ background: {CREME}; color: {MARINE}; }}
header[data-testid="stHeader"] {{ background: {CREME}; }}
header[data-testid="stHeader"] * {{ color: {MARINE}; }}

/* Titres */
h1, h2, h3 {{ font-family: Georgia, 'Times New Roman', serif; font-weight: 600; color: {MARINE}; }}
h1 {{ font-size: 2rem; border-bottom: 1px solid {MARINE}; padding-bottom: 10px; }}
h2, h3 {{ font-size: 1.25rem; }}

/* Menu latéral */
[data-testid="stSidebar"] {{ background: {MARINE}; }}
[data-testid="stSidebar"] * {{ color: {CREME} !important; }}
[data-testid="stSidebar"] h1 {{ font-size: 1.2rem; border-bottom: 1px solid {MARRON}; letter-spacing: 1px;
    text-transform: uppercase; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{ padding: 8px 4px; border-bottom: 1px solid {MARINE_CLAIR}; }}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ color: {MARRON_CLAIR} !important; }}

/* En-tête d'accueil : simple, sans dégradé */
.entete {{ border-bottom: 1px solid {MARINE}; padding: 6px 0 18px 0; margin-bottom: 22px; }}
.entete h1 {{ border: none; padding: 0; margin: 0 0 6px 0; font-size: 2.4rem; }}
.entete p {{ margin: 0; color: {MARINE_CLAIR}; font-size: 1.02rem; }}

/* Chiffres : à plat, juste un filet */
div[data-testid="stMetric"] {{ background: transparent; border: none; border-top: 2px solid {MARRON};
    border-radius: 0; padding: 10px 0 4px 0; box-shadow: none; }}
div[data-testid="stMetric"] label, div[data-testid="stMetric"] p {{ color: {MARINE_CLAIR}; font-size: .9rem; }}
div[data-testid="stMetricValue"] {{ color: {MARINE}; font-family: Georgia, serif; }}

/* Boutons : rectangulaires, unis */
.stButton > button, .stDownloadButton > button, .stLinkButton > a {{
    background: {MARINE}; color: {CREME}; border: 1px solid {MARINE}; border-radius: 0; padding: 6px 18px; }}
.stButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover {{
    background: {CREME}; color: {MARINE}; border-color: {MARINE}; }}
.stButton > button[kind="primary"] {{ background: {MARRON}; border-color: {MARRON}; color: {MARINE}; }}
.stButton > button[kind="primary"]:hover {{ background: {CREME}; color: {MARINE}; border-color: {MARRON}; }}

/* Onglets */
.stTabs [data-baseweb="tab-list"] {{ gap: 4px; border-bottom: 1px solid {MARRON_CLAIR}; }}
.stTabs [data-baseweb="tab"] {{ color: {MARINE_CLAIR}; padding: 8px 16px; }}
.stTabs [aria-selected="true"] {{ color: {MARINE}; font-weight: 600; }}
.stTabs [data-baseweb="tab-highlight"] {{ background-color: {MARINE}; height: 2px; }}

/* Blocs d'information, tableaux */
div[data-testid="stAlert"] {{ background: {CREME_FONCE}; color: {MARINE}; border-radius: 0; }}
div[data-testid="stExpander"] {{ background: transparent; border: 1px solid {MARRON_CLAIR}; border-radius: 0; }}
div[data-testid="stDataFrame"] {{ border: 1px solid {MARRON_CLAIR}; }}
hr {{ border-color: {MARRON_CLAIR}; }}

/* Lisibilité : texte foncé partout dans la zone principale */
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] [data-testid="stCaptionContainer"] {{ color: {MARINE}; }}
[data-testid="stMain"] details summary, [data-testid="stMain"] details summary * {{ color: {MARINE}; }}
.stTabs [data-baseweb="tab"], .stTabs [data-baseweb="tab"] p {{ color: {MARINE}; opacity: 1; }}

[data-baseweb="select"] > div {{ background: #ffffff; border: 1px solid {MARRON}; border-radius: 0; }}
[data-baseweb="select"] * {{ color: {MARINE}; }}
[data-baseweb="tag"] {{ background: {MARINE}; border-radius: 0; }}
[data-baseweb="tag"] * {{ color: {CREME}; }}
[data-baseweb="popover"] li, [data-baseweb="popover"] ul {{ background: #ffffff; color: {MARINE}; }}
[data-baseweb="popover"] li:hover {{ background: {CREME_FONCE}; }}

[data-testid="stSlider"] p, [data-testid="stSlider"] span, [data-testid="stSlider"] div {{ color: {MARINE}; }}
[data-testid="stThumbValue"] {{ color: {MARINE}; font-weight: 600; }}
/* Texte des boutons */
[data-testid="stMain"] .stButton > button p,
[data-testid="stMain"] .stDownloadButton > button p,
[data-testid="stMain"] .stLinkButton > a p {{ color: {CREME}; }}
[data-testid="stMain"] .stButton > button:hover p,
[data-testid="stMain"] .stDownloadButton > button:hover p,
[data-testid="stMain"] .stLinkButton > a:hover p {{ color: {MARINE}; }}
[data-testid="stMain"] .stButton > button[kind="primary"] p {{ color: {MARINE}; }}
</style>
""", unsafe_allow_html=True)



def graphique(fig):
    fig.update_layout(template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                      colorway=PALETTE, font=dict(family="Segoe UI, Helvetica, Arial, sans-serif", color=MARINE, size=13),
                      title_font=dict(family="Georgia, serif", size=16, color=MARINE),
                      legend=dict(font=dict(color=MARINE), title_font=dict(color=MARINE)),
                      hoverlabel=dict(bgcolor="#ffffff", font=dict(color=MARINE)),
                      coloraxis_colorbar=dict(tickfont=dict(color=MARINE), title_font=dict(color=MARINE)),
                      margin=dict(l=20, r=20, t=60, b=20))
    fig.update_xaxes(gridcolor=CREME_FONCE, linecolor=MARINE, tickfont=dict(color=MARINE),
                     title_font=dict(color=MARINE))
    fig.update_yaxes(gridcolor=CREME_FONCE, linecolor=MARINE, tickfont=dict(color=MARINE),
                     title_font=dict(color=MARINE))
    try:
        st.plotly_chart(fig, width="stretch")
    except TypeError:                      # anciennes versions de Streamlit
        st.plotly_chart(fig, use_container_width=True)


def tableau(df, **kw):
    try:
        st.dataframe(df, width="stretch", **kw)
    except TypeError:
        st.dataframe(df, use_container_width=True, **kw)


@st.cache_data(ttl=30, show_spinner=False)
def table_sql(table):
    return lire(table)


def plage(label, serie, key):
    """Curseur de plage ; renvoie None s'il n'y a qu'une seule valeur (Streamlit refuse min = max)."""
    serie = serie.dropna()
    if serie.empty or serie.min() == serie.max():
        return None
    return st.slider(label, serie.min().item(), serie.max().item(),
                     (serie.min().item(), serie.max().item()), key=key)


def fmt(x, unite=""):
    return "–" if pd.isna(x) else f"{x:,.0f}".replace(",", " ") + unite


MOIS = {"janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
        "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12}


def numero_mois(nom):
    """'Février' ou 'fevrier' -> 2."""
    sans_accent = "".join(c for c in unicodedata.normalize("NFD", str(nom).lower())
                          if unicodedata.category(c) != "Mn")
    return MOIS.get(sans_accent.strip())



def accueil():
    st.markdown('<div class="entete"><h1>MY DATA APP</h1>'
                '<p>Collecte de données par web scraping, nettoyage, base de données SQL et visualisation.</p></div>',
                unsafe_allow_html=True)
    st.write("Scraper : lancer une collecte sur le nombre de pages de votre choix, ou lire les bulletins météo PDF.")
    st.write("Télécharger : récupérer les données brutes, non nettoyées.")
    st.write("Dashboard : explorer les données nettoyées de chaque source.")
    st.write("Évaluation : donner son avis avec les formulaires Kobo et Google Forms.")
    st.subheader("Contenu de la base de données")
    nb = compter()
    for col, (cle, nom) in zip(st.columns(len(SOURCES)), SOURCES.items()):
        col.metric(nom, f"{nb.get(cle, 0):,}".replace(",", " "))
    if sum(nb.values()) == nb.get("climat", 0):
        st.info("Les tables livres, voitures et motos sont vides : exécutez le notebook, copiez ses fichiers "
                "`livres.csv`, `voitures.csv` et `motos.csv` dans ce dossier, puis lancez "
                "`python preparer_base.py` (ou utilisez la page Scraper).")



def scraper():
    st.title("Scraper des données")
    limite_app = {"livres": 5, "voitures": 13, "motos": 10}   # le serveur gratuit est lent
    conseil = {
        "livres": "20 livres par page ; chaque livre = 1 page détail visitée (environ 20 s par page).",
        "voitures": "20 annonces par page, 13 pages au total sur le site.",
        "motos": "20 annonces par page, 55 pages au total sur le site.",
    }
    source = st.selectbox("Source de données", list(SOURCES), format_func=SOURCES.get)

    if source == "climat":
        st.write("Les bulletins du dossier `Bulletin/` sont lus avec **pdfplumber** : tableau de la page 8, "
                 "année lue dans le nom du dossier et mois dans le nom du fichier.")
        if st.button("Lire les bulletins", type="primary"):
            with st.spinner("Lecture des PDF…"):
                brut = scrape_bulletins()
                st.session_state["resultat"] = (source, brut, NETTOYAGE[source](brut))
    else:
        max_app = limite_app[source]
        nb_pages = st.slider("Nombre de pages à scraper", 1, max_app, min(2, max_app))
        st.caption(f"{conseil[source]} Collecte complète ({MAX_PAGES[source]} pages) : utilisez le notebook.")
        if st.button("Lancer le scraping", type="primary"):
            try:
                with st.spinner("Collecte en cours… (quelques dizaines de secondes)"):
                    brut = SCRAPERS[source](nb_pages=nb_pages)
                    propre = NETTOYAGE[source](brut) if len(brut) else brut
                if len(brut) == 0:
                    st.error("Aucune donnée récupérée : site inaccessible ou structure de page modifiée.")
                else:
                    st.session_state["resultat"] = (source, brut, propre)
            except Exception as e:                       # erreur réseau, nettoyage…
                st.error(f"Échec du scraping : {e}")

    res = st.session_state.get("resultat")
    if res and res[0] == source:
        _, brut, propre = res
        st.success(f"{len(propre)} lignes collectées.")
        t1, t2 = st.tabs(["Données nettoyées", "Données brutes"])
        with t1:
            tableau(propre)
            st.download_button("Télécharger (CSV nettoyé)", propre.to_csv(index=False).encode("utf-8-sig"),
                               f"{source}.csv", "text/csv")
        with t2:
            tableau(brut)
            st.download_button("Télécharger (CSV brut)", brut.to_csv(index=False).encode("utf-8-sig"),
                               f"{source}_brut.csv", "text/csv")
        if st.button("Enregistrer dans la base (remplace la table)"):
            sauver_source(source, propre)
            if source == "climat":
                brut.to_csv(DOSSIER / "climat_brut.csv", index=False)
            st.cache_data.clear()
            st.success(f"Enregistré dans `{source}.csv` et dans la base. Contenu : {compter()}")



def telecharger():
    st.title("Données brutes (non nettoyées)")
    st.write("Exports **Web Scraper** (extension Chrome, scraping no-code) pour les sites web, et extraction "
             "**pdfplumber** brute pour les bulletins météo (colonnes year et month ajoutées).")
    fichiers = {
        "Books to Scrape (Web Scraper)": "livres_webscraper.csv",
        "Gaaraas (Web Scraper)": "voitures_webscraper.csv",
        "Dakar-Auto (motos et scooters) (Web Scraper)": "motos_webscraper.csv",
        "Bulletins météo (pdfplumber, brut)": "climat_brut.csv",
    }
    for titre, nom in fichiers.items():
        st.subheader(titre)
        chemin = DOSSIER / nom
        if not chemin.exists():
            st.info(f"Fichier `{nom}` absent : exportez-le depuis Web Scraper et déposez-le dans le dossier du projet.")
            continue
        df = pd.read_csv(chemin, dtype=str)
        st.caption(f"{len(df)} lignes · {len(df.columns)} colonnes")
        tableau(df.head(10))
        st.download_button(f"Télécharger {nom}", chemin.read_bytes(), nom, "text/csv", key=nom)


def vide(table):
    st.info(f"La table « {SOURCES[table]} » est vide. Copiez `{table}.csv` dans le dossier puis lancez "
            "`python preparer_base.py`, ou utilisez la page Scraper.")


def dashboard():
    st.title("Dashboard : données nettoyées")
    st.caption("Chaque onglet est indépendant. Les données viennent de la base SQL.")
    onglets = st.tabs([SOURCES[s] for s in ("livres", "voitures", "motos", "climat")])

    with onglets[0]:
        d = table_sql("livres")
        if d.empty:
            vide("livres")
        else:
            choix = st.multiselect("Catégories", sorted(d["category"].dropna().unique()), key="l_cat")
            prix = plage("Prix (£)", d["price"].astype(float), "l_prix")
            f = d if prix is None else d[d["price"].between(*prix)]
            if choix:
                f = f[f["category"].isin(choix)]
            c = st.columns(4)
            c[0].metric("Livres", fmt(len(f)))
            c[1].metric("Prix moyen", f"£{f['price'].mean():.2f}" if len(f) else "–")
            c[2].metric("Note moyenne", f"{f['note'].mean():.2f} / 5" if len(f) else "–")
            c[3].metric("En stock", f"{100 * f['instock'].str.lower().eq('in stock').mean():.0f} %" if len(f) else "–")
            g1, g2 = st.columns(2)
            with g1:
                top = f.groupby("category")["price"].mean().sort_values(ascending=False).head(15).reset_index()
                graphique(px.bar(top, x="price", y="category", orientation="h",
                                 title="Prix moyen par catégorie (top 15)", labels={"price": "Prix moyen (£)", "category": ""}))
            with g2:
                n = f["note"].value_counts().sort_index().reset_index()
                n.columns = ["note", "livres"]
                graphique(px.bar(n, x="note", y="livres", title="Répartition des notes"))
            g3, g4 = st.columns(2)
            with g3:
                graphique(px.histogram(f, x="price", nbins=30, title="Distribution des prix (£)"))
            with g4:
                nb = f["category"].value_counts().head(15).reset_index()
                nb.columns = ["category", "livres"]
                graphique(px.bar(nb, x="livres", y="category", orientation="h", title="Catégories les plus fournies"))
            with st.expander("Voir les données"):
                tableau(f.drop(columns=["description"], errors="ignore"))

    with onglets[1]:
        d = table_sql("voitures")
        if d.empty:
            vide("voitures")
        else:
            marques = d["brand"].value_counts().index.tolist()
            choix = st.multiselect("Marques", marques, key="v_marque")
            annees = plage("Année", d["year"], "v_annee")
            f = d if not choix else d[d["brand"].isin(choix)]
            if annees is not None:
                f = f[f["year"].between(*annees)]
            c = st.columns(4)
            c[0].metric("Annonces", fmt(len(f)))
            c[1].metric("Prix médian", fmt(f["price"].median(), " FCFA"))
            c[2].metric("Kilométrage médian", fmt(f["mileage"].median(), " km"))
            c[3].metric("Année médiane", fmt(f["year"].median()))
            g1, g2 = st.columns(2)
            with g1:
                t = f["brand"].value_counts().head(12).reset_index()
                t.columns = ["brand", "annonces"]
                graphique(px.bar(t, x="annonces", y="brand", orientation="h", title="Marques les plus fréquentes"))
            with g2:
                graphique(px.scatter(f, x="year", y="price", color="gearbox", hover_data=["brand", "model"],
                                     title="Prix selon l'année", labels={"price": "Prix (FCFA)"}))
            g3, g4 = st.columns(2)
            with g3:
                b = f["gearbox"].value_counts().reset_index()
                b.columns = ["gearbox", "annonces"]
                graphique(px.pie(b, names="gearbox", values="annonces", title="Type de boîte de vitesses"))
            with g4:
                r = f["region"].value_counts().head(10).reset_index()
                r.columns = ["region", "annonces"]
                graphique(px.bar(r, x="annonces", y="region", orientation="h", title="Régions de vente"))
            graphique(px.scatter(f, x="mileage", y="price", color="brand", title="Prix selon le kilométrage",
                                 labels={"price": "Prix (FCFA)", "mileage": "Kilométrage (km)"}))
            with st.expander("Voir les données"):
                tableau(f)

    
    with onglets[2]:
        d = table_sql("motos")
        if d.empty:
            vide("motos")
        else:
            c1, c2 = st.columns(2)
            types = c1.multiselect("Type", sorted(d["type"].dropna().unique()), key="m_type")
            etats = c2.multiselect("État", sorted(d["state"].dropna().unique()), key="m_etat")
            f = d
            if types:
                f = f[f["type"].isin(types)]
            if etats:
                f = f[f["state"].isin(etats)]
            c = st.columns(4)
            c[0].metric("Annonces", fmt(len(f)))
            c[1].metric("Prix médian", fmt(f["price"].median(), " FCFA"))
            c[2].metric("Photos (moy.)", fmt(f["photos"].mean()))
            c[3].metric("Marques", fmt(f["brand"].nunique()))
            g1, g2 = st.columns(2)
            with g1:
                t = f["brand"].value_counts().head(12).reset_index()
                t.columns = ["brand", "annonces"]
                graphique(px.bar(t, x="annonces", y="brand", orientation="h", title="Marques les plus fréquentes"))
            with g2:
                m = (f.groupby("brand").filter(lambda x: len(x) >= 3).groupby("brand")["price"].median()
                     .sort_values(ascending=False).head(12).reset_index())
                graphique(px.bar(m, x="price", y="brand", orientation="h",
                                 title="Prix médian par marque (≥ 3 annonces)", labels={"price": "FCFA"}))
            g3, g4 = st.columns(2)
            with g3:
                r = f.groupby(["type", "state"]).size().reset_index(name="annonces")
                graphique(px.bar(r, x="type", y="annonces", color="state", barmode="group", title="Type et état"))
            with g4:
                v = f["city"].value_counts().head(10).reset_index()
                v.columns = ["city", "annonces"]
                graphique(px.bar(v, x="annonces", y="city", orientation="h", title="Villes (top 10)"))
            graphique(px.scatter(f, x="year", y="price", color="type", hover_data=["brand", "model"],
                                 title="Prix selon l'année", labels={"price": "Prix (FCFA)"}))
            with st.expander("Voir les données"):
                tableau(f)

    with onglets[3]:
        d = table_sql("climat")
        if d.empty:
            vide("climat")
        else:
            MESURES = {"tmax_maxmax": "Tmax maximale du mois (°C)", "tmax_minmax": "Tmax minimale du mois (°C)",
                       "tmin_maxmin": "Tmin maximale du mois (°C)", "tmin_minmin": "Tmin minimale du mois (°C)"}
            d = d.assign(mois_num=d["month"].map(numero_mois))
            d["periode"] = d["year"].astype(str) + "-" + d["mois_num"].fillna(0).astype(int).astype(str).str.zfill(2)
            c1, c2, c3 = st.columns(3)
            annees = c1.multiselect("Année", sorted(d["year"].unique()), default=sorted(d["year"].unique()), key="b_an")
            stations = c2.multiselect("Stations", sorted(d["station"].unique()), key="b_st")
            mesure = c3.selectbox("Mesure", list(MESURES), format_func=MESURES.get, key="b_me")
            f = d[d["year"].isin(annees)]
            if stations:
                f = f[f["station"].isin(stations)]
            c = st.columns(4)
            c[0].metric("Lignes", fmt(len(f)))
            c[1].metric("Stations", fmt(f["station"].nunique()))
            c[2].metric("Mois couverts", fmt(f["periode"].nunique()))
            c[3].metric(MESURES[mesure].split(" (")[0] + " (moy.)", "–" if f.empty else f"{f[mesure].mean():.1f} °C")
            if f.empty:
                st.warning("Aucune donnée avec ces filtres.")
            else:
                moy = f.groupby("periode")[mesure].mean().reset_index()
                graphique(px.line(moy, x="periode", y=mesure, markers=True,
                                  title=f"{MESURES[mesure]} : moyenne des stations par mois",
                                  labels={mesure: "°C", "periode": "Mois"}))
                g1, g2 = st.columns(2)
                with g1:
                    piv = f.pivot_table(index="station", columns="periode", values=mesure)
                    graphique(px.imshow(piv, aspect="auto", color_continuous_scale=["#f1e6d3", "#c9a77c", "#7a5230", MARINE],
                                        title=f"{MESURES[mesure]} par station et par mois"))
                with g2:
                    par = f.groupby("station")[mesure].mean().sort_values().reset_index()
                    graphique(px.bar(par, x=mesure, y="station", orientation="h", title="Moyenne par station",
                                     labels={mesure: "°C"}))
                comm = f.groupby(["mois_num", "month", "year"])[mesure].mean().reset_index()
                if comm["year"].nunique() > 1:
                    graphique(px.bar(comm.sort_values("mois_num"), x="month", y=mesure,
                                     color=comm["year"].astype(str), barmode="group",
                                     title="Comparaison entre années (mêmes mois)",
                                     labels={mesure: "°C", "color": "Année", "month": "Mois"}))
            with st.expander("Voir les données"):
                tableau(f.drop(columns=["periode"]))



def evaluation():
    import streamlit.components.v1 as components
    st.title("Évaluer l'application")
    st.write("Merci de remplir l'un des deux formulaires (mêmes questions).")
    c1, c2 = st.columns(2)
    for col, nom, url in ((c1, "KoboToolbox", KOBO_URL), (c2, "Google Forms", GOOGLE_FORM_URL)):
        with col:
            st.subheader(nom)
            if "REMPLACER" in url:
                st.warning(f"Lien {nom} à renseigner en haut de `app.py`.")
            else:
                st.link_button(f"Ouvrir le formulaire {nom}", url)
                with st.expander("Afficher le formulaire ici"):
                    components.iframe(url, height=700, scrolling=True)



PAGES = {"Accueil": accueil, "Scraper": scraper, "Télécharger": telecharger,
         "Dashboard": dashboard, "Évaluation": evaluation}

st.sidebar.title("MY DATA APP")
choix = st.sidebar.radio("Navigation", list(PAGES), label_visibility="collapsed")
PAGES[choix]()
