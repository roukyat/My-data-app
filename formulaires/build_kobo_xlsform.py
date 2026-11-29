"""Génère le XLSForm Kobo du formulaire d'évaluation (forms/kobo_evaluation_application.xlsx).

Import dans KoboToolbox : Projets > Nouveau projet > « Importer un fichier XLSForm ».
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

SORTIE = Path(__file__).with_name("kobo_evaluation_application.xlsx")

ENTETE = ["type", "name", "label", "required", "relevant", "constraint",
          "constraint_message", "appearance", "read_only", "calculation", "hint"]


def q(type_, name, label, required="", relevant="", constraint="", msg="", appearance="",
      read_only="", calculation="", hint=""):
    return [type_, name, label, required, relevant, constraint, msg, appearance,
            read_only, calculation, hint]


ACCORD_HINT = "Indiquez votre degré d’accord avec chaque affirmation."
FORMULE = ('if(${rating} >= 9, "Excellent", if(${rating} >= 7, "Très bon", '
           'if(${rating} >= 5, "Bon", if(${rating} >= 3, "Passable", "Médiocre"))))')

SURVEY = [
    #  Section 1
    q("begin_group", "section_1", "Section 1 : Informations sur l’évaluateur"),
    q("date", "date_evaluation", "Date de l’évaluation", "yes"),
    q("text", "nom", "Votre nom (facultatif)"),
    q("select_one role_list", "role", "Votre rôle / profession", "yes"),
    q("text", "autre_profession", "Autre profession", "yes", "${role} = 'autre'"),
    q("select_one appareil_list", "appareil", "Comment avez-vous accédé à l’application ?", "yes"),
    q("select_one oui_non", "premiere_utilisation", "Est-ce votre première utilisation de l’application ?", "yes"),
    q("select_one nb_fois_list", "nb_utilisations", "Combien de fois l’avez-vous utilisée auparavant ?",
      relevant="${premiere_utilisation} = 'non'"),
    q("end_group", "", ""),
    #Section 2
    q("begin_group", "section_2", "Section 2 : Première impression et interface", hint=ACCORD_HINT),
    q("select_one accord", "interface_attrayante", "L’interface est attrayante et bien conçue", "yes"),
    q("select_one accord", "navigation_facile", "L’application est facile à naviguer", "yes"),
    q("select_one accord", "menus_clairs", "Les menus et les boutons sont clairement libellés", "yes"),
    q("select_one accord", "chargement_rapide", "L’application se charge rapidement", "yes"),
    q("select_one accord", "fonctionne_appareil", "L’application fonctionne bien sur mon appareil", "yes"),
    q("end_group", "", ""),
    #Section 3
    q("begin_group", "section_3", "Section 3 : Fonctionnalités et performances"),
    q("select_multiple fonctionnalites_list", "fonctionnalites_testees",
      "Quelles fonctionnalités avez-vous testées ?", "yes"),
    q("select_one accord", "fonctionnalites_besoins", "Les fonctionnalités répondent à mes besoins", "yes",
      hint=ACCORD_HINT),
    q("select_one accord", "fonctionnalites_faciles", "Les fonctionnalités sont faciles à utiliser", "yes"),
    q("select_one accord", "resultats_precis", "Les résultats fournis sont précis", "yes"),
    q("select_one accord", "efficacite", "L’application m’aide à accomplir mes tâches efficacement", "yes"),
    q("select_one accord", "aide_claire", "Les instructions et l’aide sont claires et utiles", "yes"),
    q("end_group", "", ""),
    # Section 4
    q("begin_group", "section_4", "Section 4 : Problèmes rencontrés"),
    q("select_one oui_non", "problemes", "Avez-vous rencontré des problèmes ou des erreurs ?", "yes"),
    q("select_multiple types_problemes_list", "types_problemes", "Quel(s) type(s) de problème(s) ?",
      relevant="${problemes} = 'oui'"),
    q("text", "description_problemes", "Veuillez décrire le(s) problème(s) en détail",
      relevant="${problemes} = 'oui'", appearance="multiline"),
    q("end_group", "", ""),
    # Section 5
    q("begin_group", "section_5", "Section 5 : Satisfaction globale"),
    q("integer", "rating", "Note globale de l’application", "yes", constraint=". >= 0 and . <= 10",
      msg="La note doit être un entier compris entre 0 et 10.", hint="Entier de 0 à 10."),
    q("text", "niveau_satisfaction", "Niveau de satisfaction", read_only="yes", calculation=FORMULE),
    q("select_one reco_list", "recommandation", "Recommanderiez-vous cette application ?", "yes"),
    q("select_one reutilisation_list", "reutilisation", "Utiliseriez-vous cette application à nouveau ?", "yes"),
    q("end_group", "", ""),
    # Section 6
    q("begin_group", "section_6", "Section 6 : Suggestions d’amélioration"),
    q("text", "points_forts", "Quels sont les principaux points forts de cette application ?", "yes",
      appearance="multiline"),
    q("text", "ameliorations", "Qu’est-ce qui pourrait être amélioré ?", "yes", appearance="multiline"),
    q("text", "fonctionnalites_manquantes", "Quelles fonctionnalités manquantes aimeriez-vous voir ajoutées ?",
      appearance="multiline"),
    q("text", "commentaires", "Commentaires ou suggestions supplémentaires", appearance="multiline"),
    q("end_group", "", ""),
    # Note finale
    q("note", "remerciement", "Merci pour votre précieux retour ! Vos commentaires nous aideront "
      "à améliorer l’application."),
]

CHOICES = [["list_name", "name", "label"]]


def liste(nom, valeurs):
    for cle, lib in valeurs:
        CHOICES.append([nom, cle, lib])


liste("role_list", [("etudiant", "Étudiant"), ("enseignant", "Enseignant"), ("chercheur", "Chercheur"),
                    ("analyste", "Analyste de données"), ("developpeur", "Développeur"),
                    ("chef_projet", "Chef de projet"), ("autre", "Autre")])
liste("appareil_list", [("ordinateur", "Ordinateur"), ("tablette", "Tablette"), ("smartphone", "Smartphone")])
liste("oui_non", [("oui", "Oui"), ("non", "Non")])
liste("nb_fois_list", [("2_3", "2 à 3 fois"), ("4_5", "4 à 5 fois"), ("plus_5", "Plus de 5 fois")])
liste("accord", [("pas_du_tout", "Tout à fait en désaccord"), ("desaccord", "En désaccord"),
                 ("neutre", "Neutre"), ("accord", "D’accord"), ("tout_a_fait", "Tout à fait d’accord")])
liste("fonctionnalites_list", [("scraping", "Collecte (scraping) de données"), ("telechargement", "Téléchargement"),
                               ("formulaire", "Remplissage du formulaire"), ("dashboard", "Tableau de bord des données")])
liste("types_problemes_list", [("chargement", "Erreur de chargement"), ("affichage", "Problème d’affichage"),
                               ("fonction_ko", "Fonctionnalité non fonctionnelle"), ("perte_donnees", "Perte de données"),
                               ("lenteur", "Performance lente"), ("interface_confuse", "Interface confuse"),
                               ("autre", "Autre")])
liste("reco_list", [("oui_sans_hesiter", "Oui, sans hésiter"), ("oui_probablement", "Oui, probablement"),
                    ("peut_etre", "Peut-être"), ("probablement_pas", "Probablement pas"), ("non", "Non")])
liste("reutilisation_list", [("oui_regulierement", "Oui, régulièrement"), ("oui_occasionnellement", "Oui, occasionnellement"),
                             ("peut_etre", "Peut-être"), ("probablement_pas", "Probablement pas"), ("non", "Non")])

SETTINGS = [["form_title", "form_id", "default_language", "version"],
            ["Évaluation de l’application web", "evaluation_application_web", "French (fr)", "1"]]


def ecrire(ws, lignes):
    for ligne in lignes:
        ws.append(ligne)
    for c in ws[1]:
        c.font = Font(name="Arial", bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F6FEB")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name="Arial")
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = min(
            60, max(12, max(len(str(c.value or "")) for c in col) + 2))
    ws.freeze_panes = "A2"


def main() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "survey"
    ecrire(ws, [ENTETE, *SURVEY])
    ecrire(wb.create_sheet("choices"), CHOICES)
    ecrire(wb.create_sheet("settings"), SETTINGS)
    wb.save(SORTIE)
    print("Écrit :", SORTIE)


if __name__ == "__main__":
    main()
