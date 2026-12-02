# Pages dédiées (29/11/2026, référencement) — en français seulement.
#
# La Search Console montrait les recherches « cours coran en ligne », « école coranique enfant »,
# « cours d'arabe pour enfant en ligne »… en 25ᵉ–50ᵉ position : la vitrine n'avait qu'une page
# « Programmes » pour tout. Une page par recherche, avec UNIQUEMENT des faits déjà publiés sur le
# site (lang/fr.py : programmes, tarifs, FAQ ; testimonials.py : témoignages réels) et les règles
# de la plateforme (professeur du même sexe, bilan du mois aux parents). Rien d'inventé.
#
# Chaque page : titre et description visés, faits, sections (h2 + HTML), témoignages (indices de
# TESTI), questions fréquentes (affichées ET balisées FAQPage), programme de la fiche Course
# (`prog`, même grille de prix que la page Tarifs), paramètre d'inscription.

COMMUN = dict(
    crumb_prog="Programmes",
    essai="Réserver un cours d'essai gratuit (30 min)",
    insc="S'inscrire",
    tarifs_h2="Tarifs",
    tarifs_p="Une session dure 4 semaines, renouvelable. Vous choisissez le nombre d'heures par semaine : "
             "<b>28 €</b> pour 1 h par semaine, 48 € pour 2 h, 72 € pour 3 h, jusqu'à 168 € pour 7 h. "
             "Réduction de 10 % à partir de deux inscriptions dans une même famille.",
    tarifs_lien="Toutes les formules",
    avis_h2="Ils témoignent",
    avis_lien="Lire tous les témoignages",
    faq_h2="Questions fréquentes",
    autres_h2="Nos autres cours en ligne",
    note_b="Pas encore décidé ?",
    note_p="Commencez par un cours d'essai gratuit de 30 minutes, sans engagement et sans moyen de paiement.",
    deroulement_h2="Comment se passe un cours",
    deroulement="""<p>Les cours se déroulent en direct, dans une salle de classe virtuelle intégrée à l'espace étudiant : à l'heure du cours, l'élève et le professeur s'y connectent et échangent à l'oral, à l'écrit et par partage d'écran.</p>
<p>Après chaque cours, l'espace étudiant réunit les remarques du professeur, les devoirs et les notes. Il faut une connexion Internet stable, un ordinateur (ou une tablette), un casque et un micro ; le smartphone est fortement déconseillé.</p>""",
)

# Questions communes (textes repris de la FAQ du site)
Q_ESSAI = ("Y a-t-il un cours d'essai ?", "<p>Oui, un cours d'essai gratuit de 30 minutes. L'essai est totalement gratuit et sans engagement.</p>")
Q_PREREQUIS = ("Faut-il un niveau particulier ?", "<p>Aucun niveau particulier n'est requis : tous les niveaux sont acceptés, du débutant au niveau avancé.</p>")
Q_SESSION = ("Combien de temps dure une session ?", "<p>Une session dure 4 semaines, renouvelable. À ne pas confondre avec le niveau : le niveau est le livre étudié, qui dure en général plus de 4 semaines selon l'élève.</p>")
Q_LANGUE = ("En quelle langue se déroulent les cours ?", "<p>En arabe : c'est une méthode d'immersion à 100 % dans la langue arabe. Nos professeurs sont égyptiens et ont été formés à enseigner aux non-arabophones ; les programmes ont été conçus spécialement pour les non-arabophones.</p>")
Q_CORAN_GROUPE = ("Peut-on étudier le Coran en groupe ?", "<p>Non : le Coran s'étudie uniquement en cours individuel.</p>")
Q_30MIN = ("Peut-on étudier 30 minutes ?", "<p>Oui, des séances de 30 minutes sont possibles, pour le Coran seulement.</p>")
Q_MATERIEL = ("Quel matériel faut-il ?", "<p>Une connexion Internet stable, un ordinateur, un casque et un micro. Les classes virtuelles sont compatibles Windows, Mac et tablettes ; l'utilisation d'un smartphone est fortement déconseillée.</p>")
Q_LIVRES = ("Les livres sont-ils fournis ?", "<p>Non : les livres et supports ne sont pas fournis lors de l'inscription. Ils sont à commander sur <a href=\"https://livres.al-fissah.com\">livres.al-fissah.com</a> ; l'administration vous guide selon votre niveau.</p>")
Q_DUO = ("Peut-on étudier à deux ?", "<p>Oui, pour la langue arabe : vous vous inscrivez directement en binôme. Le prix est de 4,50 € par élève et par heure, soit 36 € la session d'1 h par semaine pour deux personnes.</p>")

PAGES = {
 'cours-coran-enfants': dict(
    titre="Cours de Coran en ligne pour enfants",
    title="Cours de Coran en ligne pour enfants, en individuel — Al-Fissah",
    desc="Cours de Coran en ligne pour enfants : en direct et en individuel avec un professeur diplômé, dès 30 minutes, suivi des parents. Cours d'essai gratuit de 30 min.",
    lead="Un professeur diplômé, en direct et en individuel, pour que votre enfant apprenne et mémorise le Livre d'Allah à son rythme, avec un suivi rigoureux.",
    faits=["Cours individuels", "Dès 30 minutes", "Tous niveaux", "Professeur du même sexe"],
    prog='coran', insc='programme=coran',
    sections=[
      ("Une véritable école de Coran à la maison", """<p>Al-Fissah propose des cours individuels de Coran pour les enfants, adaptés aux débutants comme aux élèves plus avancés. L'objectif principal est de permettre à l'élève de mémoriser le Livre d'Allah, avec des programmes soigneusement conçus et sélectionnés par l'école.</p>
<p>Les professeurs sont diplômés et expérimentés dans l'enseignement du Livre d'Allah. Chaque élève étudie avec un professeur du même sexe.</p>"""),
      ("Des séances adaptées à l'âge de l'enfant", """<p>Le Coran s'étudie uniquement en individuel : le professeur avance au rythme de votre enfant. Pour les plus jeunes, des séances de 30 minutes sont possibles ; les séances d'une heure restent la base de toutes les formules.</p>
<p>Votre enfant ne lit pas encore l'arabe avec aisance ? La « méthode facile pour maîtriser la lecture » l'aide à gagner en fluidité et en précision, pour aborder la lecture du Coran plus sereinement.</p>"""),
      ("Les parents suivent tout", """<p>Le suivi rigoureux est au cœur de l'école : la relation « Vous – Nous – Professeur ». Depuis l'espace étudiant, vous suivez l'avancement de votre enfant, les remarques du professeur, les devoirs et les notes, et vous consultez le planning en direct. Chaque mois, les parents reçoivent par e-mail un bilan de ce qui a été travaillé.</p>"""),
    ],
    temoignages=[6, 4, 8],
    faq=[Q_ESSAI, Q_30MIN, Q_CORAN_GROUPE, Q_PREREQUIS, Q_SESSION, Q_MATERIEL],
 ),
 'cours-coran-adultes': dict(
    titre="Cours de Coran en ligne pour adultes",
    title="Cours de Coran en ligne pour adultes, avec professeur — Al-Fissah",
    desc="Cours de Coran en ligne pour adultes, débutants ou avancés : en direct et en individuel avec un professeur diplômé, à votre rythme. Cours d'essai gratuit de 30 min.",
    lead="Apprenez et mémorisez le Coran en direct avec un professeur diplômé, en cours individuel, à votre rythme et selon vos horaires.",
    faits=["Cours individuels", "Dès 30 minutes", "Débutants et avancés", "Professeur du même sexe"],
    prog='coran', insc='programme=coran',
    sections=[
      ("Mémoriser le Livre d'Allah avec un professeur", """<p>Les cours individuels de Coran d'Al-Fissah s'adressent aussi aux adultes, débutants comme avancés. L'objectif principal est la mémorisation du Livre d'Allah, avec des programmes soigneusement conçus et sélectionnés par l'école. Des résultats concrets sont à la clé.</p>
<p>Les professeurs sont diplômés et expérimentés dans l'enseignement du Livre d'Allah. Chaque élève étudie avec un professeur du même sexe.</p>"""),
      ("À votre rythme", """<p>Le cours étant individuel, il suit votre progression. Vous choisissez le nombre d'heures par semaine, de 1 h à 7 h ; des séances de 30 minutes sont possibles pour le Coran.</p>
<p>Votre lecture de l'arabe est encore lente ou hésitante ? La « méthode facile pour maîtriser la lecture » vous aide à gagner en fluidité, en rapidité et en précision, pour lire le Coran avec davantage d'aisance.</p>"""),
      ("Un suivi rigoureux", """<p>Après chaque cours, vous retrouvez dans l'espace étudiant les remarques du professeur, les devoirs et les notes. L'école reste joignable par une adresse dédiée, et vos demandes (report, pause…) se font depuis votre compte.</p>"""),
    ],
    temoignages=[6, 8, 4],
    faq=[Q_ESSAI, Q_30MIN, Q_CORAN_GROUPE, Q_PREREQUIS, Q_SESSION, Q_MATERIEL],
 ),
 'cours-arabe-enfants': dict(
    titre="Cours d'arabe en ligne pour enfants",
    title="Cours d'arabe en ligne pour enfants de 5 à 18 ans — Al-Fissah",
    desc="Cours d'arabe en ligne pour enfants de 5 à 18 ans : « L'arabe entre les mains de nos enfants », 12 manuels avec audio, immersion 100 % arabe, suivi des parents.",
    lead="Faites de votre enfant un arabophone : un programme conçu pour les non-arabophones de 5 à 18 ans, en direct avec un professeur arabophone, 100 % en arabe.",
    faits=["Enfants de 5 à 18 ans", "12 manuels avec audio", "Immersion 100 % arabe", "Professeur du même sexe"],
    prog='arabe-enfants', insc='programme=arabe-enfants',
    sections=[
      ("« L'arabe entre les mains de nos enfants »", """<p>Le programme de référence pour les enfants non-arabophones de 5 à 18 ans. Élaboré par une élite d'académiciens spécialistes de l'enseignement aux non-arabophones, il se compose de 12 manuels accompagnés d'audio pour chaque leçon, avec des images, des couleurs, des dialogues et des exercices.</p>
<p>Un examen à la fin de chaque livre valide le passage au niveau supérieur.</p>"""),
      ("Immersion totale, sans français ni anglais", """<p>Les cours se déroulent exclusivement en arabe. Votre enfant travaille l'écoute et le parler, les deux compétences qui permettent à un non-arabophone d'avancer au mieux et de devenir à son tour arabophone. Les professeurs sont arabophones et formés à l'enseignement aux non-arabophones ; chaque élève étudie avec un professeur du même sexe.</p>"""),
      ("Vous, nous et le professeur", """<p>Depuis l'espace étudiant, les parents suivent l'avancement, les remarques du professeur, les devoirs et les notes, et consultent le planning en direct. Chaque mois, ils reçoivent par e-mail un bilan de ce qui a été travaillé. Plusieurs enfants ? Réduction de 10 % à partir de deux inscriptions dans une même famille.</p>"""),
    ],
    temoignages=[22, 3, 2],
    faq=[Q_ESSAI, Q_PREREQUIS, Q_LANGUE, Q_SESSION, Q_LIVRES, Q_MATERIEL],
 ),
 'cours-arabe-adultes': dict(
    titre="Cours d'arabe en ligne pour adultes",
    title="Cours d'arabe en ligne pour adultes, en individuel ou en binôme — Al-Fissah",
    desc="Cours d'arabe en ligne pour adultes, grands débutants acceptés : « L'arabe entre tes mains », 10 niveaux, immersion 100 % arabe, priorité à l'oral. Essai gratuit.",
    lead="Vous apprenez depuis un moment mais vous ne parlez toujours pas l'arabe ? Priorité à l'oral et à la compréhension, en direct avec un professeur arabophone.",
    faits=["Grands débutants acceptés", "10 niveaux", "Individuel ou binôme", "Professeur du même sexe"],
    prog='arabe-adultes', insc='programme=arabe-adultes',
    sections=[
      ("« L'arabe entre tes mains »", """<p>Une série destinée aux adultes non-arabophones, conçue par les mêmes auteurs que « L'arabe entre les mains de nos enfants » : 8 manuels divisés en 10 niveaux au sein de l'école, avec des images, des dialogues, un style simple, des exercices et l'audio de chaque leçon.</p>
<p>Un examen à la fin de chaque livre valide le passage au niveau supérieur (70 % pour passer).</p>"""),
      ("Parler et comprendre", """<p>L'école insiste en priorité sur votre oral et votre compréhension, afin que vous soyez apte à tenir une conversation. Les cours se déroulent exclusivement en arabe, dès le premier niveau : écouter, parler, comprendre, sans français ni anglais. Les professeurs sont arabophones et formés à l'enseignement aux non-arabophones ; chaque élève étudie avec un professeur du même sexe.</p>"""),
      ("Seul ou à deux", """<p>Vous progressez à votre rythme en cours individuel, de 1 h à 7 h par semaine, ou en binôme avec la personne de votre choix (4,50 € par élève et par heure, soit 36 € la session d'1 h par semaine pour deux).</p>"""),
    ],
    temoignages=[7, 5, 0],
    faq=[Q_ESSAI, Q_PREREQUIS, Q_LANGUE, Q_DUO, Q_SESSION, Q_LIVRES],
 ),
 # 29/11/2026, seconde série : la lecture (« apprendre l'arabe coranique en ligne », 43ᵉ) et les Mutûn.
 'cours-lecture-arabe': dict(
    titre="Cours de lecture de l'arabe en ligne",
    title="Cours de lecture de l'arabe en ligne : lire avec fluidité, jusqu'au Coran — Al-Fissah",
    desc="Vous déchiffrez l'arabe mais lentement ? Cours en ligne pour lire avec fluidité, rapidité et précision, et aborder la lecture du Coran avec aisance. Essai gratuit.",
    lead="Vous savez déjà déchiffrer, mais votre lecture reste lente ou hésitante ? Une méthode progressive pour lire l'arabe avec fluidité, jusqu'à la lecture du Coran.",
    faits=["Fluidité", "Rapidité", "Précision", "Professeur du même sexe"],
    prog='lecture', insc='programme=lecture',
    sections=[
      ("La méthode facile pour maîtriser la lecture", """<p>Ce programme est conçu pour les personnes qui ont déjà acquis les bases de la lecture arabe, mais qui souhaitent la perfectionner. Certains élèves savent lire, mais leur lecture reste lente, hésitante ou comporte encore des erreurs : la méthode les fait progresser étape par étape, grâce à un apprentissage structuré.</p>
<p>Le programme permet notamment de :</p>
<ul><li>améliorer la fluidité de la lecture ;</li><li>augmenter progressivement la vitesse de lecture ;</li><li>corriger les erreurs fréquentes ;</li><li>développer une lecture plus précise et naturelle ;</li><li>renforcer la confiance de l'élève ;</li><li>lire les textes arabes avec davantage d'aisance.</li></ul>"""),
      ("Pour lire le Coran avec aisance", """<p>Ce programme est particulièrement adapté à ceux qui veulent se préparer à aborder avec plus d'aisance la lecture du Coran, des livres et des différents textes en arabe. Il se complète naturellement par des <a href="cours-coran-adultes.html">cours de Coran pour adultes</a> ou <a href="cours-coran-enfants.html">pour enfants</a>.</p>"""),
      ("Vous ne savez pas encore lire ?", """<p>Les programmes de langue arabe de l'école commencent dès l'alphabet et acceptent les grands débutants, sans aucun prérequis : voir les <a href="cours-arabe-enfants.html">cours d'arabe pour enfants</a> et les <a href="cours-arabe-adultes.html">cours d'arabe pour adultes</a>. Chaque élève étudie avec un professeur du même sexe.</p>"""),
    ],
    temoignages=[1, 22, 3],
    faq=[Q_ESSAI,
         ("À qui s'adresse ce programme ?", "<p>Aux personnes qui ont déjà acquis les bases de la lecture arabe et qui veulent la perfectionner : lecture lente, hésitante ou avec des erreurs.</p>"),
         ("Je ne sais pas du tout lire l'arabe : est-ce pour moi ?", "<p>Commencez plutôt par un programme de langue arabe : ils démarrent dès l'alphabet et acceptent les grands débutants. Le cours d'essai permet d'évaluer votre niveau.</p>"),
         Q_SESSION, Q_MATERIEL],
 ),
 'cours-mutun': dict(
    titre="Mémorisation des Mutûn en ligne",
    title="Mémorisation des Mutûn en ligne avec un professeur, en 5 niveaux — Al-Fissah",
    desc="Mémorisez les textes de la science islamique en ligne : 5 niveaux progressifs (croyance, hadith, fiqh, grammaire arabe, fondements), avec l'accompagnement d'un professeur.",
    lead="Un parcours progressif en 5 niveaux pour apprendre et mémoriser les principaux textes islamiques, avec l'accompagnement d'un professeur.",
    faits=["5 niveaux", "Textes classiques", "Avec professeur", "Professeur du même sexe"],
    prog='mutun', insc='programme=mutun',
    tarifs="Le tarif de ce programme n'est pas publié sur le site : <a href=\"contact.html\">contactez l'administration</a> pour le connaître.",
    sections=[
      ("Un parcours progressif", """<p>Ce programme est destiné à l'apprentissage et à la mémorisation des principaux textes islamiques. Organisé en 5 niveaux, il permet à l'élève d'avancer progressivement dans l'étude de la croyance, du hadith, du fiqh, de la langue arabe et d'autres sciences islamiques. Chaque niveau comprend une sélection de textes adaptés à la progression de l'élève, à mémoriser avec l'accompagnement d'un professeur.</p>"""),
      ("Les textes des 5 niveaux", """<p><b>Niveau 1</b> — Les annulatifs de l'Islam (Nawâqid al-Islâm) ; Les Quatre Principes ; Les Trois Fondements et leurs preuves ; Les Quarante hadiths de An-Nawawî.</p>
<p><b>Niveau 2</b> — La Bayqûniyya (terminologie du hadith) ; Tuhfat al-Atfâl (règles du Tajwîd) ; Conditions, piliers et obligations de la prière ; Kitâb at-Tawhîd.</p>
<p><b>Niveau 3</b> — Le poème d'Abû Ishâq Al-Ilbîrî ; Al-Âjurrûmiyya (introduction à la grammaire) ; Al-‘Aqîda Al-Wâsitiyya.</p>
<p><b>Niveau 4</b> — Al-Waraqât (fondements de la jurisprudence) ; Ar-Rahbiyya (règles de l'héritage) ; Al-‘Aqîda At-Tahâwiyya.</p>
<p><b>Niveau 5</b> — Bulûgh Al-Marâm (hadiths des règles juridiques) ; Zâd Al-Mustaqni‘ (jurisprudence) ; Alfiyya Ibn Mâlik (grammaire arabe).</p>"""),
      ("Une école sans affiliation", """<p>L'école Al-Fissah se spécialise dans l'enseignement de la langue arabe, du Coran et de ses différentes matières. Elle n'a aucune affiliation politique. Chaque élève étudie avec un professeur du même sexe.</p>"""),
    ],
    temoignages=[],
    faq=[Q_ESSAI,
         ("Combien de niveaux compte le programme ?", "<p>Cinq niveaux, chacun avec une sélection de textes adaptés à la progression de l'élève.</p>"),
         ("Quelles matières sont étudiées ?", "<p>La croyance, le hadith, le fiqh, la langue arabe et d'autres sciences islamiques.</p>"),
         Q_SESSION, Q_MATERIEL],
 ),
}

ORDRE = ['cours-coran-enfants', 'cours-coran-adultes', 'cours-arabe-enfants', 'cours-arabe-adultes', 'cours-lecture-arabe', 'cours-mutun']

# « À lire aussi » (29/11/2026) : les articles de l'école (espace étudiant) sur le même sujet. Les articles
# mènent déjà aux pages de cours ; ces liens font le chemin inverse. Adresses relevées sur
# https://etudiant.al-fissah.com/fr/articles — un article dépublié doit être retiré d'ici.
ARTICLES_URL = "https://etudiant.al-fissah.com/fr/articles/"
ARTICLES = {
    'cours':     ("e2dcd611-3cc9-4546-b34d-9ba1b77b15ad", "Comment se passe un cours d'arabe en ligne avec Al-Fissah ?"),
    'programme': ("bab1b02b-5131-478f-bef4-a808b458b359", "Quel programme choisir pour apprendre l'arabe : enfant ou adulte ?"),
    'coran':     ("767bd11e-921d-4b87-a67f-aff3330bcb03", "Apprendre le Coran en ligne : comment ça marche ?"),
    'essai':     ("84a5f337-fe35-4774-85ff-ae5c25e511bc", "Cours d'essai gratuit d'arabe ou de Coran : comment le réserver et s'y préparer ?"),
    'parents':   ("069e6d10-4f71-4f6d-867b-a27d495148c0", "Parents : comment suivre l'apprentissage de l'arabe de votre enfant en ligne ?"),
    'binome':    ("d18296b5-e367-495e-a5ea-b31cacc49909", "Cours d'arabe en ligne en binôme ou en groupe : comment ça marche ?"),
    'ecole':     ("3297f4d9-568a-4a25-b44a-05148a529784", "École coranique en ligne pour enfant : 7 questions à se poser avant de choisir"),
    'non_arabo': ("35f425dc-874b-4c25-bc8c-7d88902da894", "Mon enfant ne parle pas arabe à la maison : peut-il apprendre l'arabe en ligne ?"),
    'commencer': ("42fbb779-e211-4bd1-bd19-f85366358c97", "Arabe ou Coran : par quoi commencer quand on est non-arabophone ?"),
    # 02/12/2026 : articles écrits d'après les recherches Search Console (institut arabe en ligne, arabe coranique)
    'institut':  ("93c6d5d1-de39-4ddf-9041-834f48a842e4", "Comment choisir un institut de langue arabe en ligne : 7 critères"),
    'arabe_coran': ("e439781b-0538-4813-a2ac-9d661b879ace", "Apprendre l'arabe coranique en ligne : par où commencer ?"),
}
A_LIRE = {
    'cours-coran-enfants': ['ecole', 'coran', 'parents'],
    'cours-coran-adultes': ['coran', 'arabe_coran', 'commencer', 'essai'],
    'cours-arabe-enfants': ['non_arabo', 'programme', 'institut', 'parents'],
    'cours-arabe-adultes': ['institut', 'programme', 'cours', 'binome'],
    'cours-lecture-arabe': ['arabe_coran', 'commencer', 'programme'],
    'cours-mutun':         ['essai', 'cours'],
}
A_LIRE_H2 = "À lire aussi"

# Bloc « Nos cours en ligne » de l'accueil (français) : une carte par page dédiée.
ACCUEIL = dict(
    kick="Nos cours", h2="Nos cours en ligne", p="En direct avec un professeur, pour les enfants et les adultes.",
    cartes={'cours-coran-enfants': ("Coran pour enfants", "Individuel, dès 30 minutes"),
            'cours-coran-adultes': ("Coran pour adultes", "Débutants et avancés"),
            'cours-arabe-enfants': ("Arabe pour enfants", "5 à 18 ans, 12 manuels"),
            'cours-arabe-adultes': ("Arabe pour adultes", "Priorité à l'oral"),
            'cours-lecture-arabe': ("Lecture de l'arabe", "Fluidité et précision"),
            'cours-mutun': ("Mémorisation des Mutûn", "5 niveaux, avec professeur")},
    lien="Découvrir",
)

# Page « École de langue arabe en ligne » (29/11/2026, référencement) — en français seulement.
# Recherche visée : « école de langue arabe en ligne » (al-fissah.com en 43ᵉ position, page 5, relevé du
# 29/11/2026). Page d'entrée qui présente l'école et mène aux six pages de cours ci-dessus. Mêmes règles :
# uniquement des faits déjà publiés sur le site. Pas de fiche Course (ce n'est pas un cours) : FAQPage seule.
ECOLE_SLUG = 'ecole-arabe-en-ligne'
ECOLE = dict(
    titre="École de langue arabe en ligne",
    title="École de langue arabe en ligne pour enfants et adultes — Al-Fissah",
    desc="École de langue arabe en ligne : cours en direct avec un professeur arabophone, enfants dès 5 ans et adultes, "
         "immersion 100 % arabe, professeur du même sexe. Essai gratuit de 30 min.",
    lead="Une véritable école arabe à la maison, pour les enfants et les adultes non arabophones : des cours en direct "
         "avec un professeur arabophone formé, en immersion 100 % arabe, et un suivi rigoureux dans votre espace étudiant.",
    faits=["Cours en ligne depuis 2020", "Enfants dès 5 ans et adultes", "Immersion 100 % arabe", "Professeur du même sexe"],
    sections=[
      ("Une vraie école, pas une simple application", """<p>Al-Fissah est une <b>école internationale de langue arabe et de Coran</b> spécialisée dans l'enseignement aux non-arabophones. Chaque élève étudie <b>en direct avec un professeur</b> : arabophone, formé à l'enseignement aux non-arabophones, et du même sexe que l'élève. Pas de vidéos à regarder seul : un enseignant qui vous écoute, vous corrige et vous fait progresser, cours après cours.</p>
<p>Notre objectif : créer une véritable école arabe à la maison, avec une relation <b>Vous – Nous – Professeur</b>. Plus besoin de sortir ni de voyager : l'école vient chez vous, en France comme partout dans le monde.</p>"""),
      ("Quel cours pour vous ?", """<ul>
<li><a href="cours-arabe-enfants.html"><b>Cours d'arabe pour enfants (5 à 18 ans)</b></a> — « L'arabe entre les mains de nos enfants » : 12 manuels avec audio, images, dialogues et exercices.</li>
<li><a href="cours-arabe-adultes.html"><b>Cours d'arabe pour adultes</b></a> — « L'arabe entre tes mains » : 8 manuels en 10 niveaux, priorité à l'oral et à la compréhension. Grands débutants acceptés.</li>
<li><a href="cours-lecture-arabe.html"><b>Cours de lecture de l'arabe</b></a> — pour ceux qui déchiffrent déjà et veulent lire avec fluidité, jusqu'à la lecture du Coran.</li>
<li><a href="cours-coran-enfants.html"><b>Cours de Coran pour enfants</b></a> et <a href="cours-coran-adultes.html"><b>pour adultes</b></a> — avec des professeurs diplômés, expérimentés dans l'enseignement du Livre d'Allah.</li>
<li><a href="cours-mutun.html"><b>Mémorisation des textes (mutûn)</b></a> et <a href="programmes.html#aide-scolaire"><b>aide scolaire</b></a> pour les élèves du primaire.</li>
</ul>"""),
      ("Une méthode : l'immersion totale en arabe", """<p>Les cours se déroulent <b>exclusivement en arabe, dès le premier niveau</b> : écouter, parler, comprendre, sans français ni anglais. C'est ce qui permet à un non-arabophone d'avancer au mieux et de devenir à son tour arabophone.</p>
<p>Nos programmes ont été conçus par des académiciens spécialistes de l'enseignement aux non-arabophones. Un examen à la fin de chaque livre valide le passage au niveau supérieur.</p>"""),
      ("Un suivi comme dans une école", """<p>Après chaque cours, l'espace étudiant réunit les remarques du professeur, les devoirs et les notes. Les parents suivent l'avancement de leurs enfants et consultent le planning en direct ; chaque mois, ils reçoivent par e-mail un bilan de ce qui a été travaillé.</p>"""),
    ],
    tarifs="Les cours sont organisés en <b>sessions de 4 semaines</b>, renouvelables. Vous choisissez le nombre d'heures par semaine : "
           "<b>28 €</b> pour 1 h par semaine, 48 € pour 2 h, 72 € pour 3 h, jusqu'à 168 € pour 7 h. En binôme : 36 € la session "
           "d'1 h par semaine pour deux. Réduction de 10 % à partir de deux inscriptions dans une même famille. "
           "<a href=\"tarifs.html\">Toutes les formules →</a>",
    essai_h2="Commencer : un cours d'essai gratuit",
    essai_p="Le plus simple pour découvrir l'école est de réserver un <b>cours d'essai gratuit de 30 minutes</b>, sans engagement. "
            "Vous rencontrez un professeur et découvrez le déroulement d'un cours ; l'administration vous guide ensuite vers le bon programme.",
    temoignages=[9, 10, 4],
    faq_h2="Questions fréquentes sur l'école en ligne",
    faq=[
      ("Peut-on apprendre l'arabe en ligne en partant de zéro ?", "<p>Oui. Les programmes de langue arabe commencent dès l'alphabet et acceptent les grands débutants, enfants comme adultes, sans aucun prérequis.</p>"),
      ("À partir de quel âge ?", "<p>Le programme pour enfants accueille les élèves de 5 à 18 ans ; les adultes suivent « L'arabe entre tes mains ».</p>"),
      Q_LANGUE,
      ("Mon professeur sera-t-il un homme ou une femme ?", "<p>Chaque élève étudie avec un professeur du même sexe.</p>"),
      ("Les cours sont-ils individuels ?", "<p>Oui, en individuel, de 1 h à 7 h par semaine. La langue arabe peut aussi se suivre en binôme, avec la personne de votre choix.</p>"),
      Q_LIVRES,
      ("Y a-t-il un engagement ?", "<p>Non. Une session dure 4 semaines ; pour arrêter, il suffit d'en faire la demande depuis votre compte au moins 7 jours avant la fin de la session en cours.</p>"),
    ],
    accueil_lien="Tout savoir sur notre école de langue arabe en ligne",
)
