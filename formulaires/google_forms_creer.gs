/**
 * Crée automatiquement le formulaire Google Forms « Évaluation de l’application web »
 * (mêmes questions, sections, obligatoire ou non et logique conditionnelle que le Kobo).
 *
 * MODE D’EMPLOI
 *  1. Allez sur https://script.google.com  >  Nouveau projet.
 *  2. Collez tout ce fichier dans Code.gs, puis cliquez sur ▶ Exécuter (creerFormulaireEvaluation).
 *  3. Autorisez l’accès à Google Forms quand Google le demande.
 *  4. Ouvrez « Journal d’exécution » : vous y trouvez le lien à PUBLIER (répondre) et le lien de MODIFICATION.
 *  5. Copiez le lien « répondre » dans config.py (GOOGLE_FORM_URL).
 *
 * Limite de Google Forms : il n’existe pas de champ calculé. Le « Niveau de satisfaction »
 * est donc expliqué dans l’aide de la note, et se calcule dans Google Sheets (voir le guide).
 */
function creerFormulaireEvaluation() {
  var ACCORD = ['Tout à fait en désaccord', 'En désaccord', 'Neutre', 'D’accord', 'Tout à fait d’accord'];
  var ROLES = ['Étudiant', 'Enseignant', 'Chercheur', 'Analyste de données', 'Développeur', 'Chef de projet', 'Autre'];

  var form = FormApp.create('Évaluation de l’application web');
  form.setDescription('Merci de prendre quelques minutes pour évaluer l’application.');
  form.setConfirmationMessage('Merci pour votre précieux retour ! Vos commentaires nous aideront à améliorer l’application.');
  form.setProgressBar(true);
  form.setShowLinkToRespondAgain(false);

  // --- Fonctions utilitaires --------------------------------------------------------
  function section(titre, aide) {
    var pb = form.addPageBreakItem().setTitle(titre);
    if (aide) { pb.setHelpText(aide); }
    return pb;
  }
  function choixUnique(titre, valeurs, requis) {
    var it = form.addMultipleChoiceItem().setTitle(titre).setRequired(requis);
    if (valeurs) { it.setChoiceValues(valeurs); }
    return it;
  }
  function cases(titre, valeurs, requis) {
    return form.addCheckboxItem().setTitle(titre).setChoiceValues(valeurs).setRequired(requis);
  }
  function texte(titre, requis) {
    return form.addTextItem().setTitle(titre).setRequired(requis);
  }
  function paragraphe(titre, requis) {
    return form.addParagraphTextItem().setTitle(titre).setRequired(requis);
  }
  function echelle(titres) {
    titres.forEach(function (t) { choixUnique(t, ACCORD, true); });
  }

  // --- Section 1 : informations sur l’évaluateur (avec branchements) ----------------
  form.addSectionHeaderItem().setTitle('Section 1 : Informations sur l’évaluateur');
  form.addDateItem().setTitle('Date de l’évaluation').setRequired(true);
  texte('Votre nom (facultatif)', false);
  var role = choixUnique('Votre rôle / profession', null, true);

  var pbAutre = section('Autre profession', 'Section 1 : Informations sur l’évaluateur');
  texte('Autre profession', true);

  var pbAcces = section('Section 1 : Informations sur l’évaluateur (suite)');
  choixUnique('Comment avez-vous accédé à l’application ?', ['Ordinateur', 'Tablette', 'Smartphone'], true);
  var premiere = choixUnique('Est-ce votre première utilisation de l’application ?', null, true);

  var pbFois = section('Utilisations précédentes');
  choixUnique('Combien de fois l’avez-vous utilisée auparavant ?', ['2 à 3 fois', '4 à 5 fois', 'Plus de 5 fois'], false);

  // --- Section 2 : première impression et interface ---------------------------------
  var pb2 = section('Section 2 : Première impression et interface',
                    'Indiquez votre degré d’accord avec chaque affirmation.');
  echelle(['L’interface est attrayante et bien conçue',
           'L’application est facile à naviguer',
           'Les menus et les boutons sont clairement libellés',
           'L’application se charge rapidement',
           'L’application fonctionne bien sur mon appareil']);

  // --- Section 3 : fonctionnalités et performances ----------------------------------
  section('Section 3 : Fonctionnalités et performances');
  cases('Quelles fonctionnalités avez-vous testées ?',
        ['Collecte (scraping) de données', 'Téléchargement', 'Remplissage du formulaire', 'Tableau de bord des données'], true);
  echelle(['Les fonctionnalités répondent à mes besoins',
           'Les fonctionnalités sont faciles à utiliser',
           'Les résultats fournis sont précis',
           'L’application m’aide à accomplir mes tâches efficacement',
           'Les instructions et l’aide sont claires et utiles']);

  // --- Section 4 : problèmes rencontrés (avec branchement) --------------------------
  section('Section 4 : Problèmes rencontrés');
  var probleme = choixUnique('Avez-vous rencontré des problèmes ou des erreurs ?', null, true);

  var pb4b = section('Détail des problèmes rencontrés');
  cases('Quel(s) type(s) de problème(s) ?',
        ['Erreur de chargement', 'Problème d’affichage', 'Fonctionnalité non fonctionnelle', 'Perte de données',
         'Performance lente', 'Interface confuse', 'Autre'], false);
  paragraphe('Veuillez décrire le(s) problème(s) en détail', false);

  // --- Section 5 : satisfaction globale ---------------------------------------------
  var pb5 = section('Section 5 : Satisfaction globale');
  var note = form.addTextItem()
      .setTitle('Note globale de l’application')
      .setHelpText('Entier de 0 à 10. Niveau de satisfaction : 9 à 10 = Excellent · 7 à 8 = Très bon · ' +
                   '5 à 6 = Bon · 3 à 4 = Passable · 0 à 2 = Médiocre.')
      .setRequired(true);
  note.setValidation(FormApp.createTextValidation()
      .setHelpText('Saisissez un nombre entier entre 0 et 10.')
      .requireNumberBetween(0, 10)
      .build());
  choixUnique('Recommanderiez-vous cette application ?',
              ['Oui, sans hésiter', 'Oui, probablement', 'Peut-être', 'Probablement pas', 'Non'], true);
  choixUnique('Utiliseriez-vous cette application à nouveau ?',
              ['Oui, régulièrement', 'Oui, occasionnellement', 'Peut-être', 'Probablement pas', 'Non'], true);

  // --- Section 6 : suggestions d’amélioration ---------------------------------------
  section('Section 6 : Suggestions d’amélioration');
  paragraphe('Quels sont les principaux points forts de cette application ?', true);
  paragraphe('Qu’est-ce qui pourrait être amélioré ?', true);
  paragraphe('Quelles fonctionnalités manquantes aimeriez-vous voir ajoutées ?', false);
  paragraphe('Commentaires ou suggestions supplémentaires', false);

  // --- Branchements (une fois que toutes les sections existent) ---------------------
  role.setChoices(ROLES.map(function (r) {
    return role.createChoice(r, r === 'Autre' ? pbAutre : pbAcces);          // Autre -> « Autre profession »
  }));
  premiere.setChoices([
    premiere.createChoice('Oui', pb2),                                         // Oui -> section 2
    premiere.createChoice('Non', pbFois)                                       // Non -> « Combien de fois ? »
  ]);
  probleme.setChoices([
    probleme.createChoice('Oui', pb4b),                                        // Oui -> détail des problèmes
    probleme.createChoice('Non', pb5)                                          // Non -> section 5
  ]);

  Logger.log('Lien à PUBLIER (répondre) : ' + form.getPublishedUrl());
  Logger.log('Lien de MODIFICATION      : ' + form.getEditUrl());
}
