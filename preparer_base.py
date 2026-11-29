"""preparer_base.py — construit la base de données `mes_donnees.db` à partir des fichiers de ce dossier.

Usage :  python preparer_base.py

  - livres.csv, voitures.csv, motos.csv : produits par le notebook (à copier dans ce dossier) ;
  - climat.csv : produit par le notebook ; s'il n'existe pas, il est reconstruit depuis les PDF
    du dossier Bulletin/ (avec climat_brut.csv, les données brutes).
Les tables sont : livres, voitures, motos, climat.
"""
import pandas as pd

from outils import (DB_PATH, DOSSIER, DOSSIER_BULLETINS, SOURCES, compter, ecrire_table,
                    nettoyer_climat, scrape_bulletins)


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()                      # on repart d'une base vide

    
    fichier_climat = DOSSIER / "climat.csv"
    if fichier_climat.exists():
        climat = pd.read_csv(fichier_climat)
    elif DOSSIER_BULLETINS.exists():
        brut = scrape_bulletins()
        brut.to_csv(DOSSIER / "climat_brut.csv", index=False)
        climat = nettoyer_climat(brut)
        climat.to_csv(fichier_climat, index=False)
    else:
        climat = None
    if climat is not None:
        ecrire_table(climat, "climat")
        print(f"climat      : {len(climat)} lignes")
    else:
        print("climat      : ni climat.csv ni dossier Bulletin/ -> table vide")

    
    for table in ("livres", "voitures", "motos"):
        fichier = DOSSIER / f"{table}.csv"
        if fichier.exists():
            df = pd.read_csv(fichier)
            ecrire_table(df, table)
            print(f"{table:<12}: {len(df)} lignes")
        else:
            print(f"{table:<12}: {fichier.name} absent ({SOURCES[table]}) -> table vide")

    print("\nContenu de mes_donnees.db :", compter())


if __name__ == "__main__":
    main()
