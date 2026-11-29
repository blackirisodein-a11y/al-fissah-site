# Pages dédiées EN ANGLAIS (29/11/2026) — mêmes six pages que lang/pages_dediees.py (français), mêmes clés.
#
# Textes repris des traductions anglaises déjà publiées sur le site (lang/en.py : programmes, tarifs, FAQ ;
# testimonials_en.py : témoignages traduits avec l'accord de l'école) et des règles de la plateforme
# (professeur du même sexe, bilan du mois aux parents). Rien d'inventé.
#
# SLUG : adresse anglaise de chaque page (https://al-fissah.com/en/<slug>.html) ; la clé reste l'adresse
# française. Les articles de l'école sont en français : pas de « À lire aussi » ici.

SLUG = {
    'cours-coran-enfants': 'quran-classes-for-kids',
    'cours-coran-adultes': 'quran-classes-for-adults',
    'cours-arabe-enfants': 'arabic-classes-for-kids',
    'cours-arabe-adultes': 'arabic-classes-for-adults',
    'cours-lecture-arabe': 'arabic-reading-course',
    'cours-mutun': 'mutun-memorisation',
}

COMMUN = dict(
    crumb_prog="Programmes",
    essai="Book a free trial lesson (30 min)",
    insc="Enrol",
    tarifs_h2="Prices",
    tarifs_p="A session lasts 4 weeks and is renewable. You choose the number of hours per week: "
             "<b>€28</b> for 1 h per week, €48 for 2 h, €72 for 3 h, up to €168 for 7 h. "
             "10% discount from two enrolments in the same family.",
    tarifs_lien="All plans",
    avis_h2="What our students say",
    avis_lien="Read all testimonials",
    faq_h2="Frequently asked questions",
    autres_h2="Our other online classes",
    note_b="Not sure yet?",
    note_p="Start with a free 30-minute trial lesson, with no commitment and no payment details.",
    deroulement_h2="How a lesson works",
    deroulement="""<p>Lessons take place live, in a virtual classroom built into the student area: at lesson time, the student and the teacher connect and interact orally, in writing and by screen sharing.</p>
<p>After each lesson, the student area gathers the teacher's remarks, homework and grades. You need a stable Internet connection, a computer (or a tablet), a headset and a microphone; using a smartphone is strongly discouraged.</p>""",
)

Q_ESSAI = ("Is there a trial lesson?", "<p>Yes, a free 30-minute trial lesson. The trial is completely free and with no commitment.</p>")
Q_PREREQUIS = ("Is any particular level required?", "<p>No particular level is required: all levels are accepted, from beginner to advanced.</p>")
Q_SESSION = ("How long does a session last?", "<p>A session lasts 4 weeks and is renewable. Not to be confused with the level: the level is the book studied, which generally takes more than 4 weeks depending on the student.</p>")
Q_LANGUE = ("What language are the lessons in?", "<p>In Arabic: it is a method of 100% immersion in the Arabic language. Our teachers are Egyptian and trained to teach non-Arabic speakers; the programmes were designed specifically for non-Arabic speakers.</p>")
Q_CORAN_GROUPE = ("Can the Quran be studied in a group?", "<p>No: the Quran is studied one-to-one only.</p>")
Q_30MIN = ("Can I study for 30 minutes?", "<p>Yes, 30-minute sessions are possible, for the Quran only.</p>")
Q_MATERIEL = ("What equipment is needed?", "<p>A stable Internet connection, a computer, a headset and a microphone. The virtual classrooms work on Windows, Mac and tablets; using a smartphone is strongly discouraged.</p>")
Q_LIVRES = ("Are the books provided?", "<p>No: books and materials are not provided on enrolment. Order them at <a href=\"https://livres.al-fissah.com\">livres.al-fissah.com</a>; the administration guides you according to your level.</p>")
Q_DUO = ("Can two people study together?", "<p>Yes, for the Arabic language: you enrol directly as a pair. The price is €4.50 per student per hour, i.e. €36 for a session of 1 h per week for two people.</p>")

PAGES = {
 'cours-coran-enfants': dict(
    titre="Online Quran classes for kids",
    title="Online Quran classes for kids, one-to-one with a teacher — Al-Fissah",
    desc="Online Quran classes for kids: live and one-to-one with a qualified teacher, from 30 minutes, with parent follow-up. Free 30-minute trial lesson.",
    lead="A qualified teacher, live and one-to-one, so your child learns and memorises the Book of Allah at their own pace, with rigorous follow-up.",
    faits=["One-to-one lessons", "From 30 minutes", "All levels", "Teacher of the same gender"],
    prog='coran', insc='programme=coran',
    sections=[
      ("A real Quran school at home", """<p>Al-Fissah offers one-to-one Quran lessons for children, suited to beginners and more advanced students alike. The main goal is to enable the student to memorise the Book of Allah, with programmes carefully designed and selected by the school.</p>
<p>The teachers are qualified and experienced in teaching the Book of Allah. Every student studies with a teacher of the same gender.</p>"""),
      ("Sessions suited to your child's age", """<p>The Quran is studied one-to-one only: the teacher moves at your child's pace. For younger children, 30-minute sessions are possible; one-hour sessions remain the basis of all plans.</p>
<p>Your child does not yet read Arabic with ease? The <a href="arabic-reading-course.html">easy method to master reading</a> helps them gain fluency and accuracy, to approach reading the Quran with more confidence.</p>"""),
      ("Parents follow everything", """<p>Rigorous follow-up is at the heart of the school: the “You – Us – Teacher” relationship. In the student area, you follow your child's progress, the teacher's remarks, homework and grades, and check the timetable live. Every month, parents receive by e-mail a report of what was covered.</p>"""),
    ],
    temoignages=[6, 4, 8],
    faq=[Q_ESSAI, Q_30MIN, Q_CORAN_GROUPE, Q_PREREQUIS, Q_SESSION, Q_MATERIEL],
 ),
 'cours-coran-adultes': dict(
    titre="Online Quran classes for adults",
    title="Online Quran classes for adults, with a teacher — Al-Fissah",
    desc="Online Quran classes for adults, beginners or advanced: live and one-to-one with a qualified teacher, at your own pace. Free 30-minute trial lesson.",
    lead="Learn and memorise the Quran live with a qualified teacher, in one-to-one lessons, at your own pace and on your own schedule.",
    faits=["One-to-one lessons", "From 30 minutes", "Beginners and advanced", "Teacher of the same gender"],
    prog='coran', insc='programme=coran',
    sections=[
      ("Memorise the Book of Allah with a teacher", """<p>Al-Fissah's one-to-one Quran lessons are also for adults, beginners and advanced alike. The main goal is memorising the Book of Allah, with programmes carefully designed and selected by the school. Concrete results are at stake.</p>
<p>The teachers are qualified and experienced in teaching the Book of Allah. Every student studies with a teacher of the same gender.</p>"""),
      ("At your own pace", """<p>As the lesson is one-to-one, it follows your progress. You choose the number of hours per week, from 1 h to 7 h; 30-minute sessions are possible for the Quran.</p>
<p>Is your Arabic reading still slow or hesitant? The <a href="arabic-reading-course.html">easy method to master reading</a> helps you gain fluency, speed and accuracy, to read the Quran with greater ease.</p>"""),
      ("Rigorous follow-up", """<p>After each lesson, you find the teacher's remarks, homework and grades in the student area. The school can be reached at a dedicated address, and your requests (postponing a lesson, a pause…) are made from your account.</p>"""),
    ],
    temoignages=[6, 8, 4],
    faq=[Q_ESSAI, Q_30MIN, Q_CORAN_GROUPE, Q_PREREQUIS, Q_SESSION, Q_MATERIEL],
 ),
 'cours-arabe-enfants': dict(
    titre="Online Arabic classes for kids",
    title="Online Arabic classes for kids aged 5 to 18 — Al-Fissah",
    desc="Online Arabic classes for kids aged 5 to 18: “Arabic in our children's hands”, 12 textbooks with audio, 100% Arabic immersion, parent follow-up.",
    lead="Make your child an Arabic speaker: a programme designed for non-Arabic speakers aged 5 to 18, live with a native Arabic teacher, 100% in Arabic.",
    faits=["Children aged 5 to 18", "12 textbooks with audio", "100% Arabic immersion", "Teacher of the same gender"],
    prog='arabe-enfants', insc='programme=arabe-enfants',
    sections=[
      ("“Arabic in our children's hands”", """<p>The reference programme for non-Arabic-speaking children aged 5 to 18. Developed by an elite of academics specialised in teaching non-Arabic speakers, it consists of 12 textbooks with audio for every lesson, pictures, colours, dialogues and exercises.</p>
<p>An exam at the end of each book validates moving up to the next level.</p>"""),
      ("Total immersion, without French or English", """<p>Lessons take place exclusively in Arabic. Your child works on listening and speaking, the two skills that allow a non-Arabic speaker to progress best and in turn become an Arabic speaker. The teachers are native Arabic speakers trained to teach non-Arabic speakers; every student studies with a teacher of the same gender.</p>"""),
      ("You, us and the teacher", """<p>In the student area, parents follow progress, the teacher's remarks, homework and grades, and check the timetable live. Every month, they receive by e-mail a report of what was covered. Several children? 10% discount from two enrolments in the same family.</p>"""),
    ],
    temoignages=[22, 3, 2],
    faq=[Q_ESSAI, Q_PREREQUIS, Q_LANGUE, Q_SESSION, Q_LIVRES, Q_MATERIEL],
 ),
 'cours-arabe-adultes': dict(
    titre="Online Arabic classes for adults",
    title="Online Arabic classes for adults, one-to-one or in pairs — Al-Fissah",
    desc="Online Arabic classes for adults, complete beginners welcome: “Arabic in your hands”, 10 levels, 100% Arabic immersion, speaking first. Free trial.",
    lead="Been learning for a while but still not speaking Arabic? Speaking and comprehension come first, live with a native Arabic teacher.",
    faits=["Complete beginners welcome", "10 levels", "One-to-one or in pairs", "Teacher of the same gender"],
    prog='arabe-adultes', insc='programme=arabe-adultes',
    sections=[
      ("“Arabic in your hands”", """<p>A series for non-Arabic-speaking adults, written by the same authors as “Arabic in our children's hands”: 8 textbooks divided into 10 levels within the school, with pictures, dialogues, a simple style, exercises and audio for every lesson.</p>
<p>An exam at the end of each book validates moving up to the next level (70% to pass).</p>"""),
      ("Speak and understand", """<p>The school focuses first on your speaking and comprehension, so that you are able to hold a conversation. Lessons take place exclusively in Arabic, from the first level: listening, speaking, understanding, without French or English. The teachers are native Arabic speakers trained to teach non-Arabic speakers; every student studies with a teacher of the same gender.</p>"""),
      ("Alone or as a pair", """<p>You progress at your own pace in one-to-one lessons, from 1 h to 7 h per week, or as a pair with the person of your choice (€4.50 per student per hour, i.e. €36 for a session of 1 h per week for two).</p>"""),
    ],
    temoignages=[7, 5, 0],
    faq=[Q_ESSAI, Q_PREREQUIS, Q_LANGUE, Q_DUO, Q_SESSION, Q_LIVRES],
 ),
 'cours-lecture-arabe': dict(
    titre="Online Arabic reading course",
    title="Online Arabic reading course: read fluently, up to the Quran — Al-Fissah",
    desc="You can decipher Arabic but slowly? An online course to read with fluency, speed and accuracy, and approach reading the Quran with ease. Free trial lesson.",
    lead="You can already decipher, but your reading is still slow or hesitant? A progressive method to read Arabic fluently, up to reading the Quran.",
    faits=["Fluency", "Speed", "Accuracy", "Teacher of the same gender"],
    prog='lecture', insc='programme=lecture',
    sections=[
      ("The easy method to master reading", """<p>This programme is designed for people who have already acquired the basics of reading Arabic but wish to perfect it. Some students can read, but their reading remains slow, hesitant or still contains errors: the method helps them progress step by step, thanks to structured learning.</p>
<p>The programme notably helps to:</p>
<ul><li>improve reading fluency;</li><li>gradually increase reading speed;</li><li>correct frequent errors;</li><li>develop more accurate and natural reading;</li><li>strengthen the student's confidence;</li><li>read Arabic texts with greater ease.</li></ul>"""),
      ("To read the Quran with ease", """<p>This programme is particularly suited to those who want to prepare to approach reading the Quran, books and various Arabic texts with more ease. It naturally continues with <a href="quran-classes-for-adults.html">Quran classes for adults</a> or <a href="quran-classes-for-kids.html">for kids</a>.</p>"""),
      ("You can't read yet?", """<p>The school's Arabic programmes start from the alphabet and welcome complete beginners, with no prerequisite: see the <a href="arabic-classes-for-kids.html">Arabic classes for kids</a> and the <a href="arabic-classes-for-adults.html">Arabic classes for adults</a>. Every student studies with a teacher of the same gender.</p>"""),
    ],
    temoignages=[1, 22, 3],
    faq=[Q_ESSAI,
         ("Who is this programme for?", "<p>For people who have already acquired the basics of reading Arabic and want to perfect it: slow, hesitant reading or reading with errors.</p>"),
         ("I can't read Arabic at all: is it for me?", "<p>Start with an Arabic language programme instead: they begin from the alphabet and welcome complete beginners. The trial lesson lets us assess your level.</p>"),
         Q_SESSION, Q_MATERIEL],
 ),
 'cours-mutun': dict(
    titre="Online Mutūn memorisation",
    title="Online Mutūn memorisation with a teacher, in 5 levels — Al-Fissah",
    desc="Memorise the texts of Islamic knowledge online: 5 progressive levels (creed, hadith, fiqh, Arabic grammar, foundations), with a teacher's guidance.",
    lead="A progressive 5-level course to learn and memorise the main Islamic texts, with a teacher's guidance.",
    faits=["5 levels", "Classical texts", "With a teacher", "Teacher of the same gender"],
    prog='mutun', insc='programme=mutun',
    tarifs="The price of this programme is not published on the site: <a href=\"contact.html\">contact the administration</a> to find out.",
    sections=[
      ("A progressive course", """<p>This programme is for learning and memorising the main Islamic texts. Organised in 5 levels, it allows the student to progress gradually in the study of creed, hadith, fiqh, the Arabic language and other Islamic sciences. Each level includes a selection of texts suited to the student's progress, to be memorised with a teacher's guidance.</p>"""),
      ("The texts of the 5 levels", """<p><b>Level 1</b> — The Nullifiers of Islam (Nawāqid al-Islām); The Four Principles; The Three Fundamental Principles and their proofs; The Forty Hadith of an-Nawawī.</p>
<p><b>Level 2</b> — Al-Bayqūniyyah (hadith terminology); Tuhfat al-Atfāl (rules of Tajwīd); Conditions, pillars and obligations of prayer; Kitāb at-Tawhīd.</p>
<p><b>Level 3</b> — The poem of Abū Ishāq al-Ilbīrī; Al-Ājurrūmiyyah (introduction to grammar); Al-‘Aqīdah al-Wāsitiyyah.</p>
<p><b>Level 4</b> — Al-Waraqāt (foundations of jurisprudence); Ar-Rahbiyyah (rules of inheritance); Al-‘Aqīdah at-Tahāwiyyah.</p>
<p><b>Level 5</b> — Bulūgh al-Marām (hadith of legal rulings); Zād al-Mustaqni‘ (jurisprudence); Alfiyyat Ibn Mālik (Arabic grammar).</p>"""),
      ("A school with no affiliation", """<p>The Al-Fissah school specialises in teaching the Arabic language, the Quran and its various subjects. It has no political affiliation. Every student studies with a teacher of the same gender.</p>"""),
    ],
    temoignages=[],
    faq=[Q_ESSAI,
         ("How many levels does the programme have?", "<p>Five levels, each with a selection of texts suited to the student's progress.</p>"),
         ("Which subjects are studied?", "<p>Creed, hadith, fiqh, the Arabic language and other Islamic sciences.</p>"),
         Q_SESSION, Q_MATERIEL],
 ),
}

ORDRE = ['cours-coran-enfants', 'cours-coran-adultes', 'cours-arabe-enfants', 'cours-arabe-adultes', 'cours-lecture-arabe', 'cours-mutun']

ACCUEIL = dict(
    kick="Our classes", h2="Our online classes", p="Live with a teacher, for children and adults.",
    cartes={'cours-coran-enfants': ("Quran for kids", "One-to-one, from 30 minutes"),
            'cours-coran-adultes': ("Quran for adults", "Beginners and advanced"),
            'cours-arabe-enfants': ("Arabic for kids", "Ages 5 to 18, 12 textbooks"),
            'cours-arabe-adultes': ("Arabic for adults", "Speaking first"),
            'cours-lecture-arabe': ("Arabic reading", "Fluency and accuracy"),
            'cours-mutun': ("Mutūn memorisation", "5 levels, with a teacher")},
    lien="Discover",
)
