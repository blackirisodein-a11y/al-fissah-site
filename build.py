# -*- coding: utf-8 -*-
"""Génère le site Al-Fissah dans toutes les langues.

Usage :
  python3 build.py                              toutes les langues
  python3 build.py fr en                        langues choisies
  python3 build.py --site https://exemple.fr    change l'adresse du site
  python3 build.py --preview                    version d'essai : demande à Google
                                                de ne PAS indexer (à utiliser tant que
                                                le site n'est pas sur son adresse finale)

L'adresse est mémorisée dans site.conf : elle sert aux balises canoniques,
au sitemap et au partage sur les réseaux sociaux.
Contenu : lang/fr.py, lang/en.py, lang/ar.py, lang/es.py, lang/de.py
"""
import os, sys, json, re, importlib.util

ROOT = os.path.dirname(os.path.abspath(__file__))
# Image de partage (og:image, twitter:image) et logo des données structurées : servis par le site lui-même
# (assets/img/logo-partage.png, copie de assets/logo.png), adresse absolue sur le domaine canonique (site=).
# Avant le 16/11/2026 : https://al-fissah.com/assets/images/Logo.png (ancien site, appelé à disparaître).
LOGO_PARTAGE = 'assets/img/logo-partage.png'
LOGO_FILE = 'assets/logo-mark.png'                          # calligraphie seule, dans l'en-tête et le pied de page
LOGO_FULL = 'assets/logo.png'                               # logo complet, sur l'écran de chargement
LOGIN = 'https://al-fissah.com/fr/login'
REGISTER = 'https://etudiant.al-fissah.com/fr/inscription'   # 21/11/2026 : l'ancienne adresse /fr/register n'est plus qu'un renvoi
SITE = 'https://al-fissah.com'
PREVIEW = False
# appli_publiee= (site.conf) : boutons Google Play / App Store de l'accueil affichés seulement quand « oui ».
# Tant que les fiches des boutiques ne sont pas publiques, ces liens mènent à une page 404.
APPLI_PUBLIEE = False
APP = ''        # adresse de la plateforme des comptes (site.conf, clé app=) ; vide = pas encore reliée
# 16/11/2026 (école) : trois accès — étudiants (app=), enseignants (app_enseignant=), gestion (app_gestion=).
# Vides = l'accès n'est pas affiché (seul « Se connecter » des étudiants reste).
APP_ENSEIGNANT = ''
APP_GESTION = ''
# 30/11/2026 (campagne Google Ads) : mesure Google, inactive tant que site.conf ne donne pas
# google_tag= (Analytics « G-… ») ou google_ads= (Google Ads « AW-… »). Voir GOOGLE_JS plus bas.
GOOGLE_TAG = ''
GOOGLE_ADS = ''
GOOGLE_GTM = ''   # Tag Manager (« GTM-XXXXXXX »), 01/12/2026 : prioritaire sur google_tag / google_ads
ACCES = {  # libellés des trois accès, par langue
  'fr': ('Espace étudiant', 'Espace enseignant', 'Gestion'),
  'en': ('Student area', 'Teacher area', 'Administration'),
  'ar': ('حساب الطالب', 'حساب المعلم', 'الإدارة'),
  'ru': ('Кабинет ученика', 'Кабинет преподавателя', 'Администрация'),
  'es': ('Espacio del alumno', 'Espacio del profesor', 'Administración'),
  'de': ('Schülerbereich', 'Lehrerbereich', 'Verwaltung'),
}
YEAR = '2026'
MAIL = 'contact@al-fissah.com'
ASSET_VER = '16'
INLINE = '--inline' in sys.argv   # pages autonomes : style, script et logos intégrés   # à incrémenter à chaque modification de style.css ou main.js

# --- adresse du site : site.conf, puis --site / --preview en ligne de commande ---
_conf = os.path.join(ROOT, 'site.conf')
if os.path.exists(_conf):
    for _l in open(_conf, encoding='utf-8'):
        _l = _l.strip()
        if _l.startswith('site='):
            SITE = _l[5:].strip().rstrip('/')
        elif _l.startswith('preview='):
            PREVIEW = _l[8:].strip().lower() in ('1', 'true', 'oui', 'yes')
        elif _l.startswith('appli_publiee='):
            APPLI_PUBLIEE = _l[14:].strip().lower() in ('1', 'true', 'oui', 'yes')
        elif _l.startswith('app='):
            APP = _l[4:].strip().rstrip('/')
        elif _l.startswith('app_enseignant='):
            APP_ENSEIGNANT = _l[15:].strip().rstrip('/')
        elif _l.startswith('app_gestion='):
            APP_GESTION = _l[12:].strip().rstrip('/')
        elif _l.startswith('google_tag='):
            GOOGLE_TAG = _l[11:].strip()
        elif _l.startswith('google_ads='):
            GOOGLE_ADS = _l[11:].strip()
        elif _l.startswith('google_gtm='):
            GOOGLE_GTM = _l[11:].strip()
if '--site' in sys.argv:
    SITE = sys.argv[sys.argv.index('--site') + 1].rstrip('/')
if '--preview' in sys.argv:
    PREVIEW = True
if '--public' in sys.argv:
    PREVIEW = False
LOGO_ABS = f'{SITE}/{LOGO_PARTAGE}'

# ─── Mesure Google (Analytics + Google Ads), 30/11/2026 ─────────────────────────────────────────
# Règles (les mêmes que l'espace étudiant, src/lib/mesure-google.ts de la plateforme) :
#  · identifiant mal recopié = ignoré ; aucun identifiant = rien de tout ceci dans les pages ;
#  · mode « de base » : gtag.js n'est chargé qu'après « Accepter » — sans accord, rien ne part chez Google ;
#  · publicité personnalisée toujours refusée (religion = catégorie sensible pour Google, pas de remarketing) ;
#  · le choix est gardé 6 mois dans le cookie af_mesure sur .al-fissah.com, lu aussi par etudiant.al-fissah.com ;
#  · le clic publicitaire suit le visiteur vers l'espace étudiant (suivi entre domaines, « linker ») ;
#  · conversions : la demande d'essai et l'inscription payée, notées par la plateforme (espace étudiant).
#  · 01/12/2026 — Tag Manager (google_gtm=GTM-…) : s'il est donné, c'est LUI qui est chargé (après « Accepter »
#    seulement), à la place de gtag.js ; les balises (Google Ads, liaison des conversions, deux conversions)
#    sont réglées dans le conteneur. google_tag / google_ads sont alors ignorés : jamais deux balises qui
#    compteraient deux fois. Plus de mesure des clics (clic_essai, clic_contact) : seul l'essentiel est suivi.
if not re.fullmatch(r'G-[A-Z0-9]{4,20}', GOOGLE_TAG):
    GOOGLE_TAG = ''
if not re.fullmatch(r'AW-\d{6,15}', GOOGLE_ADS):
    GOOGLE_ADS = ''
if not re.fullmatch(r'GTM-[A-Z0-9]{4,12}', GOOGLE_GTM):
    GOOGLE_GTM = ''
if GOOGLE_GTM:
    GOOGLE_TAG = GOOGLE_ADS = ''
GOOGLE_ACTIF = bool(GOOGLE_TAG or GOOGLE_ADS or GOOGLE_GTM)
COOKIES = {   # bandeau : texte, « en savoir plus », refuser, accepter, lien du pied de page
  'fr': ("Avec votre accord, Google mesure les visites et quelle annonce vous a amené ici, pour améliorer nos cours (sans publicité personnalisée). Rien n'est envoyé à Google sans votre accord.", "En savoir plus", "Refuser", "Accepter", "Cookies"),
  'en': ("With your consent, Google measures visits and which ad brought you here, to help us improve our classes (no personalised advertising). Nothing is sent to Google without your consent.", "Learn more", "Decline", "Accept", "Cookies"),
  'es': ("Con su consentimiento, Google mide las visitas y qué anuncio le trajo aquí, para mejorar nuestras clases (sin publicidad personalizada). No se envía nada a Google sin su consentimiento.", "Más información", "Rechazar", "Aceptar", "Cookies"),
  'de': ("Mit Ihrer Zustimmung misst Google die Besuche und welche Anzeige Sie hergeführt hat, damit wir unseren Unterricht verbessern können (ohne personalisierte Werbung). Ohne Ihre Zustimmung wird nichts an Google gesendet.", "Mehr erfahren", "Ablehnen", "Akzeptieren", "Cookies"),
  'ru': ("С вашего согласия Google измеряет посещения и то, какая реклама привела вас сюда, чтобы мы улучшали наши занятия (без персонализированной рекламы). Без вашего согласия Google ничего не получает.", "Подробнее", "Отказаться", "Принять", "Файлы cookie"),
  'ar': ("بموافقتكم، تقيس Google الزيارات والإعلان الذي أوصلكم إلينا، لنحسّن دروسنا (دون إعلانات مخصّصة). لا يُرسَل شيء إلى Google دون موافقتكم.", "اعرف المزيد", "أرفض", "أوافق", "ملفات الارتباط"),
}
# Paragraphe « Cookies » des mentions légales quand la mesure Google est active (remplace celui de lang/*.py,
# qui affirme « aucun cookie publicitaire ni de mesure d'audience » — vrai tant que la mesure est coupée).
COOKIES_MENTIONS = {
  'fr': "<p>Avec votre accord seulement (bandeau « Accepter / Refuser »), le site utilise Google Analytics et Google Ads pour mesurer la fréquentation et savoir quelle annonce Google vous a amené jusqu'à une demande d'essai ou une inscription. Ces outils déposent des cookies de mesure de Google ; aucune publicité personnalisée n'est activée. Sans votre accord, rien n'est chargé ni envoyé à Google. Votre choix est gardé 6 mois dans le cookie « af_mesure », commun au site et à l'espace étudiant (etudiant.al-fissah.com) ; vous pouvez le changer à tout moment avec le lien « Cookies » en bas de chaque page.</p><p>Le site utilise aussi le stockage technique strictement nécessaire : la mémoire, le temps de la visite, du fait que l'écran d'ouverture a déjà été vu, et la session de l'espace élève lorsque vous vous connectez. Les polices de caractères sont hébergées sur le site lui-même. Les vignettes des vidéos sont chargées depuis les serveurs de YouTube à leur affichage, ce qui transmet votre adresse IP à YouTube (Google) ; la vidéo elle-même n'est chargée, en mode « nocookie », que lorsque vous cliquez sur le bouton de lecture.</p>",
  'en': "<p>Only with your consent (“Accept / Decline” banner), the website uses Google Analytics and Google Ads to measure visits and to know which Google ad brought you to a trial request or a registration. These tools set Google measurement cookies; no personalised advertising is enabled. Without your consent, nothing is loaded or sent to Google. Your choice is kept for 6 months in the “af_mesure” cookie, shared by the website and the student area (etudiant.al-fissah.com); you can change it at any time with the “Cookies” link at the bottom of every page.</p><p>The website also uses strictly necessary technical storage: remembering, for the duration of the visit, that the opening screen has already been shown, and the student-area session when you log in. Fonts are hosted on the website itself. Video thumbnails are loaded from YouTube's servers when they are displayed, which sends your IP address to YouTube (Google); the video itself is only loaded, in “nocookie” mode, when you click the play button.</p>",
  'es': "<p>Solo con su consentimiento (aviso «Aceptar / Rechazar»), el sitio utiliza Google Analytics y Google Ads para medir las visitas y saber qué anuncio de Google le llevó a una solicitud de clase de prueba o a una inscripción. Estas herramientas instalan cookies de medición de Google; no se activa ninguna publicidad personalizada. Sin su consentimiento, no se carga ni se envía nada a Google. Su elección se conserva 6 meses en la cookie «af_mesure», común al sitio y al espacio del estudiante (etudiant.al-fissah.com); puede cambiarla en cualquier momento con el enlace «Cookies» al pie de cada página.</p><p>El sitio también emplea el almacenamiento técnico estrictamente necesario: recordar, durante la visita, que la pantalla de bienvenida ya se ha mostrado, y la sesión del espacio del estudiante cuando inicia sesión. Las tipografías están alojadas en el propio sitio. Las miniaturas de los vídeos se cargan desde los servidores de YouTube al mostrarse, lo que transmite su dirección IP a YouTube (Google); el vídeo en sí solo se carga, en modo «nocookie», cuando pulsa el botón de reproducción.</p>",
  'de': "<p>Nur mit Ihrer Zustimmung (Banner „Akzeptieren / Ablehnen“) nutzt die Website Google Analytics und Google Ads, um die Besuche zu messen und zu erfahren, welche Google-Anzeige Sie zu einer Anfrage für eine Probestunde oder zu einer Anmeldung geführt hat. Diese Werkzeuge setzen Mess-Cookies von Google; personalisierte Werbung ist nicht aktiviert. Ohne Ihre Zustimmung wird nichts geladen und nichts an Google gesendet. Ihre Wahl wird 6 Monate lang im Cookie „af_mesure“ gespeichert, das die Website und der Schülerbereich (etudiant.al-fissah.com) gemeinsam nutzen; Sie können sie jederzeit über den Link „Cookies“ unten auf jeder Seite ändern.</p><p>Die Website verwendet außerdem die unbedingt erforderliche technische Speicherung: für die Dauer des Besuchs die Information, dass der Startbildschirm bereits gezeigt wurde, sowie die Sitzung des Schülerbereichs, wenn Sie sich anmelden. Die Schriften werden auf der Website selbst gehostet. Die Vorschaubilder der Videos werden beim Anzeigen von den Servern von YouTube geladen, wodurch Ihre IP-Adresse an YouTube (Google) übermittelt wird; das Video selbst wird erst im Modus „nocookie“ geladen, wenn Sie auf die Wiedergabetaste klicken.</p>",
  'ru': "<p>Только с вашего согласия (баннер «Принять / Отказаться») сайт использует Google Analytics и Google Ads, чтобы измерять посещаемость и понимать, какая реклама Google привела вас к заявке на пробный урок или к записи. Эти инструменты устанавливают измерительные cookie Google; персонализированная реклама не включена. Без вашего согласия ничего не загружается и не передаётся Google. Ваш выбор хранится 6 месяцев в cookie «af_mesure», общем для сайта и личного кабинета (etudiant.al-fissah.com); изменить его можно в любой момент по ссылке «Файлы cookie» внизу каждой страницы.</p><p>Сайт также использует строго необходимое техническое хранение: на время визита запоминается, что заставка уже была показана, а при входе — сессия личного кабинета. Шрифты размещены на самом сайте. Миниатюры видео загружаются с серверов YouTube при их показе, поэтому ваш IP-адрес передаётся YouTube (Google); само видео загружается в режиме «nocookie» только после нажатия кнопки воспроизведения.</p>",
  'ar': "<p>بموافقتكم فقط (شريط «قبول / رفض»)، يستعمل الموقع Google Analytics وGoogle Ads لقياس الزيارات ومعرفة إعلان Google الذي أوصلكم إلى طلب حصة تجريبية أو إلى التسجيل. وتضع هذه الأدوات ملفات ارتباط للقياس تابعة لـGoogle، ولا تُفعَّل أي إعلانات مخصّصة. ودون موافقتكم لا يُحمَّل شيء ولا يُرسَل شيء إلى Google. ويُحفظ اختياركم 6 أشهر في ملف الارتباط «af_mesure» المشترك بين الموقع وحساب الطالب (etudiant.al-fissah.com)، ويمكنكم تغييره في أي وقت عبر رابط «ملفات الارتباط» أسفل كل صفحة.</p><p>ويستخدم الموقع أيضًا التخزين التقني الضروري بحتًا: تذكّر، طوال الزيارة، أن شاشة الافتتاح قد عُرضت من قبل، وجلسة حساب الطالب عند تسجيل الدخول. والخطوط مستضافة على الموقع نفسه. وتُحمَّل الصور المصغّرة لمقاطع الفيديو من خوادم يوتيوب عند عرضها، فيصل عنوان IP الخاص بكم إلى يوتيوب (Google)؛ أمّا الفيديو نفسه فلا يُحمَّل، في وضع «nocookie»، إلا عند الضغط على زر التشغيل.</p>",
}
GOOGLE_JS = r"""(function(){var G=window.AF_GOOGLE;if(!G)return;var D=document,charge=false;
function choix(){var m=/(?:^|;\s*)af_mesure=(oui|non)(?:;|$)/.exec(D.cookie||'');return m?m[1]:null}
function poser(v){var dom=/(^|\.)al-fissah\.com$/.test(location.hostname)?';domain=.al-fissah.com':'';D.cookie='af_mesure='+v+';max-age=15724800;path=/'+dom+';SameSite=Lax'+(location.protocol==='https:'?';Secure':'')}
function charger(){if(charge)return;charge=true;window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};
gtag('consent','default',{ad_storage:'granted',analytics_storage:'granted',ad_user_data:'granted',ad_personalization:'denied'});
var s=D.createElement('script');s.async=true;
if(G.gtm){dataLayer.push({'gtm.start':new Date().getTime(),event:'gtm.js'});s.src='https://www.googletagmanager.com/gtm.js?id='+encodeURIComponent(G.gtm)}
else{gtag('set','linker',{domains:['al-fissah.com','etudiant.al-fissah.com']});gtag('js',new Date());
if(G.tag)gtag('config',G.tag,{allow_google_signals:false});if(G.ads)gtag('config',G.ads,{allow_ad_personalization_signals:false});
s.src='https://www.googletagmanager.com/gtag/js?id='+encodeURIComponent(G.tag||G.ads)}D.head.appendChild(s)}
function effacer(){(D.cookie||'').split(';').forEach(function(x){var n=x.split('=')[0].trim();if(/^(_ga|_gid|_gcl)/.test(n))['','.al-fissah.com','.'+location.hostname].forEach(function(d){D.cookie=n+'=;max-age=0;path=/'+(d?';domain='+d:'')})})}
var b=D.getElementById('af-cookies');function montrer(o){if(b)b.hidden=!o}
var c=choix();if(c==='oui')charger();else if(!c)montrer(true);
D.addEventListener('click',function(e){var t=e.target&&e.target.closest?e.target.closest('[data-cookies],[data-cookies-oui],[data-cookies-non]'):null;if(!t)return;
if(t.hasAttribute('data-cookies')){e.preventDefault();montrer(true);return}
if(t.hasAttribute('data-cookies-oui')){poser('oui');montrer(false);charger();return}
if(t.hasAttribute('data-cookies-non')){poser('non');montrer(false);if(charge)gtag('consent','update',{ad_storage:'denied',analytics_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});effacer()}},true)})();"""
COOKIES_CSS = ('.afck{position:fixed;left:12px;right:12px;bottom:12px;z-index:150;max-width:760px;margin:0 auto;display:flex;flex-wrap:wrap;'
               'gap:12px;align-items:center;background:#0D204E;color:#fff;border-radius:16px;padding:14px 18px;box-shadow:0 12px 40px rgba(7,18,51,.35);'
               'font-size:14px;line-height:1.55}.afck[hidden]{display:none}.afck p{flex:1 1 320px;margin:0}.afck a{color:#A9BCE8}'
               '.afck .afb{display:flex;gap:8px}.afck button{font:inherit;font-weight:700;border:0;border-radius:10px;padding:9px 18px;cursor:pointer}'
               '.afck .non{background:#fff;color:#0D204E}.afck .oui{background:#F5871F;color:#071233}'
               '.lien-cookies{background:none;border:0;padding:0;color:inherit;font:inherit;cursor:pointer;text-decoration:underline}')
LANGS = [c for c in ['fr', 'en', 'ar', 'ru', 'es', 'de'] if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lang', c + '.py'))]
LANG_NAMES = {'fr': 'Français', 'en': 'English', 'ar': 'العربية', 'ru': 'Русский', 'es': 'Español', 'de': 'Deutsch'}
# --- Polices : hébergées sur le site (assets/fonts/*.woff2, licence OFL, fichiers Google Fonts) ---
# Avant : une feuille de style chargée depuis fonts.googleapis.com bloquait l'affichage de chaque
# page (~0,5 à 0,8 s sur mobile). Désormais les règles @font-face sont dans la page et les fichiers
# sont servis depuis le même domaine ; seuls les sous-ensembles utiles sont fournis (latin pour
# fr/en/es/de, arabe pour ar, cyrillique + latin pour ru) et le navigateur ne télécharge que les
# graisses réellement affichées (unicode-range). Poppins n'est plus chargée : elle ne servait
# qu'au texte de secours affiché si l'image du logo manque.
# Inventaire : assets/fonts/polices.json (famille, graisse, sous-ensemble, fichier, unicode-range).
FONT_FAMILIES = {                      # familles chargées selon la langue de la page
  'default': ['Space Grotesk', 'Karla', 'Amiri'],
  'ar': ['Tajawal', 'Amiri'],
  'ru': ['Manrope', 'Amiri'],
}
# Space Grotesk, Karla et Manrope sont des polices « variables » : un seul fichier couvre toutes les
# graisses (font-weight:200 800), au lieu d'un fichier par graisse (4 à 5 fois moins d'octets).
# Amiri (lettres décoratives) est réduite au bloc arabe U+0600-06FF.
FONT_PRELOAD = {                       # (famille, sous-ensemble, graisse ou None = fichier variable) préchargés : titre + texte courant
  'default': [('Space Grotesk', 'latin', None), ('Karla', 'latin', None)],
  # 30/11/2026 : + Tajawal 800 = le grand titre arabe. Non préchargée, elle arrivait en dernier (4G lente) et le titre
  # s'agrandissait de 75 px sous l'écran d'ouverture : bloc « classe virtuelle » poussé, décalage 0,308 (PageSpeed mobile).
  'ar': [('Tajawal', 'arabic', 800), ('Tajawal', 'arabic', 700), ('Tajawal', 'arabic', 400)],
  'ru': [('Manrope', 'cyrillic', None)],
}
FONT_FACES = json.load(open(os.path.join(ROOT, 'assets/fonts/polices.json'), encoding='utf-8'))

# Polices de secours « aux mêmes dimensions » : Arial (ou équivalent local) redimensionnée pour occuper la même largeur et la
# même hauteur de ligne que la vraie police. Le texte est d'abord affiché avec elle, puis remplacé sans que rien ne bouge
# (décalage de mise en page mesuré à 0,06-0,08 avant). Valeurs calculées avec fontTools (méthode de next/font).
FONT_FALLBACKS = {
  'Space Grotesk': "size-adjust:111.42%;ascent-override:88.31%;descent-override:26.21%;line-gap-override:0%",
  'Karla': "size-adjust:103.99%;ascent-override:88.18%;descent-override:24.23%;line-gap-override:0%",
  'Manrope': "size-adjust:100.71%;ascent-override:105.85%;descent-override:29.79%;line-gap-override:0%",
}

def fonts_css(lang, rel, page=''):
    """Règles @font-face de la page (font-display:swap : le texte s'affiche tout de suite en police de secours).
    Sur l'accueil, l'écran d'ouverture couvre la page ~5 s : les polices y sont attendues (block) plutôt que
    remplacées après coup — aucun texte visible n'est retardé, et plus aucun décalage de mise en page."""
    fams = FONT_FAMILIES.get(lang, FONT_FAMILIES['default'])
    fallbacks = ''.join(f"@font-face{{font-family:'{f} Fallback';src:local('Arial'),local('Liberation Sans'),local('Helvetica Neue'),local('Roboto');{FONT_FALLBACKS[f]}}}"
                        for f in fams if f in FONT_FALLBACKS)
    # Tajawal (texte des pages arabes) et Amiri (lettres décoratives) : font-display:block — le texte attend la police
    # (préchargée, quelques dizaines de ms) au lieu d'être affiché en police de secours puis remplacé, ce qui déplaçait
    # tout le premier écran (décalage 0,23 mesuré sur l'accueil arabe). Les polices latines ont une police de secours
    # aux mêmes dimensions (ci-dessus) et gardent swap.
    return fallbacks + ''.join(f"@font-face{{font-family:'{f['famille']}';font-style:normal;font-weight:{f['graisse']};font-display:{'block' if page == 'index' or f['famille'] in ('Tajawal', 'Amiri') else 'swap'};"
                   f"src:url({rel}assets/fonts/{f['fichier']}) format('woff2');unicode-range:{f['unicode_range']}}}"
                   for f in FONT_FACES if f['famille'] in fams)

def fonts_preload(lang, rel):
    """Préchargement des deux polices du premier écran (titre, texte courant)."""
    want = FONT_PRELOAD.get(lang, FONT_PRELOAD['default'])
    files = [f['fichier'] for f in FONT_FACES
             if any(f['famille'] == fam and f['sous_ensemble'] == sub and (w is None or f['graisse'] == w) for fam, sub, w in want)]
    return '\n'.join(f'<link rel="preload" href="{rel}assets/fonts/{n}" as="font" type="font/woff2" crossorigin>' for n in files)

def min_css(s):
    """Allège le CSS intégré : commentaires et retours à la ligne superflus (aucune règle modifiée)."""
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    out = []
    for line in s.split('\n'):
        line = line.strip()
        if not line: continue
        if out and out[-1][-1] not in '{;},':
            out.append(' ' + line)
        else:
            out.append(line)
    return ''.join(out)

def min_js(s):
    """Allège le script intégré : commentaires de bloc et lignes de commentaire, indentation. Les lignes sont conservées."""
    s = re.sub(r'^[ \t]*/\*.*?\*/[ \t]*\n?', '', s, flags=re.S | re.M)
    out = []
    for line in s.split('\n'):
        t = line.strip()
        if not t or t.startswith('//'): continue
        out.append(t)
    return '\n'.join(out)
PAGES = ['index', 'programmes', 'tarifs', 'faq', 'temoignages', 'reglement', 'a-propos', 'contact', 'essai', 'inscription', 'mentions-legales', '404']


# --- Deux parcours distincts : essai gratuit et inscription aux études ---
# Chaque langue définit : les libellés des boutons, puis les textes des 2 pages.
# Barre flottante des pages d'annonces (05/12/2026) : mène à l'essai gratuit (Builder.cta_flottant).
CTA_ESSAI = {
    'fr': ("Réserver mon essai gratuit", "30 min · sans engagement · sans paiement"),
    'en': ("Book my free trial class", "30 min · no commitment · no payment"),
    'ar': ("احجز حصتي التجريبية المجانية", "30 دقيقة · دون التزام · دون دفع"),
    'es': ("Reservar mi clase de prueba gratis", "30 min · sin compromiso · sin pago"),
    'de': ("Kostenlose Probestunde buchen", "30 Min. · unverbindlich · ohne Zahlung"),
    'ru': ("Записаться на бесплатный пробный урок", "30 мин · без обязательств · без оплаты"),
}
# Matière transmise au formulaire d'essai depuis une page d'annonce (05/12/2026) : il commence à l'étape « Format ».
MATIERE_ESSAI = {'coran': 'coran', 'arabe-enfants': 'arabe', 'arabe-adultes': 'arabe', 'lecture': 'arabe'}

# Code couleur : « Commencer maintenant » (inscription) = orange ; « Demander un essai gratuit » = bleu marine.
PARCOURS = {
 'fr': dict(
   box_kick="Deux façons de commencer", box_h2="Inscrivez-vous aux études, ou essayez d'abord", box_p="Vous êtes décidé ? Choisissez votre programme, votre formule et votre créneau. Vous hésitez encore ? Commencez par un cours d'essai gratuit de 30 minutes.",
   btn_essai="Demander un essai gratuit", btn_essai_court="Essai gratuit", btn_insc="Commencer maintenant",
   app_b="Continuer sur la plateforme", app_p="La suite se passe sur notre plateforme sécurisée : vous y créez votre compte, choisissez votre professeur et votre créneau, et retrouvez ensuite votre espace élève.", app_btn="Continuer", app_acc="Vous avez déjà un compte ?", app_login="Se connecter",
   essai=dict(crumb="Cours d'essai", title="Demander un cours d'essai gratuit — AL-FISSAH",
     desc="Demandez votre cours d'essai gratuit de 30 minutes : sans engagement et sans moyen de paiement.",
     h1="Demander un cours d'essai gratuit",
     lead="30 minutes avec un professeur, gratuitement et sans engagement. Aucun paiement n'est demandé à cette étape.",
     badge="Gratuit · 30 minutes · sans engagement",
     steps=[("Vos informations","Nom, contact et pays de résidence."),
            ("Niveau et besoins","Adulte ou enfant, programme souhaité et niveau actuel."),
            ("Choix du professeur","Les professeurs disponibles pour votre programme."),
            ("Disponibilités","Le planning réel du professeur, à votre fuseau horaire."),
            ("Choix du créneau","Vous réservez l'horaire de votre essai."),
            ("Confirmation","Vous recevez le lien de connexion à la classe virtuelle.")],
     autre_b="Vous souhaitez vous inscrire directement ?", autre_a="Inscription aux études"),
   etudes=dict(crumb="Inscription", title="S'inscrire aux études — AL-FISSAH",
     desc="Inscription aux cours d'arabe et de Coran : programme, formule, professeur, créneaux et paiement.",
     h1="S'inscrire aux études",
     lead="L'inscription définitive à nos cours. Vous choisissez votre programme, votre formule et votre créneau hebdomadaire.",
     badge="Sessions de 4 semaines · à partir de 28 €",
     steps=[("Informations de l'élève","Identité, contact, pays et fuseau horaire."),
            ("Programme et niveau","Langue arabe ou Coran, individuel ou collectif, niveau évalué."),
            ("Choix de la formule","De 1 h à 7 h par semaine, ou formule en binôme."),
            ("Choix du professeur","Selon votre programme et vos horaires."),
            ("Jours et créneaux","Le planning réel du professeur ; vous fixez vos cours hebdomadaires."),
            ("Paiement et confirmation","Règlement de la session, puis accès à l'espace étudiant.")],
     autre_b="Vous préférez essayer d'abord ?", autre_a="Demander un cours d'essai gratuit"),
   steps_h2="Les 6 étapes de ce parcours",
   steps_p="Aujourd'hui, l'administration réalise avec vous les étapes 3 à 5 (professeur, planning, créneau) par e-mail ou WhatsApp, dès réception de votre formulaire.",
   back="Retour à l'accueil"),

 'en': dict(
   box_kick="Two ways to start", box_h2="Enrol in the courses, or try first", box_p="Made up your mind? Choose your programme, your plan and your time slot. Still unsure? Start with a free 30-minute trial lesson.",
   btn_essai="Request a free trial", btn_essai_court="Free trial", btn_insc="Get started now",
   app_b="Continue on the platform", app_p="The next step takes place on our secure platform: create your account, choose your teacher and your time slot, then find your student area there.", app_btn="Continue", app_acc="Already have an account?", app_login="Log in",
   essai=dict(crumb="Trial lesson", title="Request a free trial lesson — AL-FISSAH",
     desc="Request your free 30-minute trial lesson: no commitment, no payment details required.",
     h1="Request a free trial lesson",
     lead="30 minutes with a teacher, free and with no commitment. No payment is asked for at this stage.",
     badge="Free · 30 minutes · no commitment",
     steps=[("Your details","Name, contact and country of residence."),
            ("Level and needs","Adult or child, chosen programme and current level."),
            ("Choose a teacher","Teachers available for your programme."),
            ("Availability","The teacher's real timetable, in your time zone."),
            ("Choose a slot","You book the time of your trial lesson."),
            ("Confirmation","You receive the link to the virtual classroom.")],
     autre_b="Would you rather enrol straight away?", autre_a="Enrol in the courses"),
   etudes=dict(crumb="Enrolment", title="Enrol in the courses — AL-FISSAH",
     desc="Enrolment in Arabic and Quran lessons: programme, plan, teacher, time slots and payment.",
     h1="Enrol in the courses",
     lead="Full enrolment in our lessons. You choose your programme, your plan and your weekly time slot.",
     badge="4-week sessions · from €28",
     steps=[("Student details","Identity, contact, country and time zone."),
            ("Programme and level","Arabic or Quran, individual or group, assessed level."),
            ("Choose a plan","From 1 to 7 hours per week, or the two-student plan."),
            ("Choose a teacher","Based on your programme and your schedule."),
            ("Days and slots","The teacher's real timetable; you set your weekly lessons."),
            ("Payment and confirmation","Payment of the session, then access to the student area.")],
     autre_b="Would you rather try first?", autre_a="Request a free trial lesson"),
   steps_h2="The 6 steps of this journey",
   steps_p="For now, the administration carries out steps 3 to 5 with you (teacher, timetable, slot) by e-mail or WhatsApp, as soon as your form is received.",
   back="Back to home"),

 'es': dict(
   box_kick="Dos formas de empezar", box_h2="Inscríbase en los cursos, o pruebe primero", box_p="¿Ya está decidido? Elija su programa, su tarifa y su horario. ¿Todavía duda? Empiece con una clase de prueba gratuita de 30 minutos.",
   btn_essai="Solicitar clase de prueba", btn_essai_court="Clase de prueba", btn_insc="Empezar ahora",
   app_b="Continuar en la plataforma", app_p="El siguiente paso se realiza en nuestra plataforma segura: cree su cuenta, elija su profesor y su horario, y acceda después a su espacio de alumno.", app_btn="Continuar", app_acc="¿Ya tiene una cuenta?", app_login="Iniciar sesión",
   essai=dict(crumb="Clase de prueba", title="Solicitar una clase de prueba gratuita — AL-FISSAH",
     desc="Solicite su clase de prueba gratuita de 30 minutos: sin compromiso y sin datos de pago.",
     h1="Solicitar una clase de prueba gratuita",
     lead="30 minutos con un profesor, gratis y sin compromiso. En esta etapa no se solicita ningún pago.",
     badge="Gratis · 30 minutos · sin compromiso",
     steps=[("Sus datos","Nombre, contacto y país de residencia."),
            ("Nivel y necesidades","Adulto o niño, programa deseado y nivel actual."),
            ("Elección del profesor","Los profesores disponibles para su programa."),
            ("Disponibilidad","El horario real del profesor, en su zona horaria."),
            ("Elección del horario","Usted reserva la hora de su clase de prueba."),
            ("Confirmación","Recibe el enlace para conectarse al aula virtual.")],
     autre_b="¿Prefiere inscribirse directamente?", autre_a="Inscripción en los cursos"),
   etudes=dict(crumb="Inscripción", title="Inscribirse en los cursos — AL-FISSAH",
     desc="Inscripción en las clases de árabe y Corán: programa, tarifa, profesor, horarios y pago.",
     h1="Inscribirse en los cursos",
     lead="La inscripción definitiva en nuestras clases. Elige su programa, su tarifa y su horario semanal.",
     badge="Ciclos de 4 semanas · desde 28 €",
     steps=[("Datos del alumno","Identidad, contacto, país y zona horaria."),
            ("Programa y nivel","Árabe o Corán, individual o en grupo, nivel evaluado."),
            ("Elección de la tarifa","De 1 a 7 horas por semana, o tarifa para dos."),
            ("Elección del profesor","Según su programa y sus horarios."),
            ("Días y horarios","El horario real del profesor; usted fija sus clases semanales."),
            ("Pago y confirmación","Pago del ciclo y acceso al espacio del estudiante.")],
     autre_b="¿Prefiere probar primero?", autre_a="Solicitar una clase de prueba gratuita"),
   steps_h2="Las 6 etapas de este proceso",
   steps_p="Por ahora, la administración realiza contigo las etapas 3 a 5 (profesor, horario, franja) por correo o WhatsApp, en cuanto recibe tu formulario.",
   back="Volver al inicio"),

 'de': dict(
   box_kick="Zwei Wege zum Start", box_h2="Zum Unterricht anmelden oder erst ausprobieren", box_p="Schon entschieden? Wählen Sie Programm, Tarif und Termin. Noch unsicher? Beginnen Sie mit einer kostenlosen 30-minütigen Probestunde.",
   btn_essai="Kostenlose Probestunde anfragen", btn_essai_court="Probestunde", btn_insc="Jetzt anmelden",
   app_b="Auf der Plattform fortfahren", app_p="Der nächste Schritt findet auf unserer sicheren Plattform statt: Konto anlegen, Lehrkraft und Termin wählen, danach steht Ihnen Ihr Schülerbereich zur Verfügung.", app_btn="Weiter", app_acc="Sie haben bereits ein Konto?", app_login="Anmelden",
   essai=dict(crumb="Probestunde", title="Kostenlose Probestunde anfragen — AL-FISSAH",
     desc="Fragen Sie Ihre kostenlose 30-minütige Probestunde an: unverbindlich und ohne Zahlungsdaten.",
     h1="Kostenlose Probestunde anfragen",
     lead="30 Minuten mit einer Lehrkraft, kostenlos und unverbindlich. In diesem Schritt wird keine Zahlung verlangt.",
     badge="Kostenlos · 30 Minuten · unverbindlich",
     steps=[("Ihre Angaben","Name, Kontakt und Wohnsitzland."),
            ("Niveau und Bedarf","Erwachsener oder Kind, gewünschtes Programm und aktuelles Niveau."),
            ("Wahl der Lehrkraft","Die für Ihr Programm verfügbaren Lehrkräfte."),
            ("Verfügbarkeit","Der tatsächliche Stundenplan der Lehrkraft, in Ihrer Zeitzone."),
            ("Terminwahl","Sie buchen die Uhrzeit Ihrer Probestunde."),
            ("Bestätigung","Sie erhalten den Link zum virtuellen Klassenzimmer.")],
     autre_b="Möchten Sie sich lieber direkt anmelden?", autre_a="Anmeldung zum Unterricht"),
   etudes=dict(crumb="Anmeldung", title="Zum Unterricht anmelden — AL-FISSAH",
     desc="Anmeldung zum Arabisch- und Koranunterricht: Programm, Tarif, Lehrkraft, Termine und Zahlung.",
     h1="Zum Unterricht anmelden",
     lead="Die verbindliche Anmeldung zu unserem Unterricht. Sie wählen Programm, Tarif und wöchentlichen Termin.",
     badge="4-Wochen-Blöcke · ab 28 €",
     steps=[("Angaben zum Schüler","Identität, Kontakt, Land und Zeitzone."),
            ("Programm und Niveau","Arabisch oder Koran, einzeln oder in der Gruppe, geprüftes Niveau."),
            ("Tarifwahl","Von 1 bis 7 Stunden pro Woche oder Tarif zu zweit."),
            ("Wahl der Lehrkraft","Passend zu Programm und Zeiten."),
            ("Tage und Termine","Der tatsächliche Stundenplan; Sie legen Ihre wöchentlichen Stunden fest."),
            ("Zahlung und Bestätigung","Bezahlung des Blocks, dann Zugang zum Schülerbereich.")],
     autre_b="Möchten Sie es lieber erst ausprobieren?", autre_a="Kostenlose Probestunde anfragen"),
   steps_h2="Die 6 Schritte dieser Strecke",
   steps_p="Derzeit führt die Verwaltung die Schritte 3 bis 5 (Lehrkraft, Stundenplan, Termin) mit Ihnen per E-Mail oder WhatsApp durch, sobald Ihr Formular eingegangen ist.",
   back="Zurück zur Startseite"),

 'ru': dict(
   box_kick="Два способа начать", box_h2="Записаться на обучение или сначала попробовать", box_p="Уже решили? Выберите программу, тариф и время. Ещё сомневаетесь? Начните с бесплатного пробного урока на 30 минут.",
   btn_essai="Записаться на пробный урок", btn_essai_court="Пробный урок", btn_insc="Начать обучение",
   app_b="Продолжить на платформе", app_p="Следующий шаг проходит на нашей защищённой платформе: создайте аккаунт, выберите преподавателя и время занятий, затем пользуйтесь личным кабинетом ученика.", app_btn="Продолжить", app_acc="Уже есть аккаунт?", app_login="Войти",
   essai=dict(crumb="Пробный урок", title="Бесплатный пробный урок — AL-FISSAH",
     desc="Запишитесь на бесплатный пробный урок 30 минут: без обязательств и без платёжных данных.",
     h1="Записаться на бесплатный пробный урок",
     lead="30 минут с преподавателем, бесплатно и без обязательств. На этом этапе оплата не требуется.",
     badge="Бесплатно · 30 минут · без обязательств",
     steps=[("Ваши данные","Имя, контакты и страна проживания."),
            ("Уровень и цели","Взрослый или ребёнок, программа и текущий уровень."),
            ("Выбор преподавателя","Преподаватели, доступные для вашей программы."),
            ("Расписание","Реальное расписание преподавателя, в вашем часовом поясе."),
            ("Выбор времени","Вы бронируете время пробного урока."),
            ("Подтверждение","Вы получаете ссылку на виртуальный класс.")],
     autre_b="Хотите записаться сразу?", autre_a="Запись на обучение"),
   etudes=dict(crumb="Запись на обучение", title="Записаться на обучение — AL-FISSAH",
     desc="Запись на уроки арабского и Корана: программа, тариф, преподаватель, расписание и оплата.",
     h1="Записаться на обучение",
     lead="Полная запись на наши занятия. Вы выбираете программу, тариф и еженедельное время.",
     badge="Циклы по 4 недели · от 28 €",
     steps=[("Данные ученика","Имя, контакты, страна и часовой пояс."),
            ("Программа и уровень","Арабский или Коран, индивидуально или в группе, оценка уровня."),
            ("Выбор тарифа","От 1 до 7 часов в неделю или тариф «вдвоём»."),
            ("Выбор преподавателя","С учётом программы и вашего времени."),
            ("Дни и время","Реальное расписание преподавателя; вы назначаете свои уроки."),
            ("Оплата и подтверждение","Оплата цикла и доступ в личный кабинет.")],
     autre_b="Хотите сначала попробовать?", autre_a="Записаться на бесплатный пробный урок"),
   steps_h2="6 шагов этого пути",
   steps_p="Пока шаги 3–5 (преподаватель, расписание, время) администрация проходит вместе с вами по эл. почте или в WhatsApp, как только получит вашу форму.",
   back="На главную"),

 'ar': dict(
   box_kick="طريقتان للبدء", box_h2="سجِّل في الدراسة، أو جرِّب أولًا", box_p="حسمت أمرك؟ اختر برنامجك وصيغتك وموعدك. ما زلت متردّدًا؟ ابدأ بحصة تجريبية مجانية مدتها 30 دقيقة.",
   btn_essai="اطلب حصة تجريبية مجانية", btn_essai_court="حصة تجريبية", btn_insc="ابدأ الدراسة الآن",
   app_b="المتابعة على المنصة", app_p="تتم الخطوة التالية على منصتنا الآمنة: أنشئ حسابك، واختر أستاذك وموعدك، ثم ستجد حساب الطالب الخاص بك هناك.", app_btn="متابعة", app_acc="لديك حساب بالفعل؟", app_login="تسجيل الدخول",
   essai=dict(crumb="حصة تجريبية", title="طلب حصة تجريبية مجانية — الفصاح",
     desc="اطلب حصتك التجريبية المجانية (30 دقيقة): دون التزام ودون بيانات دفع.",
     h1="اطلب حصة تجريبية مجانية",
     lead="30 دقيقة مع أستاذ، مجانًا ودون أي التزام. ولا يُطلب أي دفع في هذه المرحلة.",
     badge="مجانًا · 30 دقيقة · دون التزام",
     steps=[("بياناتك","الاسم ووسيلة التواصل وبلد الإقامة."),
            ("المستوى والاحتياج","كبير أو طفل، البرنامج المطلوب والمستوى الحالي."),
            ("اختيار الأستاذ","الأساتذة المتاحون لبرنامجك."),
            ("المواعيد المتاحة","الجدول الفعلي للأستاذ، بتوقيتك المحلي."),
            ("اختيار الموعد","تحجز موعد حصتك التجريبية."),
            ("التأكيد","تستلم رابط الدخول إلى الفصل الافتراضي.")],
     autre_b="تفضّل التسجيل مباشرةً؟", autre_a="التسجيل في الدراسة"),
   etudes=dict(crumb="التسجيل", title="التسجيل في الدراسة — الفصاح",
     desc="التسجيل في دروس العربية والقرآن: البرنامج، الصيغة، الأستاذ، المواعيد والدفع.",
     h1="التسجيل في الدراسة",
     lead="التسجيل النهائي في دروسنا. تختار برنامجك وصيغتك وموعدك الأسبوعي.",
     badge="دورات من 4 أسابيع · ابتداءً من 28 €",
     steps=[("بيانات الطالب","الهوية ووسيلة التواصل والبلد والمنطقة الزمنية."),
            ("البرنامج والمستوى","لغة عربية أو قرآن، فردي أو جماعي، مع تقييم المستوى."),
            ("اختيار الصيغة","من ساعة إلى 7 ساعات أسبوعيًا، أو صيغة الثنائي."),
            ("اختيار الأستاذ","حسب برنامجك وأوقاتك."),
            ("الأيام والمواعيد","الجدول الفعلي للأستاذ؛ وتحدّد دروسك الأسبوعية."),
            ("الدفع والتأكيد","دفع الدورة ثم الدخول إلى حساب الطالب.")],
     autre_b="تفضّل التجربة أولًا؟", autre_a="اطلب حصة تجريبية مجانية"),
   steps_h2="المراحل الست لهذا المسار",
   steps_p="حاليًا تُنجز الإدارة معك المراحل 3 إلى 5 (الأستاذ والجدول والموعد) عبر البريد الإلكتروني أو واتساب، فور استلام استمارتك.",
   back="العودة إلى الرئيسية"),
}

FORMULES = [(1, 28), (2, 48), (3, 72), (4, 96), (5, 120), (6, 144), (7, 168)]   # heures par semaine → prix de la session de 4 semaines

# 21/11/2026 — fiches de cours pour Google (encadré « Cours ») : prix, cours en ligne, rythme.
# Seuls les programmes dont la page Tarifs affiche le prix : langue arabe (dont la méthode
# de lecture) et Coran, même grille FORMULES. Mutûn, aide scolaire et cours collectifs n'ont
# pas de prix publié : pas d'offre (Google exige un prix exact).
PROGRAMMES_AU_TARIF = {'arabe-enfants', 'arabe-adultes', 'lecture', 'coran'}

def fiche_cours(prog_id, url_tarifs):
    instance = {"@type": "CourseInstance", "courseMode": "Online",
                "courseSchedule": {"@type": "Schedule", "duration": "PT1H", "repeatFrequency": "Weekly", "repeatCount": 4}}
    if prog_id not in PROGRAMMES_AU_TARIF:
        return {"hasCourseInstance": [instance]}
    h, prix = FORMULES[0]   # la plus petite formule : 1 h par semaine pendant 4 semaines
    return {"hasCourseInstance": [instance],
            "offers": [{"@type": "Offer", "category": "Paid", "price": prix, "priceCurrency": "EUR", "url": url_tarifs}]}
PICS = json.load(open(os.path.join(ROOT, 'pics.json')))

# --- Vidéothèque de l'accueil : youtube.json (produit par l'action « Inventaire YouTube ») classé par thème ---
YT_CHANNEL = 'https://www.youtube.com/@ecole-al-fissah'
YT_DEFAULT = 'SWFcZszDJIQ'   # vidéo affichée dans le lecteur à l'ouverture (« J'apprends l'arabe facilement », vidéo 2 — choix de l'école, 04/11/2026)
def load_videos():
    # Retourne [catégories] ; chaque catégorie : id, url YouTube, sous-groupes [(clé, libellé-clé)], vidéos [(id, sub, label)].
    # Le libellé d'une vidéo est soit ('book', livre, unité), soit ('lesson', cours, lettres), soit ('raw', titre).
    try:
        d = json.load(open(os.path.join(ROOT, 'youtube.json'), encoding='utf-8'))
    except FileNotFoundError:
        return None
    pl = {p['title']: p for p in d['playlists']}
    def playlist(key):
        for t, p in pl.items():
            if key.lower() in t.lower(): return p
        return None
    seen = set()
    def take(v):
        if v['id'] in seen: return False
        seen.add(v['id']); return True
    cats = []
    # 1. Dialogues « L'arabe entre les mains de nos enfants » : livre N, unité M (vidéos de la chaîne)
    dia = []
    for v in d['videos']:
        m = re.search(r'Livre\s*(\d+)\s+Unité\s*(\d+)', v['title'])
        if m and take(v): dia.append((int(m.group(1)), int(m.group(2)), v['id']))
    dia.sort()
    books = sorted({b for b, _, _ in dia})
    cats.append(dict(id='dialogues', url=YT_CHANNEL + '/videos', subs=[(str(b), ('book', b)) for b in books],
                     videos=[(vid, str(b), ('book', b, u)) for b, u, vid in dia], default=str(books[-1]) if books else ''))
    # 2. Méthode de lecture : playlist « J'apprend a lire l'arabe facilement », 5 parties × cours (les parties portent le nom des playlists de l'alphabet)
    lec = playlist("lire l'arabe facilement")
    if lec:
        names = {}
        for t in pl:
            m = re.search(r"alphabet arabe partie\s*(\d+)\s*(\S+)", t, re.I)
            if m: names[m.group(1)] = m.group(2)
        vids = []
        for v in lec['videos']:
            m = re.search(r'PARTIE\s*(\d+)\s+COURS\s*(\d+)\s*(.*)$', v['title'], re.I)
            if m and take(v): vids.append((int(m.group(1)), int(m.group(2)), ' '.join(m.group(3).split()), v['id']))
        vids.sort()
        parts = sorted({pt for pt, _, _, _ in vids})
        cats.append(dict(id='lecture', url=f"https://www.youtube.com/playlist?list={lec['id']}", subs=[(str(pt), ('part', pt, names.get(str(pt), ''))) for pt in parts],
                         videos=[(vid, str(pt), ('lesson', c, letters)) for pt, c, letters, vid in vids], default=str(parts[0]) if parts else ''))
    # 3. Invocations et bons comportements (playlist, dans l'ordre 1 → 16)
    inv = playlist('Invocations')
    if inv:
        vids = []
        for v in inv['videos']:
            m = re.match(r'\s*(\d+)\s*-+\s*(.*)$', v['title'])
            if take(v): vids.append((int(m.group(1)) if m else 999, (m.group(2) if m else v['title']).strip(), v['id']))
        vids.sort()
        cats.append(dict(id='invocations', url=f"https://www.youtube.com/playlist?list={inv['id']}", subs=[], videos=[(vid, '', ('raw', f'{n}. {t}' if n != 999 else t)) for n, t, vid in vids], default=''))
    # 4. Témoignages : playlist + vidéos de la chaîne dont le titre le dit
    tem = playlist('Témoignages')
    vids = [v for v in (tem['videos'] if tem else [])]
    kw = re.compile(r'témoignage|parcours|expérience|évolution|brillant|partage authentique|vérité et sagesse', re.I)
    vids += [v for v in d['videos'] if kw.search(v['title'])]
    tv = [(v['id'], '', ('raw', v['title'])) for v in vids if take(v)]
    cats.append(dict(id='temoignages', url=f"https://www.youtube.com/playlist?list={tem['id']}" if tem else YT_CHANNEL + '/videos', subs=[], videos=tv, default=''))
    # 5. L'école et l'application : tout le reste de la chaîne
    rest = [(v['id'], '', ('raw', v['title'])) for v in d['videos'] if take(v)]
    cats.append(dict(id='ecole', url=YT_CHANNEL + '/videos', subs=[], videos=rest, default=''))
    return cats
VIDEOS = load_videos()

if INLINE:
    import base64, io
    from PIL import Image
    def _b64(path, height, fmt='WEBP'):
        """Image redimensionnée (hauteur en px, taille d'affichage ×2 pour les écrans Retina) en data URI.
        WebP sans perte : moitié moins lourd que le PNG pour une image identique — les logos faisaient 60 % du poids des pages."""
        im = Image.open(os.path.join(ROOT, path))
        r = height / im.height
        im = im.resize((max(1, int(im.width * r)), height), Image.LANCZOS)
        buf = io.BytesIO()
        if fmt == 'WEBP':
            im.save(buf, 'WEBP', lossless=True, method=6)   # sans perte : identique au PNG, deux fois plus léger
        else:
            im.save(buf, 'PNG', optimize=True)
        return f'data:image/{fmt.lower()};base64,' + base64.b64encode(buf.getvalue()).decode(), im.width, im.height
    CSS_INLINE = min_css(open(os.path.join(ROOT, 'assets/style.css'), encoding='utf-8').read())
    JS_INLINE = min_js(open(os.path.join(ROOT, 'assets/main.js'), encoding='utf-8').read())
    FAVICON_B64, _, _ = _b64('assets/favicon.png', 48, 'PNG')   # PNG : format d'icône compris par tous les navigateurs
# Logos : fichiers WebP sans perte dans assets/img (générés ici), partagés par toutes les pages et mis en cache un an.
# Ils étaient incorporés en base64 dans chaque page : 76 Ko de HTML en plus sur l'accueil, 32 Ko sur chaque autre
# page, retéléchargés à chaque page. Le workflow envoie assets/img avec les pages ; si l'image manque, l'en-tête
# affiche le « A » de secours (onerror), l'écran d'ouverture se passe du logo.
def _webp(path, height, name):
    from PIL import Image
    im = Image.open(os.path.join(ROOT, path))
    r = height / im.height
    im = im.resize((max(1, int(im.width * r)), height), Image.LANCZOS)
    os.makedirs(os.path.join(ROOT, 'assets/img'), exist_ok=True)
    im.save(os.path.join(ROOT, 'assets/img', name), 'WEBP', lossless=True, method=6)
    return im.width, im.height
MARK_IMG, FULL_IMG = 'assets/img/logo-mark.webp', 'assets/img/logo-intro.webp'
MARK_W, MARK_H = _webp('assets/logo-calligraphie.png', 124, 'logo-mark.webp')
# En-tête « horizontal avec filet » (choix du client, 20/11/2026) : calligraphie | « al fissah / Cours en ligne ».
# Les deux morceaux sont découpés dans le logo officiel (assets/logo.png), rien n'est redessiné ; versions blanches
# (bleu → blanc, orange gardé) pour le pied de page bleu nuit. Hauteur ×2 pour les écrans haute définition.
MARKW_IMG, NAME_IMG, NAMEW_IMG = 'assets/img/logo-mark-blanc.webp', 'assets/img/logo-nom.webp', 'assets/img/logo-nom-blanc.webp'
_webp('assets/logo-calligraphie-blanc.png', 144, 'logo-mark-blanc.webp')
NAME_W, NAME_H = _webp('assets/logo-nom.png', 80, 'logo-nom.webp')
_webp('assets/logo-nom-blanc.png', 80, 'logo-nom-blanc.webp')
FULL_W, FULL_H = _webp('assets/logo.png', 420, 'logo-intro.webp')
# Icône du site (27/11/2026) : Google n'affichait plus le logo dans ses résultats (globe gris). L'icône était
# intégrée en base64 dans la page (mode --inline), forme que Google ne lit pas, et /favicon.ico était l'icône vide
# de l'hébergeur. Désormais : un vrai fichier PNG 48 px (multiple de 48, règle de Google) et un favicon.ico.
def _favicon():
    from PIL import Image
    im = Image.open(os.path.join(ROOT, 'assets/favicon.png')).convert('RGBA')
    os.makedirs(os.path.join(ROOT, 'assets/img'), exist_ok=True)
    im.resize((48, 48), Image.LANCZOS).save(os.path.join(ROOT, 'assets/img/favicon.png'), 'PNG', optimize=True)
    im.save(os.path.join(ROOT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
_favicon()
# Section « Téléchargez notre application » (06/11/2026) : capture réelle de l'application PC, une par langue
# (fr, en, ar ; les autres langues prennent l'anglaise). Source : assets/appli/pc-<langue>.png (captures du
# Microsoft Store). WebP avec perte (photo d'écran) pour 720 px de large.
def _capture_pc(code):
    from PIL import Image
    src = os.path.join(ROOT, 'assets/appli', f'pc-{code}.png')
    if not os.path.exists(src):
        return None
    name = f'appli-pc-{code}.webp'
    im = Image.open(src).convert('RGB')
    im = im.resize((720, round(im.height * 720 / im.width)), Image.LANCZOS)
    os.makedirs(os.path.join(ROOT, 'assets/img'), exist_ok=True)
    im.save(os.path.join(ROOT, 'assets/img', name), 'WEBP', quality=80, method=6)
    return 'assets/img/' + name
APP_PC = {c: _capture_pc(c) for c in ('fr', 'en', 'ar')}
# Écrans des téléphones (06/11/2026) : vraies captures de l'espace élève au format téléphone (390 × 844),
# tableau de bord et planning, compte ELEVE TEST. Source : assets/appli/tel-<écran>-<langue>.jpg.
def _capture_tel(ecran, code):
    from PIL import Image
    src = os.path.join(ROOT, 'assets/appli', f'tel-{ecran}-{code}.jpg')
    if not os.path.exists(src):
        return None
    name = f'appli-tel-{ecran}-{code}.webp'
    Image.open(src).convert('RGB').save(os.path.join(ROOT, 'assets/img', name), 'WEBP', quality=82, method=6)
    return 'assets/img/' + name
APP_TEL = {(e, c): _capture_tel(e, c) for e in ('accueil', 'planning') for c in ('fr', 'en', 'ar')}
# Liens des boutiques. Google Play / App Store : liens de l'ancienne section, inchangés.
STORES = dict(
    ios='https://apps.apple.com/fr/app/al-fissah/id6476883231',
    android='https://play.google.com/store/apps/details?id=com.alfissah.app',   # identifiant de l'appli (capacitor.config.json)
    windows='https://apps.microsoft.com/detail/9PFQBGR8JN7R',
)
# Lettres arabes flottantes de l'écran d'ouverture : (lettre, position gauche %, délai s, durée s, orange ?)
LD_SYMS = ''.join(f'<span class="ld-sym{" o" if o else ""}" style="left:{x}%;animation-delay:{d}s;animation-duration:{t}s" aria-hidden="true">{ch}</span>'
                  for ch, x, d, t, o in [('ا', 6, -1, 9, 0), ('ب', 16, -4.5, 10, 1), ('ت', 27, -7, 8.5, 0), ('ج', 38, -2.2, 11, 0), ('د', 50, -5.8, 9.5, 1), ('ر', 61, -8.2, 10, 0),
                                         ('س', 72, -3.6, 8.8, 1), ('ع', 83, -6.4, 10.5, 0), ('ف', 92, -0.5, 9.2, 0), ('م', 45, -9, 9.8, 1), ('ن', 22, -3, 10.4, 0), ('ي', 78, -7.5, 9, 0)])
CLASSROOM_RAW = open(os.path.join(ROOT, 'part_classroom.html'), encoding='utf-8').read()
sys.path.insert(0, os.path.join(ROOT, 'lang'))
from testimonials import TESTI  # témoignages réels, en français
import pages_dediees as DED   # 29/11/2026 : pages par recherche Google (français)
import pages_dediees_en as DED_EN   # 29/11/2026 : les mêmes pages en anglais (adresses anglaises : SLUG)
import pages_dediees_ar as DED_AR   # 29/11/2026 : les deux pages Coran seulement, en arabe
import blog as BLOG   # 22/12/2026 : articles de l'ancien blog WordPress, en français seulement
DED_LANGS = {'fr': DED, 'en': DED_EN, 'ar': DED_AR}

def ded_langues(k):
    """Langues dans lesquelles la page dédiée `k` existe (l'arabe n'a que les pages Coran)."""
    return [c for c in DED_LANGS if k in DED_LANGS[c].ORDRE]

def ded_slug(c, k):
    """Nom de fichier d'une page dédiée dans une langue : la clé (française) ou son adresse anglaise."""
    return k if c == 'fr' else DED_LANGS[c].SLUG[k]

def ded_url(c, k):
    return f"{SITE}/{'' if c == 'fr' else c + '/'}{ded_slug(c, k)}.html"

def ded_cle(page):
    """Clé de la page dédiée dont `page` est le nom de fichier (toutes langues), sinon None."""
    for c in DED_LANGS:
        for k in DED_LANGS[c].ORDRE:
            if ded_slug(c, k) == page:
                return k
    return None

def testi_traduits(code):
    """Témoignages traduits (accord du client, 29/09/2026) : lang/testimonials_{code}.py,
    même ordre que TESTI. Absent ou incomplet → les originaux français."""
    if code == 'fr':
        return None
    try:
        m = importlib.import_module('testimonials_' + code)
    except ImportError:
        return None
    tr = getattr(m, 'TESTI_TR', None)
    return tr if tr and len(tr) == len(TESTI) else None

def load_lang(code):
    spec = importlib.util.spec_from_file_location(code, os.path.join(ROOT, 'lang', code + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    # « Cours d'arabe en groupe — niveaux 1 à 12 » retiré du site (demande du client, 11/09/2026) : le texte reste
    # dans lang/*.py (id 'collectifs') mais n'est plus publié, ni sur l'accueil ni sur la page Programmes.
    m.L['progs']['items'] = [p for p in m.L['progs']['items'] if p['id'] != 'collectifs']
    return m.L

def strip(s): return re.sub('<[^>]+>', ' ', s).strip()

class Builder:
    def __init__(self, code, L):
        self.c, self.L = code, L
        self.out = ROOT if code == 'fr' else os.path.join(ROOT, code)
        self.rel = '' if code == 'fr' else '../'
        self.D = DED_LANGS.get(code)   # pages dédiées de cette langue (None : aucune)
        os.makedirs(self.out, exist_ok=True)

    def rel_page(self, page):
        return page + '.html'

    @property
    def I(self):
        return PARCOURS.get(self.c, PARCOURS['fr'])

    def blog_url(self, slug='blog'):
        """Pages du blog (22/12/2026) : en français seulement, à la racine du site ; les autres langues y renvoient."""
        return f"{self.rel}{slug}.html"

    def url(self, page):
        p = '' if page == 'index' else page + '.html'
        return f"{SITE}/{p}" if self.c == 'fr' else f"{SITE}/{self.c}/{p}"

    def app_url(self, path):
        """Adresse d'une page de la plateforme des comptes (site.conf, clé app=) dans la langue de la page.
        La plateforme existe en fr/en/ar/ru ; les pages es/de renvoient vers l'anglais."""
        return f"{APP}/{self.c if self.c in ('fr', 'en', 'ar', 'ru') else 'en'}/{path}"

    def login_url(self):
        return self.app_url('login') if APP else LOGIN

    def acces_url(self, base):
        """Page de connexion d'un des accès de l'équipe, dans la langue de la page."""
        return f"{base}/{self.c if self.c in ('fr', 'en', 'ar', 'ru') else 'en'}/login"

    def acces_liens(self, sep=' · ', cls='', equipe_seulement=False):
        """Les trois accès (étudiant, enseignant, gestion) ; un accès sans adresse n'est pas affiché."""
        e, p, g = ACCES.get(self.c, ACCES['fr'])
        c = f' class="{cls}"' if cls else ''
        liens = [] if equipe_seulement else [f'<a{c} href="{self.login_url()}">{e}</a>']
        if APP_ENSEIGNANT:
            liens.append(f'<a{c} href="{self.acces_url(APP_ENSEIGNANT)}">{p}</a>')
        if APP_GESTION:
            liens.append(f'<a{c} href="{self.acces_url(APP_GESTION)}">{g}</a>')
        return sep.join(liens)

    # 21/11/2026 (référencement) : la vitrine, domaine principal, ne liait pas les pages
    # publiques de l'espace élèves (professeurs, articles, ressources) — Google les
    # découvrait mal et leur donnait peu de poids. Liens dans le pied de page de chaque page.
    def liens_espace_eleves(self, f, *cles):
        if not APP:
            return ''
        chemins = {'profs': 'professeurs', 'articles': 'articles', 'ressources': 'ressources'}
        return ''.join(f'<li><a href="{self.app_url(chemins[k])}">{f[k]}</a></li>' for k in cles)

    def register_url(self):
        return self.app_url('inscription') if APP else REGISTER   # 21/11/2026 : plus de lien vers le renvoi /register

    # Parcours : dès que la plateforme est reliée (app=), « Demander un essai gratuit » et
    # « Commencer maintenant » y mènent DIRECTEMENT — aucune page intermédiaire sur le site.
    def cta_flottant(self, cta_essai=None):
        if not cta_essai:
            return f'<aside aria-label="{self.I['btn_insc']}"><a class="btn btn-orange cta-float" id="ctafloat" href="{self.insc_url()}">{self.I['btn_insc']}</a></aside>'
        t = CTA_ESSAI.get(self.c, CTA_ESSAI['en'])
        return (f'<aside aria-label="{t[0]}"><a class="btn btn-navy cta-float cta-essai" id="ctafloat" href="{cta_essai}">'
                f'<span>{t[0]} <span class="arr">→</span></span><span class="cta-sub">{t[1]}</span></a></aside>')

    def essai_url(self):
        return self.app_url('essai') if APP else 'essai.html'

    def insc_url(self, query=''):
        return (self.app_url('inscription') if APP else 'inscription.html') + (('?' + query) if query else '')

    def head(self, title, desc, page, extra='', ariane=None, langs=None, variantes=None):
        L = self.L; m = L['meta']
        noindex = '\n<meta name="robots" content="noindex, nofollow">' if PREVIEW else ''
        pp = '' if page == 'index' else page + '.html'
        hreflang = '\n'.join(f'<link rel="alternate" hreflang="{c}" href="{SITE}/{"" if c=="fr" else c+"/"}{pp}">' for c in (langs or LANGS))
        if variantes:
            hreflang = '\n'.join(f'<link rel="alternate" hreflang="{c}" href="{u}">' for c, u in variantes)
        x_default = dict(variantes)['fr'] if variantes else f'{SITE}/{pp}'
        org = json.dumps({"@context":"https://schema.org","@type":"EducationalOrganization","name":"Al-Fissah","alternateName":["École Al-Fissah","Institut Al-Fissah","AL-FISSAH","الفصاح"],"url":SITE,"logo":LOGO_ABS,
                          "description":m['org_desc'],"email":"contact@al-fissah.com",
                          "sameAs":["https://www.instagram.com/ecolealfissah/","https://twitter.com/AlFissah","https://www.youtube.com/@ecole-al-fissah"]}, ensure_ascii=False)
        # Données structurées : l'école partout ; le site (accueil) ; le fil d'Ariane (pages internes indexables).
        ld = [org]
        if page == 'index':
            ld.append(json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": "Al-Fissah", "alternateName": ["École Al-Fissah", "AL-FISSAH", "الفصاح"], "url": SITE + '/', "inLanguage": m['html_lang']}, ensure_ascii=False))
        elif page not in ('404', 'essai', 'inscription'):
            etapes = [(L['nav']['accueil'], self.url('index'))] + (ariane or [(title.split(' — ')[0].replace('&amp;', '&'), self.url(page))])
            ld.append(json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(etapes)]}, ensure_ascii=False))
        ld_html = '\n'.join(f'<script type="application/ld+json">{x}</script>' for x in ld)
        return f'''<!DOCTYPE html>
<html lang="{m['html_lang']}" dir="{m.get('dir','ltr')}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0D204E">{noindex}
<link rel="icon" type="image/png" sizes="48x48" href="/assets/img/favicon.png">
<link rel="shortcut icon" href="/favicon.ico">
<link rel="canonical" href="{self.url(page)}">
{hreflang}
<link rel="alternate" hreflang="x-default" href="{x_default}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{LOGO_ABS}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Al-Fissah">
<meta property="og:url" content="{self.url(page)}">
<meta property="og:locale" content="{m['og_locale']}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{LOGO_ABS}">
{fonts_preload(self.c, self.rel)}{'<link rel="preload" href="' + self.rel + FULL_IMG + '" as="image">' if page == 'index' else ''}
<style>{fonts_css(self.c, self.rel, page)}</style>
{("<style>" + CSS_INLINE + "</style>") if INLINE else f'<link rel="stylesheet" href="{self.rel}assets/style.css?v={ASSET_VER}">'}
{ld_html}
<script>window.I18N={json.dumps(L['js'], ensure_ascii=False)};</script>{('<script>window.AF_GOOGLE=' + json.dumps({'tag': GOOGLE_TAG, 'ads': GOOGLE_ADS, 'gtm': GOOGLE_GTM}) + ';</script>') if GOOGLE_ACTIF else ''}
{'<script>try{document.documentElement.classList.add(sessionStorage.getItem("af-intro")?"intro-seen":"intro-on")}catch(e){document.documentElement.classList.add("intro-on")}</script>' if page == 'index' else ''}
{extra}
</head>
<body class="lang-{self.c}">
'''

    def langswitch(self, page):
        p = 'index.html' if page == 'index' else page + '.html'
        k_ded = ded_cle(page)
        cible = lambda c: p if k_ded is None else (ded_slug(c, k_ded) + '.html' if c in ded_langues(k_ded) else 'programmes.html')
        if page == DED.ECOLE_SLUG:   # page « École de langue arabe en ligne » : français seulement → accueil des autres langues
            cible = lambda c: p if c == 'fr' else 'index.html'
        if page == 'blog' or page.startswith('blog-'):   # blog : français seulement → accueil des autres langues
            cible = lambda c: p if c == 'fr' else 'index.html'
        items = ''.join(f'<a href="{self.rel}{"" if c=="fr" else c+"/"}{cible(c)}" hreflang="{c}" lang="{c}"{" class=\"on\"" if c==self.c else ""}>{LANG_NAMES[c]}</a>' for c in LANGS)
        return f'<div class="langsw"><button type="button" class="langbtn" aria-haspopup="true" aria-expanded="false" aria-label="{self.c.upper()} — {self.L["nav"]["language"]}">{self.c.upper()}<span aria-hidden="true"> ▾</span></button><div class="langmenu">{items}</div></div>'

    def chrome(self, page, home=False, cta_essai=None):
        """Barre flottante (collée en bas sur téléphone) : l'ESSAI GRATUIT sur toutes les pages (décision du 05/12/2026).
        cta_essai : adresse du formulaire d'essai, avec la matière pour les pages d'annonces (?matiere=…) ;
        sans elle, le formulaire d'essai simple."""
        L = self.L; n = L['nav']
        # Écran d'ouverture : décoratif (le nom de l'école y est tapé lettre à lettre) → caché aux lecteurs d'écran.
        loader = f'''<div id="loader" aria-hidden="true">
  <div class="ld-bg" aria-hidden="true"></div>
  <div class="ld-dots" aria-hidden="true"></div>
  {LD_SYMS}
  <div class="ld-box">
    <span class="ld-ring" aria-hidden="true"></span>
    <span class="ld-stage">
      <span class="ld-halo" aria-hidden="true"></span>
      <span class="ld-logo-wrap"><img class="ld-logo" src="{self.rel + FULL_IMG}" width="{FULL_W}" height="{FULL_H}" alt="" fetchpriority="high" onerror="this.style.display='none'"></span>
    </span>
    <div class="word"><span id="typew"></span><span class="caret"></span></div>
    <div class="word-sub" id="typew-sub"></div>
    <div class="ld-line-wrap" aria-hidden="true"><div class="ld-line"></div><span class="ld-spark"></span></div>
  </div>
</div>
''' if home else ''
        nav = [('index.html', n['accueil'], 'index'), ('programmes.html', n['programmes'], 'programmes'), ('tarifs.html', n['tarifs'], 'tarifs'),
               ('faq.html', n['faq'], 'faq'), ('temoignages.html', n['temoignages'], 'temoignages'), ('reglement.html', n['reglement'], 'reglement'),
               ('a-propos.html', n['apropos'], 'a-propos'), ('contact.html', n['contact'], 'contact')]   # « Règlement intérieur » dans le menu : demande du client (11/09)
        # menu de bureau sans « Accueil » (le logo y mène) pour laisser la place au bouton « Demander un essai gratuit » ; le menu mobile le garde
        menu = '\n      '.join(f'<li><a href="{h}"{" class=\"active\"" if k == page else ""}>{l}</a></li>' for h, l, k in nav if k != 'index')
        mob = '\n    '.join(f'<a href="{h}">{l}</a>' for h, l, k in nav)
        return loader + f'''<div id="progress" aria-hidden="true"></div>
<button class="totop" id="totop" aria-label="{n['totop']}">↑</button>
{self.cta_flottant(cta_essai or self.essai_url())}

<div class="dots" aria-hidden="true"></div>
<div class="aur a1" aria-hidden="true"></div>
<div class="aur a2" aria-hidden="true"></div>
<div class="blob b1" aria-hidden="true"></div>
<div class="blob b2" aria-hidden="true"></div>
<div class="blob b3" aria-hidden="true"></div>
<canvas id="floatsyms" aria-hidden="true"></canvas>

<header id="hd">
  <div class="wrap nav">
    <a class="logo" href="index.html"><img class="logomark" src="{self.rel + MARK_IMG}" width="{MARK_W}" height="{MARK_H}" alt="Al-Fissah" onerror="this.style.display='none';this.nextElementSibling.style.display='grid'"><span class="mark" style="display:none">A</span><span class="logo-sep" aria-hidden="true"></span><img class="logoname" src="{self.rel + NAME_IMG}" width="{NAME_W}" height="{NAME_H}" alt="" onerror="this.style.display='none'"></a>
    <ul class="menu">
      {menu}
    </ul>
    <div class="nav-right">
      {self.langswitch(page)}
      <a class="hd-login" href="{self.login_url()}">{n['login']}</a>
      <a class="btn btn-orange login" id="hd-essai" href="{self.essai_url()}"><span class="lbl-long">{self.I['btn_essai']}</span><span class="lbl-short">{self.I['btn_essai_court']}</span> <span class="login-sub">{L['nav']['essai_sub']}</span></a>
      <button class="burger" id="burger" aria-label="{n['menu']}" aria-expanded="false"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>

<div class="mobmenu" id="mobmenu" aria-hidden="true">
  <nav>
    {mob}
    <a href="{self.blog_url()}">{n['blog']}</a>
    <a class="btn btn-orange" href="{self.insc_url()}">{self.I['btn_insc']}</a>
    <a class="btn btn-navy" href="{self.essai_url()}">{self.I['btn_essai']}</a>
    <a class="btn btn-navy" href="{self.login_url()}">{n['login_full']}</a>
    {self.acces_liens(sep='', cls='mob-acces', equipe_seulement=True)}
  </nav>
</div>

<main id="contenu">
'''

    def footer(self):
        L = self.L; f = L['footer']; n = L['nav']
        # 21/11/2026 (PageSpeed, accessibilité) : le contenu de chaque page est dans
        # <main> (ouvert à la fin de chrome(), fermé ici) — repère « contenu
        # principal » pour les lecteurs d'écran.
        return f'''
</main>
<footer class="site">
  <div class="wrap">
    <div class="cols">
      <div>
        <a class="logo" href="index.html" style="color:#fff"><img class="logomark" src="{self.rel + MARKW_IMG}" width="{MARK_W}" height="{MARK_H}" alt="Al-Fissah" loading="lazy" onerror="this.style.display='none';this.nextElementSibling.style.display='grid'"><span class="mark" style="display:none;background:#fff;color:var(--navy)">A</span><span class="logo-sep" aria-hidden="true"></span><img class="logoname" src="{self.rel + NAMEW_IMG}" width="{NAME_W}" height="{NAME_H}" alt="" loading="lazy" onerror="this.style.display='none'"></a>
        <p style="margin-top:.9rem;max-width:26rem">{f['desc']}</p>
        <div class="socials">
          <a href="https://www.instagram.com/ecolealfissah/" aria-label="Instagram" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg></a>
          <a href="https://twitter.com/AlFissah" aria-label="X / Twitter" target="_blank" rel="noopener"><svg viewBox="0 0 24 24"><path d="M4 4l6.5 8.5L4 20h2.2l5.3-6.1L16 20h4l-6.8-9L19.5 4h-2.2l-4.9 5.6L8 4z"/></svg></a>
          <a href="https://www.youtube.com/watch?v=MNiWkEPoGNw" aria-label="YouTube" target="_blank" rel="noopener"><svg viewBox="0 0 24 24"><path d="M22 8.2a3 3 0 0 0-2.1-2.1C18 5.6 12 5.6 12 5.6s-6 0-7.9.5A3 3 0 0 0 2 8.2 31 31 0 0 0 1.6 12 31 31 0 0 0 2 15.8a3 3 0 0 0 2.1 2.1c1.9.5 7.9.5 7.9.5s6 0 7.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .4-3.8 31 31 0 0 0-.4-3.8zM10 15V9l5.2 3z"/></svg></a>
        </div>
      </div>
      <div>
        <p class="fh">{f['col1']}</p>
        <ul>
          <li><a href="a-propos.html">{n['apropos']}</a></li>
          <li><a href="programmes.html">{f['prog_ind']}</a></li>
          <li><a href="tarifs.html">{n['tarifs']}</a></li>
          <li><a href="temoignages.html">{n['temoignages']}</a></li>
          <li><a href="{self.essai_url()}">{f['essai']}</a></li>
          {self.liens_espace_eleves(f, 'profs')}
          {f'<li><a href="{self.D.ECOLE_SLUG}.html">{self.D.ECOLE["titre"]}</a></li>' if hasattr(self.D, 'ECOLE') else ''}{''.join(f'<li><a href="{ded_slug(self.c, k)}.html">{self.D.PAGES[k]["titre"]}</a></li>' for k in self.D.ORDRE) if self.D else ''}
        </ul>
      </div>
      <div>
        <p class="fh">{f['col2']}</p>
        <ul>
          <li><a href="faq.html">{f['faq']}</a></li>
          <li><a href="reglement.html">{n['reglement']}</a></li>
          {self.liens_espace_eleves(f, 'articles', 'ressources')}
          <li><a href="{self.blog_url()}">{n['blog']}</a></li>
          <li><a href="contact.html">{f['contact']}</a></li>
          <li><a href="mentions-legales.html">{n['mentions']}</a></li>{self.lien_cookies()}
        </ul>
      </div>
    </div>
    <div class="base">
      <span>© 2020–{YEAR} Al-Fissah — {f['copy']}</span>
      <span><a href="{self.register_url()}">{f['register']}</a></span>
    </div>
  </div>
</footer>

{self.bandeau_cookies()}{("<script>" + JS_INLINE + "</script>") if INLINE else f'<script src="{self.rel}assets/main.js?v={ASSET_VER}"></script>'}{('<script>' + GOOGLE_JS + '</script>') if GOOGLE_ACTIF else ''}
</body>
</html>
'''

    # 30/11/2026 (Google Ads) : bandeau « Accepter / Refuser » et lien « Cookies » — seulement
    # quand la mesure Google est active (site.conf : google_tag= / google_ads=). Masqué au départ ;
    # GOOGLE_JS l'affiche tant qu'aucun choix n'est fait. Les deux boutons ont le même poids.
    def bandeau_cookies(self):
        if not GOOGLE_ACTIF:
            return ''
        t, plus, non, oui, _ = COOKIES.get(self.c, COOKIES['en'])
        return (f'<style>{COOKIES_CSS}</style><section id="af-cookies" class="afck" role="region" aria-label="{non} / {oui}" hidden>'
                f'<p>{t} <a href="mentions-legales.html#cookies">{plus}</a></p>'
                f'<div class="afb"><button type="button" class="non" data-cookies-non>{non}</button>'
                f'<button type="button" class="oui" data-cookies-oui>{oui}</button></div></section>')

    def lien_cookies(self):
        if not GOOGLE_ACTIF:
            return ''
        return f'<li><button type="button" class="lien-cookies" data-cookies>{COOKIES.get(self.c, COOKIES["en"])[4]}</button></li>'

    def page_hero(self, crumb, h1, lead, updated=None):
        u = f'<span class="updated">{self.L["common"]["updated"]} {updated}</span>' if updated else ''
        return f'''<div class="page-hero">
  <div class="wrap">
    <p class="crumbs"><a href="index.html">{self.L['nav']['accueil']}</a> › {crumb}</p>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    {u}
  </div>
</div>
'''

    def write(self, name, html):
        with open(os.path.join(self.out, name), 'w', encoding='utf-8') as f: f.write(html)

    def qa(self, q, a, cls=''):
        return f'<div class="qa"><button aria-expanded="false">{q}<span class="chev">▾</span></button><div class="ans"><div class="{cls}">{a}</div></div></div>'

    # ------------------------------------------------------------ pages
    def build_index(self):
        L = self.L; H = L['home']; F = L['form']; P = L['progs']; c = L['common']
        cr = CLASSROOM_RAW
        for a, b in H['classroom'].items(): cr = cr.replace(a, b)
        # ⚠ Un programme de plus que d'illustrations ne doit pas casser la
        #   page : on tourne sur les listes au lieu d'indexer à l'aveugle.
        ios = ['io io-l', 'io d1', 'io io-r d2', 'io io-l d1', 'io d2', 'io io-r d3']
        cards = ''.join(f'''      <article class="prog tilt io {ios[i % len(ios)]}">
        {PICS[i % len(PICS)]}
        <div class="num">{i+1:02d}</div>
        <h3>{p['titre']}</h3>
        <div class="facts">{''.join(f'<span>{x}</span>' for x in p['facts'])}</div>
        <p>{p['court']}</p>
        <a class="more" href="programmes.html#{p['id']}">{c['discover']} →</a>
      </article>
''' for i, p in enumerate(P['items']))
        steps = ''.join(f'<div class="jstep"><span class="n">{i+1}</span><b>{t}</b><span>{d}</span></div>' for i, (t, d) in enumerate(H['journey']))
        pillars = ''.join(f'<div class="pillar io {x}"><div class="ar">{ar}</div><h3>{t}</h3>{body}</div>' for (ar, t, body), x in zip(H['pillars'], ['io-l', 'd1', 'io-r d2']))
        checks_ad = ''.join(f'<li>{x}</li>' for x in H['adultes_checks'])
        checks_app = ''.join(f'<li>{x}</li>' for x in H['app_checks'])
        phone = ''.join(f'<div class="item"><b>{a}</b><span>{b}</span></div>' for a, b in H['phone'])
        # Quatre formules : 1, 2 (« la plus choisie », étiquette discrète), 3 (« conseillée », mise en avant), binôme.
        plans = ''
        for i, (t, price, per, feats) in enumerate(H['plans']):
            reco, top = (i == 2), (i == 1)
            x = ['io io-l', 'io d1', 'featured io d2', 'io io-r d3'][i] + (' popular' if top else '')
            attr = f' data-badge="{L["tarifs"]["badge_reco"]}"' if reco else (f' data-badge="{L["tarifs"]["badge"]}"' if top else '')
            bt = 'btn-orange' if reco else 'btn-navy'
            plans += f'<div class="plan {x}"{attr}><h3>{t}</h3><div class="price">{price}<small>/{c["session"]}</small></div><div class="per">{per}</div><ul>{"".join(f"<li>{f}</li>" for f in feats)}</ul><a class="btn {bt}" href="tarifs.html">{c["details"]}</a></div>'
        posts = ''.join(f'<a class="post" href="{self.blog_url(u)}"><span class="post-tag">{tag}</span><b>{t}</b><span class="post-meta">Blog Al-Fissah · {d}</span></a>' for u, tag, t, d in H['posts'])
        videotheque = self.videotheque()
        quotes = ''.join(f'<blockquote class="quote io {x}"><span class="stars">★★★★★</span><p>{q}</p><footer>{w}</footer></blockquote>' for (q, w), x in zip(H['quotes'], ['io-l', 'io-z d1', 'io-r d2']))
        faq = ''.join(self.qa(q, a) for q, a in H['faq'])
        appdl = self.appdl()
        html = f'''<div class="hero">
  <div class="wrap hero-grid">
    <div class="reveal-seq">
      <span class="badge"><span class="dot"></span> {H['badge']}</span>
      <h1>{H['h1_pre']} <span class="hl">{H['h1_hl']}<svg viewBox="0 0 300 14" preserveAspectRatio="none"><path d="M4 10 C 60 3, 120 12, 180 7 S 270 4, 296 9"/></svg></span>{H['h1_post']}</h1>
      <p class="lead">{H['lead']}</p>
      <div class="hero-cta">
        <a class="btn btn-orange btn-hero" href="{self.insc_url()}">{self.I['btn_insc']} <span class="arr">→</span></a>
        <a class="btn btn-ghost btn-hero" href="programmes.html"><span class="ico">▸</span> {H['cta2']}</a>
      </div>
      <p class="hero-note">{' &nbsp;·&nbsp; '.join(f'<b>✓</b> {x}' for x in H['note'])}</p>
    </div>
    {cr}
  </div>
</div>

<div class="journey"><div class="wrap"><div class="jgrid io" id="jgrid"><div class="jline" aria-hidden="true"><i></i></div>{steps}</div></div></div>

<section id="methode"><div class="wrap">
  <div class="head center io"><span class="kick">{H['methode_kick']}</span><h2>{H['methode_h2']}</h2><p>{H['methode_p']}</p></div>
  <div class="pillars">{pillars}</div>
</div></section>

<section id="programmes"><div class="wrap">
  <div class="head io"><span class="kick">{H['prog_kick']}</span><h2>{H['prog_h2']}</h2><p>{H['prog_p']}</p></div>
  <div class="progs">
{cards}  </div>
</div></section>
{self.nos_cours()}
{videotheque}

<section id="adultes"><div class="wrap split">
  <div class="io io-l">
    <div class="head" style="margin-bottom:0"><span class="kick">{H['adultes_kick']}</span><h2>{H['adultes_h2']}</h2><p>{H['adultes_p']}</p></div>
    <ul class="checks">{checks_ad}</ul>
  </div>
  <div class="panel io io-r d1"><p class="big">{' · '.join(f'<span>{w}</span>' for w in H['big'])}</p><p class="trad">{H['big_sub']}</p></div>
</div></section>

{appdl}

<section id="tarifs"><div class="wrap">
  <div class="head center io"><span class="kick">{L['nav']['tarifs']}</span><h2>{H['tarifs_h2']}</h2><p>{H['tarifs_p']}</p></div>
  <div class="plans">{plans}</div>
  <p class="tarif-note">{H['tarifs_note']} <a href="tarifs.html">{H['tarifs_all']} →</a></p>
</div></section>

<section id="blog"><div class="wrap">
  <div class="head center io"><span class="kick">{H['blog_kick']}</span><h2>{H['blog_h2']}</h2><p>{H['blog_p']}</p></div>
  <div class="posts io d1">{posts}</div>
  <p class="tarif-note"><a href="{self.blog_url()}">{H['blog_all']}</a> · <a href="{YT_CHANNEL}" target="_blank" rel="noopener">{H['yt']}</a></p>
</div></section>

<section id="avis"><div class="wrap">
  <div class="head center io"><span class="kick">{L['nav']['temoignages']}</span><h2>{H['avis_h2']}</h2></div>
  <div class="quotes">{quotes}</div>
  <p class="tarif-note"><a href="temoignages.html">{H['avis_all']} →</a></p>
</div></section>

<section id="faq"><div class="wrap">
  <div class="head center io"><span class="kick">FAQ</span><h2>{H['faq_h2']}</h2></div>
  <div class="faq io d1">{faq}</div>
  <p class="tarif-note"><a href="faq.html">{H['faq_all']} →</a></p>
</div></section>

<section id="inscription" class="ctasec"><div class="wrap">
  <div class="ctabox io io-z">
    <span class="kick">{self.I['box_kick']}</span>
    <h2>{self.I['box_h2']}</h2>
    <p>{self.I['box_p']}</p>
    <ul class="checks">{''.join(f'<li>{x}</li>' for x in F['checks'])}</ul>
    <div class="cta-duo">
      <a class="btn btn-orange big" href="{self.insc_url()}">{self.I['btn_insc']} <span class="arr">→</span></a>
      <a class="btn btn-ghost big" href="{self.essai_url()}">{self.I['btn_essai']}</a>
    </div>
  </div>
</div></section>
'''
        self.write('index.html', self.head(L['meta']['title_home'], L['meta']['desc_home'], 'index') + self.chrome('index', home=True) + html + self.footer())

    def build_programmes(self):
        L = self.L; P = L['progs']; c = L['common']
        toc = ''.join(f'<li><a href="#{p["id"]}">{p["titre"]}</a></li>' for p in P['items'])
        secs = ''
        for i, p in enumerate(P['items']):
            secs += f'''<article class="pdetail io {'io-l' if i % 2 == 0 else 'io-r'}" id="{p['id']}">
  <div class="pd-head"><div class="pd-ar">{p['ar']}</div><div><span class="kick">{p['tag']}</span><h2>{p['titre']}</h2><div class="facts">{''.join(f'<span>{x}</span>' for x in p['facts'])}</div></div></div>
  <div class="prose">{p['long']}</div>
  <div class="pd-actions"><a class="btn btn-orange" href="{self.insc_url(f"programme={p['id']}")}">{p['cta']} <span class="arr">→</span></a><a class="btn btn-ghost" href="tarifs.html">{c['see_prices']}</a></div>{self.liens_dedies(p['id'])}
</article>
'''
        html = self.page_hero(L['nav']['programmes'], P['h1'], P['lead']) + f'''<div class="page"><div class="wrap">
  <aside class="toc"><b>{L['nav']['programmes']}</b><ol>{toc}</ol><p class="toc-note">{P['toc_note']}</p></aside>
  <div class="pd-list">{secs}</div>
</div></div>
'''
        def strip_tags(t): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).replace('&nbsp;', ' ').strip()
        courses = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {"@type": "Course", "name": strip_tags(p['titre']), "description": strip_tags(p['court']),
             "url": self.url('programmes') + '#' + p['id'], "inLanguage": "ar",
             "provider": {"@type": "EducationalOrganization", "name": "Al-Fissah", "url": SITE},
             **fiche_cours(p['id'], self.url('tarifs'))}} for i, p in enumerate(P['items'])]}, ensure_ascii=False)
        self.write('programmes.html', self.head(P['title'], P['desc'], 'programmes', f'<script type="application/ld+json">{courses}</script>') + self.chrome('programmes') + html + self.footer())

    def appdl(self):
        """Section « Téléchargez notre application » (06/11/2026) : téléphones et PC animés + Google Play, App Store, Microsoft Store."""
        H = self.L['home']; r = self.rel
        pc = APP_PC.get(self.c) or APP_PC.get('en')
        def tel(ecran): return APP_TEL.get((ecran, self.c)) or APP_TEL[(ecran, 'en')]
        pc_html = (f'<div class="ad-pc"><div class="ad-pc-scr"><img src="{r + pc}" width="720" height="405" alt=""></div><div class="ad-pc-foot"></div></div>' if pc else '')
        checks = ''.join(f'<li>{x}</li>' for x in H['app_checks'])
        waves = ''.join(f'<use href="#adw" y="{y}"/>' for y in range(4, 180, 14))
        ico_apple = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.4 12.6c0-2.6 2.1-3.8 2.2-3.9-1.2-1.8-3.1-2-3.7-2-1.6-.2-3.1.9-3.9.9-.8 0-2-.9-3.4-.9-1.7 0-3.3 1-4.2 2.6-1.8 3.1-.5 7.7 1.3 10.2.8 1.2 1.8 2.6 3.1 2.5 1.2 0 1.7-.8 3.2-.8s1.9.8 3.2.8c1.3 0 2.2-1.2 3-2.4.9-1.4 1.3-2.7 1.3-2.8 0 0-2.6-1-2.6-4.2zM13.9 5c.7-.8 1.1-1.9 1-3-1 0-2.1.7-2.8 1.5-.6.7-1.2 1.8-1 2.9 1 .1 2.1-.6 2.8-1.4z"/></svg>'
        ico_play = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#00d7fe" d="M3.6 1.8 13.5 12l-9.9 10.2c-.4-.2-.6-.6-.6-1.1V2.9c0-.5.2-.9.6-1.1z"/><path fill="#ffce00" d="m16.9 8.6-3.4 3.4 3.4 3.4 3.8-2.2c1.1-.6 1.1-1.7 0-2.3z"/><path fill="#ff3a44" d="M13.5 12 3.6 22.2c.4.2.9.2 1.4-.1l11.9-6.7z"/><path fill="#00f076" d="M16.9 8.6 5 1.9c-.5-.3-1-.3-1.4-.1L13.5 12z"/></svg>'
        ico_ms = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#f25022" d="M2 2h9.5v9.5H2z"/><path fill="#7fba00" d="M12.5 2H22v9.5h-9.5z"/><path fill="#00a4ef" d="M2 12.5h9.5V22H2z"/><path fill="#ffb900" d="M12.5 12.5H22V22h-9.5z"/></svg>'
        def badge(k, ico, small, big):
            return f'<a class="ad-store" href="{STORES[k]}" target="_blank" rel="noopener">{ico}<span><small>{small}</small><b>{big}</b></span></a>'
        # Google Play / App Store : masqués tant que appli_publiee=non (site.conf) — fiches pas encore publiques.
        stores = ((badge('android', ico_play, H['store_android'], 'Google Play')
                   + badge('ios', ico_apple, H['store_ios'], 'App Store')) if APPLI_PUBLIEE else '')                  + badge('windows', ico_ms, H['store_ms'], 'Microsoft Store')
        return f'''<section id="app"><div class="wrap"><div class="appdl">
  <div class="ad-waves" aria-hidden="true"><svg viewBox="0 0 1200 180" preserveAspectRatio="none"><defs><path id="adw" d="M-200 10 Q -150 0 -100 10 T 0 10 T 100 10 T 200 10 T 300 10 T 400 10 T 500 10 T 600 10 T 700 10 T 800 10 T 900 10 T 1000 10 T 1100 10 T 1200 10 T 1300 10 T 1400 10"/></defs><g class="ad-wg">{waves}</g></svg></div>
  <div class="ad-mark" aria-hidden="true"></div>
  <div class="ad-grid">
    <div class="ad-viz io io-l" aria-hidden="true">
      {pc_html}
      <div class="ad-ph ad-ph1"><div class="ad-ph-in"><span class="ad-notch"></span><img class="ad-shot" src="{r + tel('accueil')}" width="390" height="844" alt=""></div></div>
      <div class="ad-ph ad-ph2"><div class="ad-ph-in"><span class="ad-notch"></span><img class="ad-shot" src="{r + tel('planning')}" width="390" height="844" alt=""></div></div>
    </div>
    <div class="ad-txt io io-r d1">
      <span class="kick">{H['app_kick']}</span>
      <h2>{H['app_h2']}</h2>
      <p>{H['app_p']}</p>
      <ul class="checks">{checks}</ul>
      <p class="ad-from">{H['dl_from']}</p>
      <div class="ad-stores">{stores}</div>
    </div>
  </div>
</div></div></section>'''

    def videotheque(self):
        # Section « Vidéos » de l'accueil : lecteur + onglets par thème + vignettes (youtube.json).
        L = self.L; H = L['home']; V = H['vid']
        def esc(t): return t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
        def label(lb):
            if lb[0] == 'book': return f'{H["book"]} {lb[1]} · {H["unit"]} {lb[2]}'
            if lb[0] == 'lesson': return f'{V["lesson"]} {lb[1]} · {lb[2]}' if lb[2] else f'{V["lesson"]} {lb[1]}'
            return lb[1]
        def sublabel(sb):
            if sb[0] == 'book': return f'{H["book"]} {sb[1]}'
            return f'{V["part"]} {sb[1]} · {sb[2]}' if sb[2] else f'{V["part"]} {sb[1]}'
        player = f'<div class="video-frame"><button type="button" class="poster yt-poster" data-yt="{YT_DEFAULT}" aria-label="{esc(H["video_h2"])}"><img src="https://i.ytimg.com/vi/{YT_DEFAULT}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"><span class="play" aria-hidden="true"><svg viewBox="0 0 24 24" width="34" height="34" fill="#fff"><path d="M8 5v14l11-7z"/></svg></span><span class="cap">{H["video_h2"]}</span></button></div><p class="vcap"><span class="vnow">{V["now"]}</span> <b class="vtitle">{H["video_p"]}</b></p>'
        if not VIDEOS:
            return f'<section id="video"><div class="wrap"><div class="videowrap io io-z"><div class="head center"><span class="kick">{H["video_kick"]}</span><h2>{H["video_h2"]}</h2><p>{H["video_p"]}</p></div>{player}</div></div></section>'
        tabs, panels = '', ''
        for i, c in enumerate(VIDEOS):
            on = ' is-on' if i == 0 else ''
            tabs += f'<button type="button" class="vtab{on}" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-cat="{c["id"]}">{V["cats"][c["id"]]} <small>{len(c["videos"])}</small></button>'
            chips = ''.join(f'<button type="button" class="vchip{" is-on" if k == c["default"] else ""}" data-sub="{k}">{sublabel(sb)}</button>' for k, sb in c['subs'])
            cards = ''.join(f'<button type="button" class="vcard" data-yt="{vid}" data-sub="{sub}" data-title="{esc(label(lb))}"{"" if not c["subs"] or sub == c["default"] else " hidden"}><img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><span>{esc(label(lb))}</span></button>' for vid, sub, lb in c['videos'])
            more = V['playlist'] if 'playlist?list=' in c['url'] else V['channel']
            sub_html = f'<div class="vsub">{chips}</div>' if chips else ''
            panels += f'<div class="vpanel" role="tabpanel" data-cat="{c["id"]}"{"" if i == 0 else " hidden"}>{sub_html}<div class="vgrid">{cards}</div><p class="vmore"><a href="{c["url"]}" target="_blank" rel="noopener">{more} →</a></p></div>'
        return (f'<section id="video"><div class="wrap"><div class="videowrap io io-z">\n'
                f'  <div class="head center"><span class="kick">{V["kick"]}</span><h2>{V["h2"]}</h2><p>{V["p"]}</p></div>\n'
                f'  {player}\n'
                f'  <div class="vtabs" role="tablist">{tabs}</div>\n'
                f'  {panels}\n'
                f'</div></div></section>')

    def build_tarifs(self):
        L = self.L; T = L['tarifs']; c = L['common']
        def grid(duo):
            prog = 'arabe-adultes' if duo else 'coran'
            # Formule 3 « conseillée » (mise en avant), formule 2 « la plus choisie » (étiquette discrète).
            def card(h, e):
                cls = ' featured' if h == 3 else (' popular' if h == 2 else '')
                badge = T.get('badge_reco', '') if h == 3 else (T.get('badge', '') if h == 2 else '')
                attr = f' data-badge="{badge}"' if badge else ''
                return f'<div class="tcard{cls}"{attr}><span class="tf">{T["formule"]} {h}</span><div class="price">{e}&nbsp;€</div><div class="per">{T["per"].format(h=h)}</div><a class="btn {"btn-orange" if h == 3 else "btn-navy"}" href="{self.insc_url(f"formule={h}&amp;programme={prog}")}">{T["choose"]}</a></div>'
            s = ''.join(card(h, e) for h, e in FORMULES)
            if duo: s += f'<div class="tcard duo"><span class="tf">{T["duo"]}</span><div class="price">36&nbsp;€</div><div class="per">{T["duo_per"]}</div><a class="btn btn-navy" href="contact.html">{T["ask"]}</a></div>'
            return s
        values = ''.join(f'<div class="value"><div class="ar">{a}</div><b>{b}</b><p>{p}</p></div>' for a, b, p in T['values'])
        html = self.page_hero(L['nav']['tarifs'], T['h1'], T['lead']) + f'''<div class="page"><div class="wrap single tarifs-page">
  <div class="head io"><span class="kick">{T['arabe_kick']}</span><h2>{T['arabe_h2']}</h2><p>{T['arabe_p']}</p></div>
  <div class="tgrid io d1">{grid(True)}</div>
  <div class="head io" style="margin-top:4rem"><span class="kick">{T['coran_kick']}</span><h2>{T['coran_h2']}</h2><p>{T['coran_p']}</p></div>
  <div class="tgrid io d1">{grid(False)}</div>
  <article class="prose" style="margin-top:4rem">
    <h2>{T['good_h2']}</h2><div class="values">{values}</div>
    <h2>{T['pay_h2']}</h2>{T['pay_body']}
    <div class="note"><b>{T['note_b']}</b> {T['note_p']} <a href="{self.essai_url()}">{c['request']}</a></div>
  </article>
</div></div>
'''
        self.write('tarifs.html', self.head(T['title'], T['desc'], 'tarifs') + self.chrome('tarifs') + html + self.footer())

    def build_faq(self):
        L = self.L; Q = L['faq']
        ld = json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q, a in Q['items']]}, ensure_ascii=False)
        html = self.page_hero('FAQ', Q['h1'], Q['lead']) + f'''<div class="page"><div class="wrap single">
  <div class="faq wide io">{''.join(self.qa(q, a, 'prose-lite') for q, a in Q['items'])}</div>
  <div class="prose" style="margin-top:3rem"><div class="note"><b>{Q['note_b']}</b> <a href="contact.html">{Q['note_a']}</a>{Q['note_p']}</div></div>
</div></div>
'''
        self.write('faq.html', self.head(Q['title'], Q['desc'], 'faq', f'<script type="application/ld+json">{ld}</script>') + self.chrome('faq') + html + self.footer())

    def build_temoignages(self):
        L = self.L; T = L['temoignages']; M = L['common']['months']
        def fdate(d):
            y, m, dd = d.split('-'); return T['date_fmt'].format(d=int(dd), m=M[int(m) - 1], y=y)
        tags = T['tags']
        # Traduits dans la langue de la page quand la traduction existe ; le texte
        # original (français) reste lisible sous chaque témoignage.
        tr = testi_traduits(self.c)
        dir_ = 'rtl' if self.c == 'ar' else 'ltr'
        def carte(i, n, d, tag, body):
            if tr:
                corps = f'''{tr[i]}<details class="tt-orig"><summary>{T['orig']}</summary><div lang="fr" dir="ltr">{body}</div></details>'''
                attrs = f'lang="{self.c}" dir="{dir_}"'
            else:
                corps, attrs = body, 'lang="fr" dir="ltr"'
            return f'''<blockquote class="tcard-t io {'io-l' if i % 2 == 0 else 'io-r'}" {attrs}>
  <div class="tt-top"><span class="stars">★★★★★</span><span class="tt-tag">{tags.get(tag, tag)}</span></div>{corps}
  <footer><b>{n}</b><time datetime="{d}">{fdate(d)}</time></footer>
</blockquote>'''
        cards = ''.join(carte(i, *t) for i, t in enumerate(TESTI))
        ld = json.dumps({"@context":"https://schema.org","@type":"EducationalOrganization","name":"Al-Fissah","url":SITE,
              "aggregateRating":{"@type":"AggregateRating","ratingValue":"5","bestRating":"5","reviewCount":str(len(TESTI))},
              "review":[{"@type":"Review","author":{"@type":"Person","name":n},"datePublished":d,"inLanguage":self.c if tr else "fr","reviewRating":{"@type":"Rating","ratingValue":"5"},"reviewBody":strip(tr[i] if tr else b)[:500]} for i, (n, d, _, b) in enumerate(TESTI)]}, ensure_ascii=False)
        kids = sum(1 for x in TESTI if x[2] == 'Enfants')
        note_lang = f'<p class="lang-note">{T["lang_note_tr"] if tr else T["lang_note"]}</p>' if self.c != 'fr' else ''
        html = self.page_hero(L['nav']['temoignages'], T['h1'], T['lead'].format(n=len(TESTI))) + f'''<div class="page"><div class="wrap single tpage">
  <div class="stats io">
    <div class="stat"><div class="n">{len(TESTI)}</div><span>{T['s1']}</span></div>
    <div class="stat"><div class="n">★ 5/5</div><span>{T['s2']}</span></div>
    <div class="stat"><div class="n">{kids}</div><span>{T['s3']}</span></div>
    <div class="stat"><div class="n">2021</div><span>{T['s4']}</span></div>
  </div>
  {note_lang}
  <div class="tcols">{cards}</div>
  <div class="prose"><div class="note"><b>{T['note_b']}</b> {T['note_p']} <a href="{self.login_url()}">{T['note_a']}</a>.</div></div>
</div></div>
'''
        self.write('temoignages.html', self.head(T['title'], T['desc'], 'temoignages', f'<script type="application/ld+json">{ld}</script>') + self.chrome('temoignages') + html + self.footer())

    def build_reglement(self):
        L = self.L; R = L['reglement']
        toc = (f'<li class="intro"><a href="#principes">{R["intro_title"]}</a></li>' if R.get('intro') else '') + ''.join(f'<li><a href="#art-{i+1}">{t}</a></li>' for i, (t, _) in enumerate(R['articles']))
        intro = f'<h2 id="principes">{R["intro_title"]}</h2>{R["intro"]}' if R.get('intro') else ''
        arts = intro + ''.join(f'<h2 id="art-{i+1}"><span class="art">{R["article"]} {i+1}</span>{t}</h2>{b}' for i, (t, b) in enumerate(R['articles']))
        html = self.page_hero(L['nav']['reglement'], R['h1'], R['lead'], R['updated']) + f'''<div class="page"><div class="wrap">
  <aside class="toc"><b>{L['common']['toc']}</b><ol>{toc}</ol></aside>
  <article class="prose">{arts}</article>
</div></div>
'''
        self.write('reglement.html', self.head(R['title'], R['desc'], 'reglement') + self.chrome('reglement') + html + self.footer())

    def build_apropos(self):
        L = self.L; A = L['apropos']
        stats = ''.join(f'<div class="stat"><div class="n">{n}</div><span>{s}</span></div>' for n, s in A['stats'])
        values = ''.join(f'<div class="value"><div class="ar">{a}</div><b>{b}</b><p>{p}</p></div>' for a, b, p in A['values'])
        links = ''.join(f'<li><b>{t}</b><a href="{self.blog_url(u)}">{A["read"]} →</a></li>' for u, t in A['links'])
        html = self.page_hero(L['nav']['apropos'], A['h1'], A['lead']) + f'''<div class="page"><div class="wrap single"><article class="prose">
  <div class="stats">{stats}</div>
  <h2>{A['prog_h2']}</h2>{A['prog_body']}
  <h2>{A['is_h2']}</h2><div class="values">{values}</div>
  <h2>{A['coran_h2']}</h2>{A['coran_body']}
  <h2>{A['more_h2']}</h2><ul class="timeline">{links}</ul>
  <div class="note"><b>{A['note_b']}</b> {A['note_p']} <a href="{self.essai_url()}">{L['common']['request']}</a></div>
</article></div></div>
'''
        self.write('a-propos.html', self.head(A['title'], A['desc'], 'a-propos') + self.chrome('a-propos') + html + self.footer())

    def build_contact(self):
        L = self.L; C = L['contact']
        subj = ''.join(f'<option>{s}</option>' for s in C['subjects'])
        html = self.page_hero(L['nav']['contact'], C['h1'], C['lead']) + f'''<div class="page"><div class="wrap form-grid contact-grid">
  <div class="form-aside io io-l"><div class="support-grid one">
    <div class="sup"><div class="ico">✉</div><b>{C['mail_t']}</b><p>{C['mail_p']}</p><a class="btn btn-navy" href="mailto:contact@al-fissah.com">contact@al-fissah.com</a></div>
    <div class="sup"><div class="ico">🕘</div><b>{C['hours_t']}</b><p>{C['hours_p']}</p></div>
    <div class="sup"><div class="ico">▶</div><b>{C['new_t']}</b><p>{C['new_p']}</p><a class="btn btn-navy" href="{self.essai_url()}">{self.I['btn_essai']}</a></div>
  </div></div>
  <form id="contact-form" class="card-form io io-r d1" novalidate>
    <fieldset>
      <legend><i>✉</i> {C['form_t']}</legend>
      <div class="row2">
        <div class="field"><label for="c-nom">{C['nom']}</label><input id="c-nom" name="nom" type="text" required autocomplete="family-name"></div>
        <div class="field"><label for="c-prenom">{C['prenom']}</label><input id="c-prenom" name="prenom" type="text" required autocomplete="given-name"></div>
      </div>
      <div class="field"><label for="c-email">{L['form'].get("email","E-mail")}</label><input id="c-email" name="email" type="email" required autocomplete="email"></div>
      <div class="field"><label for="c-sujet">{C['sujet']}</label><select id="c-sujet" name="sujet" required><option value="">{L['form']['choose']}</option>{subj}</select></div>
      <div class="field"><label for="c-msg">{C['message']}</label><textarea id="c-msg" name="message" required></textarea></div>
      <div class="hp" aria-hidden="true"><label>Website <input id="c-website" name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
    </fieldset>
    <div class="form-actions"><button type="submit" class="btn btn-orange">{C['send']} <span class="arr">→</span></button></div>
    {f'<p class="form-rgpd">{C["rgpd"]}</p>' if C.get('rgpd') else ''}
    <p id="contact-status" class="form-status" hidden role="status" aria-live="polite"></p>
  </form>
</div></div>
'''
        self.write('contact.html', self.head(C['title'], C['desc'], 'contact') + self.chrome('contact') + html + self.footer())

    def build_mentions(self):
        L = self.L; M = L['mentions']
        toc = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in M['toc'])
        corps = M['body']
        if GOOGLE_ACTIF:   # 30/11/2026 : le paragraphe « Cookies » dit la vérité sur la mesure Google
            corps = re.sub(r'(<h2 id="cookies">.*?</h2>).*?(?=<h2 )', lambda m: m.group(1) + COOKIES_MENTIONS.get(self.c, COOKIES_MENTIONS['en']), corps, count=1, flags=re.S)
        html = self.page_hero(L['nav']['mentions'], M['h1'], M['lead'], M['updated']) + f'''<div class="page"><div class="wrap">
  <aside class="toc"><b>{L['common']['toc']}</b><ol>{toc}</ol></aside>
  <article class="prose">{corps}</article>
</div></div>
'''
        self.write('mentions-legales.html', self.head(M['title'], M['desc'], 'mentions-legales') + self.chrome('mentions-legales') + html + self.footer())

    def nos_cours(self):
        """Accueil, en français (29/11/2026) : bloc « Nos cours en ligne », une carte par page dédiée.
        L'accueil est la page la plus forte du site : ce lien dit à Google que ces pages comptent."""
        if not self.D:
            return ''
        A = self.D.ACCUEIL
        cartes = ''.join(f'<a class="nc-carte" href="{ded_slug(self.c, k)}.html"><b>{A["cartes"][k][0]}</b><span>{A["cartes"][k][1]}</span><em>{A["lien"]} →</em></a>' for k in self.D.ORDRE)
        return (f'<section id="nos-cours"><div class="wrap">\n'
                f'  <div class="head center io"><span class="kick">{A["kick"]}</span><h2>{A["h2"]}</h2><p>{A["p"]}</p></div>\n'
                f'  <div class="nc-grille io d1">{cartes}</div>\n'
                + (f'  <p class="tarif-note"><a href="{self.D.ECOLE_SLUG}.html">{self.D.ECOLE["accueil_lien"]} →</a></p>\n' if hasattr(self.D, 'ECOLE') else '')
                + f'</div></section>\n')

    def liens_dedies(self, prog_id):
        """Page Programmes, en français : lien vers la ou les pages dédiées du programme (29/11/2026)."""
        if not self.D:
            return ''
        ks = [k for k in self.D.ORDRE if self.D.PAGES[k]['prog'] == prog_id]
        return ('<p class="pd-dedie">' + ' · '.join(f'<a href="{ded_slug(self.c, k)}.html">{self.D.PAGES[k]["titre"]} →</a>' for k in ks) + '</p>') if ks else ''

    def build_dediees(self):
        """Pages dédiées (29/11/2026) : une par recherche Google visée, en français seulement (lang/pages_dediees.py)."""
        if not self.D:
            return
        D = self.D; C = D.COMMUN
        tr = testi_traduits(self.c)   # témoignages traduits (anglais), sinon les originaux
        etiquettes = self.L['temoignages']['tags']
        def texte(t): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).replace('&nbsp;', ' ').replace('&amp;', '&').strip()
        def extrait(t, n=260):
            t = texte(t)
            return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'
        for k in D.ORDRE:
            P = D.PAGES[k]; slug = ded_slug(self.c, k)
            m = MATIERE_ESSAI.get(P['prog'])
            essai = self.essai_url() + (f'?matiere={m}' if m else '')
            faits = ''.join(f'<span>{x}</span>' for x in P['faits'])
            sections = ''.join(f'<h2>{h}</h2>{b}' for h, b in P['sections'])
            guil = ('“', '”') if self.c == 'en' else ('« ', ' »')
            avis = ''.join(f'<blockquote class="quote"><span class="stars">★★★★★</span><p>{guil[0]}{extrait(tr[i] if tr else TESTI[i][3])}{guil[1]}</p><footer>{TESTI[i][0]} — {etiquettes.get(TESTI[i][2], TESTI[i][2])}</footer></blockquote>' for i in P['temoignages'])
            # Sans témoignage propre au programme (Mutûn) : pas de bloc, plutôt qu'un avis hors sujet.
            bloc_avis = (f'<article class="prose dedie-bloc"><h2>{C["avis_h2"]}</h2></article>\n  <div class="quotes dedie-avis">{avis}</div>\n'
                         f'  <p class="tarif-note"><a href="temoignages.html">{C["avis_lien"]} →</a></p>') if avis else ''
            faq = ''.join(self.qa(q, a, 'prose-lite') for q, a in P['faq'])
            # « À lire aussi » (29/11/2026) : articles de l'école sur le même sujet (espace étudiant).
            # (articles en français : seulement sur les pages françaises)
            liens_articles = ''.join(f'<li><a href="{D.ARTICLES_URL}{D.ARTICLES[a][0]}">{D.ARTICLES[a][1]}</a></li>' for a in getattr(D, 'A_LIRE', {}).get(k, []))
            a_lire = f'<h2>{D.A_LIRE_H2}</h2><ul>{liens_articles}</ul>' if liens_articles else ''
            autres = ''.join(f'<li><a href="{ded_slug(self.c, a)}.html">{D.PAGES[a]["titre"]}</a></li>' for a in D.ORDRE if a != k)
            html = f"""<div class="page-hero">
  <div class="wrap">
    <p class="crumbs"><a href="index.html">{self.L['nav']['accueil']}</a> › <a href="programmes.html">{C['crumb_prog']}</a> › {P['titre']}</p>
    <h1>{P['titre']}</h1>
    <p class="lead">{P['lead']}</p>
    <div class="facts dedie-facts">{faits}</div>
    <div class="hero-cta dedie-cta"><a class="btn btn-orange" href="{essai}">{C['essai']} <span class="arr">→</span></a><a class="btn btn-ghost" href="{self.insc_url(P['insc'])}">{C['insc']}</a></div>
  </div>
</div>
<div class="page"><div class="wrap single">
  <article class="prose">
    {sections}
    <h2>{C['deroulement_h2']}</h2>{C['deroulement']}
    <h2>{C['tarifs_h2']}</h2><p>{P.get('tarifs') or (C['tarifs_p'] + ' <a href="tarifs.html">' + C['tarifs_lien'] + ' →</a>')}</p>
  </article>
  {bloc_avis}
  <article class="prose dedie-bloc"><h2>{C['faq_h2']}</h2></article>
  <div class="faq wide">{faq}</div>
  <article class="prose dedie-bloc">
    {a_lire}
    <h2>{C['autres_h2']}</h2><ul>{autres}<li><a href="programmes.html">{self.L['progs']['h1']}</a></li></ul>
    <div class="note"><b>{C['note_b']}</b> {C['note_p']} <a href="{essai}">{C['essai']}</a></div>
  </article>
</div></div>
"""
            prog = next(p for p in self.L['progs']['items'] if p['id'] == P['prog'])
            cours = json.dumps({"@context": "https://schema.org", "@type": "Course", "name": P['titre'], "description": P['desc'],
                                "url": self.url(slug), "inLanguage": "ar", "alternateName": texte(prog['titre']),
                                "provider": {"@type": "EducationalOrganization", "name": "Al-Fissah", "url": SITE},
                                **fiche_cours(P['prog'], self.url('tarifs'))}, ensure_ascii=False)
            faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": texte(a)}} for q, a in P['faq']]}, ensure_ascii=False)
            extra = f'<script type="application/ld+json">{cours}</script>\n<script type="application/ld+json">{faq_ld}</script>'
            ariane = [(C['crumb_prog'], self.url('programmes')), (P['titre'], self.url(slug))]
            variantes = [(c, ded_url(c, k)) for c in ded_langues(k)]
            self.write(slug + '.html', self.head(P['title'], P['desc'], slug, extra, ariane=ariane, variantes=variantes) + self.chrome(slug, cta_essai=essai) + html + self.footer())

    def build_ecole(self):
        """Page « École de langue arabe en ligne » (29/11/2026, référencement), en français seulement :
        présente l'école et mène aux six pages de cours (lang/pages_dediees.py, ECOLE)."""
        if not hasattr(self.D, 'ECOLE'):
            return
        D = self.D; E = D.ECOLE; C = D.COMMUN; slug = D.ECOLE_SLUG
        etiquettes = self.L['temoignages']['tags']
        def texte(t): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).replace('&nbsp;', ' ').replace('&amp;', '&').strip()
        def extrait(t, n=260):
            t = texte(t)
            return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'
        faits = ''.join(f'<span>{x}</span>' for x in E['faits'])
        sections = ''.join(f'<h2>{h}</h2>{b}' for h, b in E['sections'])
        avis = ''.join(f'<blockquote class="quote"><span class="stars">★★★★★</span><p>« {extrait(TESTI[i][3])} »</p><footer>{TESTI[i][0]} — {etiquettes.get(TESTI[i][2], TESTI[i][2])}</footer></blockquote>' for i in E['temoignages'])
        faq = ''.join(self.qa(q, a, 'prose-lite') for q, a in E['faq'])
        html = f"""<div class="page-hero">
  <div class="wrap">
    <p class="crumbs"><a href="index.html">{self.L['nav']['accueil']}</a> › {E['titre']}</p>
    <h1>{E['titre']}</h1>
    <p class="lead">{E['lead']}</p>
    <div class="facts dedie-facts">{faits}</div>
    <div class="hero-cta dedie-cta"><a class="btn btn-orange" href="{self.essai_url()}">{C['essai']} <span class="arr">→</span></a><a class="btn btn-ghost" href="{self.insc_url()}">{C['insc']}</a></div>
  </div>
</div>
<div class="page"><div class="wrap single">
  <article class="prose">
    {sections}
    <h2>{C['deroulement_h2']}</h2>{C['deroulement']}
    <h2>{C['tarifs_h2']}</h2><p>{E['tarifs']}</p>
    <h2>{E['essai_h2']}</h2><p>{E['essai_p']}</p>
    <p><a class="btn btn-orange" href="{self.essai_url()}">{C['essai']} <span class="arr">→</span></a></p>
  </article>
  <article class="prose dedie-bloc"><h2>{C['avis_h2']}</h2></article>
  <div class="quotes dedie-avis">{avis}</div>
  <p class="tarif-note"><a href="temoignages.html">{C['avis_lien']} →</a></p>
  <article class="prose dedie-bloc"><h2>{E['faq_h2']}</h2></article>
  <div class="faq wide">{faq}</div>
</div></div>
"""
        faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": texte(a)}} for q, a in E['faq']]}, ensure_ascii=False)
        extra = f'<script type="application/ld+json">{faq_ld}</script>'
        self.write(slug + '.html', self.head(E['title'], E['desc'], slug, extra, ariane=[(E['titre'], self.url(slug))],
                                             variantes=[('fr', self.url(slug))]) + self.chrome(slug, cta_essai=self.essai_url()) + html + self.footer())

    def build_blog(self):
        """Blog de l'école (22/12/2026, lang/blog.py) : la liste des articles (blog.html) et une page par article,
        en français seulement — remplace blog.al-fissah.com (serveur OVH fermé)."""
        if self.c != 'fr':
            return
        B = BLOG; nav = self.L['nav']
        cartes = ''.join(f'''<a class="post" href="{a['slug']}.html"><img src="{a['image']}" alt="" width="720" height="786" loading="lazy" decoding="async"><div class="in"><span class="post-tag">{a['tag']}</span><b>{a['titre']}</b><p>{a['resume']}</p><span class="post-meta">{a['date']}</span><span class="go">{B.LIRE} →</span></div></a>''' for a in B.ARTICLES)
        html = self.page_hero(nav['blog'], B.TITRE, B.LEAD) + f'''<div class="page"><div class="wrap blog-liste"><div class="posts blog">{cartes}</div></div></div>
'''
        self.write('blog.html', self.head(B.TITLE, B.DESC, 'blog', ariane=[(nav['blog'], self.url('blog'))], variantes=[('fr', self.url('blog'))])
                   + self.chrome('blog') + html + self.footer())
        for a in B.ARTICLES:
            ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": a['titre'], "datePublished": a['iso'],
                             "image": f"{SITE}/{a['image']}", "inLanguage": "fr", "url": self.url(a['slug']),
                             "author": {"@type": "EducationalOrganization", "name": "Al-Fissah", "url": SITE},
                             "publisher": {"@type": "EducationalOrganization", "name": "Al-Fissah", "logo": {"@type": "ImageObject", "url": LOGO_ABS}}}, ensure_ascii=False)
            html = f'''<div class="page-hero">
  <div class="wrap">
    <p class="crumbs"><a href="index.html">{nav['accueil']}</a> › <a href="blog.html">{nav['blog']}</a> › {a['court']}</p>
    <h1>{a['titre']}</h1>
    <p class="art-meta">{B.AUTEUR} · <time datetime="{a['iso']}">{a['date']}</time> · {a['tag']}</p>
  </div>
</div>
<div class="page"><div class="wrap single"><article class="prose article-blog">
  <figure class="art-fig"><img src="{a['image']}" alt="{a['alt']}" width="720" height="786" decoding="async"></figure>
  {a['corps']}
  <div class="note"><b>{self.L['apropos']['note_b']}</b> {self.L['apropos']['note_p']} <a href="{self.essai_url()}">{self.L['common']['request']}</a></div>
  <p><a class="retour" href="blog.html">← {B.TOUS}</a></p>
</article></div></div>
'''
            self.write(a['slug'] + '.html', self.head(f"{a['titre']} — Al-Fissah", a['resume'], a['slug'], f'<script type="application/ld+json">{ld}</script>',
                                                      ariane=[(nav['blog'], self.url('blog')), (a['court'], self.url(a['slug']))],
                                                      variantes=[('fr', self.url(a['slug']))])
                       + self.chrome(a['slug']) + html + self.footer())

    def build_404(self):
        L = self.L; N = L['nf']
        html = f'''<div class="page-hero notfound"><div class="wrap">
  <div class="nf-ar">٤٠٤</div><h1>{N['h1']}</h1><p class="lead">{N['p']}</p>
  <div class="hero-cta" style="margin-top:1.6rem"><a class="btn btn-orange" href="index.html">{N['home']} <span class="arr">→</span></a><a class="btn btn-ghost" href="programmes.html">{L['nav']['programmes']}</a><a class="btn btn-ghost" href="contact.html">{L['nav']['contact']}</a></div>
</div></div><div style="height:4rem"></div>
'''
        page = self.head(N['title'], N['p'], '404', '' if PREVIEW else '<meta name="robots" content="noindex">') + self.chrome('404') + html + self.footer()
        self.write('404.html', absolutiser(page, '/' if self.c == 'fr' else f'/{self.c}/'))


    # Formulaire de demande de cours d'essai (essai.html). Ids et noms de champs attendus par assets/main.js
    # (#trial-form, #enfant-fields, #wa-link, #form-status) : ne pas les renommer.
    def trial_form(self):
        F = self.L['form']
        ages = ''.join(f'<option>{a}</option>' for a in range(5, 18))
        progopts = ''.join(f'<option>{o}</option>' for o in F['programmes'])
        nivopts = ''.join(f'<option>{o}</option>' for o in F['niveaux'])
        return f'''<form id="trial-form" class="card-form io io-r d1" novalidate>
    <fieldset>
      <legend><i>1</i> {F['who']}</legend>
      <div class="seg" role="radiogroup"><label><input type="radio" name="profil" value="adulte" checked><span>{F['adult']}</span></label><label><input type="radio" name="profil" value="enfant"><span>{F['child']}</span></label></div>
      <div id="enfant-fields" hidden><div class="row2">
        <div class="field"><label for="f-enfant">{F['child_name']}</label><input id="f-enfant" name="enfant_prenom" type="text" autocomplete="off"></div>
        <div class="field"><label for="f-age">{F['age']}</label><select id="f-age" name="enfant_age"><option value="">—</option>{ages}</select></div>
      </div></div>
      <div class="row2">
        <div class="field"><label for="f-programme">{F['programme']}</label><select id="f-programme" name="programme" required><option value="">{F['choose']}</option>{progopts}</select></div>
        <div class="field"><label for="f-niveau">{F['niveau']}</label><select id="f-niveau" name="niveau" required><option value="">{F['choose']}</option>{nivopts}</select></div>
      </div>
    </fieldset>
    <fieldset>
      <legend><i>2</i> {F['coords']}</legend>
      <div class="row2">
        <div class="field"><label for="f-nom">{F['name']}</label><input id="f-nom" name="nom" type="text" required autocomplete="name"></div>
        <div class="field"><label for="f-email">{F.get("email","E-mail")}</label><input id="f-email" name="email" type="email" required autocomplete="email"></div>
      </div>
      <div class="row2">
        <div class="field"><label for="f-tel">{F['tel']} <small>({F['optional']})</small></label><input id="f-tel" name="tel" type="tel" autocomplete="tel" placeholder="+33 6 …"></div>
        <div class="field"><label for="f-pays">{F['country']}</label><input id="f-pays" name="pays" type="text" autocomplete="country-name" required></div>
      </div>
    </fieldset>
    <fieldset>
      <legend><i>3</i> {F['dispo_t']}</legend>
      <div class="field"><label for="f-dispo">{F['dispo']} <small>({F['dispo_hint']})</small></label><input id="f-dispo" name="dispo" type="text" placeholder="{F['dispo_ph']}"></div>
      <div class="field"><label for="f-msg">{F['message']} <small>({F['optional']})</small></label><textarea id="f-msg" name="message" placeholder="{F['msg_ph']}"></textarea></div>
      <label class="consent"><input type="checkbox" name="consent" required><span>{F['consent']} <a href="mentions-legales.html#confidentialite">{F['privacy']}</a>.</span></label>
      <div class="hp" aria-hidden="true"><label>Website <input id="f-website" name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
    </fieldset>
    <div class="form-actions">
      <button type="submit" class="btn btn-orange">{F['submit']} <span class="arr">→</span></button>
      <span class="alt">{F['or']} <a id="wa-link" href="#" target="_blank" rel="noopener">{F['whatsapp']}</a></span>
    </div>
    <p id="form-status" class="form-status" hidden role="status" aria-live="polite"></p>
  </form>'''

    # Formulaire d'inscription aux études (inscription.html) — champs propres à l'inscription : programme, formule,
    # jours, début souhaité, acceptation du règlement. Traité par le bloc « signup-form » de assets/main.js.
    def signup_form(self):
        L = self.L; S = L['signup']; F = L['form']
        ages = ''.join(f'<option>{a}</option>' for a in range(5, 18))
        progopts = ''.join(f'<option value="{k}">{o}</option>' for k, o in S['programmes'])
        nivopts = ''.join(f'<option>{o}</option>' for o in F['niveaux'])
        hours = ''.join(f'<option value="{h}">{S["hours_opt"].format(h=h, e=e)}</option>' for h, e in FORMULES)
        hours += f'<option value="duo">{S["duo_opt"]}</option><option value="collectif">{S["group_opt"]}</option>'
        starts = ''.join(f'<option>{o}</option>' for o in S['start_opts'])
        return f'''<form id="signup-form" class="card-form io io-r d1" novalidate>
    <fieldset>
      <legend><i>1</i> {S['who']}</legend>
      <div class="seg" role="radiogroup"><label><input type="radio" name="profil" value="adulte" checked><span>{F['adult']}</span></label><label><input type="radio" name="profil" value="enfant"><span>{F['child']}</span></label></div>
      <div id="s-enfant-fields" hidden><div class="row2">
        <div class="field"><label for="s-enfant">{F['child_name']}</label><input id="s-enfant" name="enfant_prenom" type="text" autocomplete="off"></div>
        <div class="field"><label for="s-age">{F['age']}</label><select id="s-age" name="enfant_age"><option value="">—</option>{ages}</select></div>
      </div></div>
      <div class="row2">
        <div class="field"><label for="s-programme">{S['programme']}</label><select id="s-programme" name="programme" required><option value="">{F['choose']}</option>{progopts}</select></div>
        <div class="field"><label for="s-niveau">{F['niveau']}</label><select id="s-niveau" name="niveau" required><option value="">{F['choose']}</option>{nivopts}</select></div>
      </div>
    </fieldset>
    <fieldset>
      <legend><i>2</i> {S['rythme_t']}</legend>
      <div class="field"><label for="s-heures">{S['hours']} <small>({S['hours_hint']})</small></label><select id="s-heures" name="formule" required><option value="">{F['choose']}</option>{hours}</select></div>
      <div class="row2">
        <div class="field"><label for="s-jours">{S['days']} <small>({F['dispo_hint']})</small></label><input id="s-jours" name="jours" type="text" required placeholder="{F['dispo_ph']}"></div>
        <div class="field"><label for="s-debut">{S['start']}</label><select id="s-debut" name="debut" required><option value="">{F['choose']}</option>{starts}</select></div>
      </div>
    </fieldset>
    <fieldset>
      <legend><i>3</i> {F['coords']}</legend>
      <div class="row2">
        <div class="field"><label for="s-nom">{S['name']}</label><input id="s-nom" name="nom" type="text" required autocomplete="name"></div>
        <div class="field"><label for="s-email">{F.get("email","E-mail")}</label><input id="s-email" name="email" type="email" required autocomplete="email"></div>
      </div>
      <div class="row2">
        <div class="field"><label for="s-tel">{F['tel']}</label><input id="s-tel" name="tel" type="tel" required autocomplete="tel" placeholder="+33 6 …"></div>
        <div class="field"><label for="s-pays">{F['country']}</label><input id="s-pays" name="pays" type="text" autocomplete="country-name" required></div>
      </div>
    </fieldset>
    <fieldset>
      <legend><i>4</i> {S['valid_t']}</legend>
      <div class="field"><label for="s-msg">{F['message']} <small>({F['optional']})</small></label><textarea id="s-msg" name="message" placeholder="{S['msg_ph']}"></textarea></div>
      <label class="consent"><input type="checkbox" name="reglement" required><span>{S['rules_pre']} <a href="reglement.html" target="_blank" rel="noopener">{S['rules_link']}</a>{S['rules_post']}</span></label>
      <label class="consent"><input type="checkbox" name="consent" required><span>{S['consent']} <a href="mentions-legales.html#confidentialite">{F['privacy']}</a>.</span></label>
      <div class="hp" aria-hidden="true"><label>Website <input id="s-website" name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
    </fieldset>
    <div class="form-actions">
      <button type="submit" class="btn btn-orange">{S['submit']} <span class="arr">→</span></button>
      <span class="alt">{F['or']} <a id="signup-wa" href="#" target="_blank" rel="noopener">{F['whatsapp']}</a></span>
    </div>
    <p id="signup-status" class="form-status" hidden role="status" aria-live="polite"></p>
  </form>'''

    def _parcours(self, kind, fichier, autre_href):
        """Page d'un parcours : son formulaire propre (avec encart d'accompagnement), puis les 6 étapes, et le renvoi vers l'autre parcours.
        Plateforme reliée (app=) : la page n'existe plus que pour les anciens liens — elle renvoie aussitôt vers la plateforme."""
        I = self.I; P = I[kind]
        if APP:
            dest = self.app_url('essai' if kind == 'essai' else 'inscription')
            self.write(fichier, f'''<!DOCTYPE html>
<html lang="{self.L['meta']['html_lang']}" dir="{self.L['meta'].get('dir','ltr')}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="refresh" content="0; url={dest}">
<link rel="canonical" href="{dest}">
<title>{P['title']}</title>
<script>location.replace({json.dumps(dest)});</script>
<style>body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;font-family:Karla,system-ui,sans-serif;background:#F6F8FD;color:#0D204E}}a{{color:#D96F0F;font-weight:700}}</style>
</head>
<body><p>{I['app_p']} <a href="{dest}">{I['app_btn']} →</a></p></body>
</html>
''')
            return
        A = self.L['signup'] if kind == 'etudes' else self.L['form']     # textes de l'encart à côté du formulaire
        form = self.signup_form() if kind == 'etudes' else self.trial_form()
        if APP:   # plateforme reliée : la demande se fait sur la plateforme, le formulaire local disparaît
            form = f'''<div class="card-form app-card io io-r d1" id="app-card">
      <h3>{I['app_b']}</h3>
      <p>{I['app_p']}</p>
      <a class="btn btn-orange big" href="{self.app_url('essai' if kind == 'essai' else 'inscription')}">{I['app_btn']} <span class="arr">→</span></a>
      <p class="tarif-note" style="text-align:start"><b>{I['app_acc']}</b> <a href="{self.login_url()}">{I['app_login']}</a></p>
    </div>'''
        steps = ''.join(
            f'<li class="istep"><span class="n">{i+1}</span><div><b>{ti}</b><span>{de}</span></div></li>'
            for i, (ti, de) in enumerate(P['steps']))
        html = self.page_hero(P['crumb'], P['h1'], P['lead']) + f'''<div class="page parcours"><div class="wrap single">
  <p class="ibadge io">{P['badge']}</p>
  <section class="form-grid" id="formulaire">
    <div class="form-aside io io-l">
      <div class="head"><span class="kick">{A['kick']}</span><h2>{A['h2']}</h2><p>{A['p']}</p></div>
      <ul class="checks">{''.join(f'<li>{x}</li>' for x in A['checks'])}</ul>
      <div class="assur"><span class="ar">بِسْمِ اللهِ</span><b>{A['next_t']}</b><p>{A['next_p']}</p></div>
      <div class="iautre"><b>{P['autre_b']}</b> <a href="{autre_href}">{P['autre_a']} →</a></div>
    </div>
    {form}
  </section>
  <div class="psteps io d1">
    <h2>{I['steps_h2']}</h2>
    <ol class="isteps">{steps}</ol>
    {'' if APP else f'<p class="tarif-note" style="text-align:start">{I["steps_p"]}</p>'}
  </div>
  <p class="tarif-note"><a href="index.html">← {I['back']}</a></p>
</div></div>
'''
        self.write(fichier, self.head(P['title'], P['desc'], fichier[:-5]) + self.chrome(fichier[:-5]) + html + self.footer())

    def build_essai(self):
        self._parcours('essai', 'essai.html', self.insc_url())

    def build_inscription(self):
        self._parcours('etudes', 'inscription.html', self.essai_url())

    def build(self):
        for f in [self.build_index, self.build_programmes, self.build_tarifs, self.build_faq, self.build_temoignages,
                  self.build_reglement, self.build_apropos, self.build_contact, self.build_mentions, self.build_essai, self.build_inscription, self.build_dediees, self.build_ecole, self.build_blog, self.build_404]:
            f()
        print('✓', self.c, '→', os.path.relpath(self.out, ROOT) or '.')

def absolutiser(html, base):
    """Page 404 : Apache la sert à l'adresse demandée (/fr/login, /ar/x/y…), à n'importe quelle profondeur.
    Les chemins relatifs (liens, images, polices, préchargements) y deviennent donc absolus (/…),
    résolus depuis le dossier de la langue (base = '/' ou '/ar/')."""
    import posixpath
    def absolu(u):
        if not u or u.startswith(('/', '#', 'http:', 'https:', 'data:', 'mailto:', 'tel:', 'javascript:', '{')):
            return u
        m = re.match(r'([^?#]*)(.*)', u, flags=re.S)
        chemin, reste = m.group(1), m.group(2)
        if not chemin:
            return u
        a = posixpath.normpath(posixpath.join(base, chemin))
        if chemin.endswith('/') and not a.endswith('/'): a += '/'
        return a + reste
    html = re.sub(r'(\s(?:href|src)=")([^"]*)(")', lambda m: m.group(1) + absolu(m.group(2)) + m.group(3), html)
    html = re.sub(r'''(url\()([^)'"]+)(\))''', lambda m: m.group(1) + absolu(m.group(2)) + m.group(3), html)
    return html

def date_du_site():
    """Date de la dernière modification enregistrée (dernier commit) pour <lastmod> ; à défaut, aujourd'hui."""
    import subprocess, datetime
    try:
        d = subprocess.run(['git', 'log', '-1', '--format=%cs'], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', d): return d
    except Exception:
        pass
    return datetime.date.today().isoformat()

def sitemap(codes):
    with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')
        lastmod = date_du_site()
        for p in PAGES:
            if p == '404' or (APP and p in ('essai', 'inscription')): continue
            for c in codes:
                loc = f"{SITE}/{'' if c == 'fr' else c + '/'}{'' if p == 'index' else p + '.html'}"
                alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{SITE}/{"" if a == "fr" else a + "/"}{"" if p == "index" else p + ".html"}"/>' for a in codes)
                pr = '1.0' if p == 'index' else ('0.8' if p in ('programmes', 'tarifs') else '0.6')
                f.write(f'  <url><loc>{loc}</loc>{alts}<lastmod>{lastmod}</lastmod><changefreq>monthly</changefreq><priority>{pr}</priority></url>\n')
        if 'fr' in codes:   # page « École de langue arabe en ligne » (français seulement)
            u = f"{SITE}/{DED.ECOLE_SLUG}.html"
            f.write(f'  <url><loc>{u}</loc><xhtml:link rel="alternate" hreflang="fr" href="{u}"/><xhtml:link rel="alternate" hreflang="x-default" href="{u}"/><lastmod>{lastmod}</lastmod><changefreq>monthly</changefreq><priority>0.9</priority></url>\n')
        if 'fr' in codes:   # blog (français seulement, 22/12/2026)
            for slug, pr in [('blog', '0.5')] + [(a['slug'], '0.5') for a in BLOG.ARTICLES]:
                u = f"{SITE}/{slug}.html"
                f.write(f'  <url><loc>{u}</loc><xhtml:link rel="alternate" hreflang="fr" href="{u}"/><xhtml:link rel="alternate" hreflang="x-default" href="{u}"/><lastmod>{lastmod}</lastmod><changefreq>yearly</changefreq><priority>{pr}</priority></url>\n')
        for k in DED.ORDRE:
            alts =''.join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{ded_url(a, k)}"/>' for a in ded_langues(k)) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{ded_url("fr", k)}"/>'
            for c in ded_langues(k):
                if c in codes:
                    f.write(f'  <url><loc>{ded_url(c, k)}</loc>{alts}<lastmod>{lastmod}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>\n')
        f.write('</urlset>\n')
    with open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8') as f:
        if PREVIEW:
            f.write('User-agent: *\nDisallow: /\n')
        else:
            f.write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')

if __name__ == '__main__':
    _args = sys.argv[1:]
    if '--site' in _args:
        _i = _args.index('--site'); del _args[_i:_i + 2]
    _args = [a for a in _args if not a.startswith('--')]
    codes = _args or LANGS
    for c in codes:
        Builder(c, load_lang(c)).build()
    sitemap(LANGS)
    print('✓ sitemap.xml, robots.txt')
    print(f'✓ adresse du site : {SITE}' + ('   [APERÇU — non indexable par Google]' if PREVIEW else ''))
