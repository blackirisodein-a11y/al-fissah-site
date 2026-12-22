# Al-Fissah — note de reprise

Site vitrine statique de l'**École internationale de langue arabe et Coran** (Al-Fissah LLC,
Nouveau-Mexique, USA). 6 langues, 12 pages par langue, aucun serveur applicatif.

En ligne : **https://al-fissah.com** (depuis le 21/11/2026, à la place d'al-fissah.fr ; l'ancien site
Laravel d'OVH a disparu de cette adresse) — hébergement LWS, dépôt par FTP. al-fissah.fr et www renvoient
vers al-fissah.com (`.htaccess`). Préproduction : https://al-fissah.blackirys.com (jamais indexée).
Les comptes ne changent pas : etudiant / enseignant / gestion.al-fissah.com (plateforme, Vercel).
Blog : depuis le 22/12/2026, il est dans la plateforme (Gestion du site › Articles, etudiant.al-fissah.com/<langue>/articles) ;
les trois articles de l'ancien blog y ont des identifiants fixes (`ARTICLES_ANCIEN_BLOG`, images `assets/img/blog-*-large.webp`),
les anciennes adresses `blog*.html` y renvoient (`.htaccess`) ; la boutique de livres (livres.al-fissah.com) est fermée, plus aucun lien vers elle. Le serveur OVH
de l'ancien site doit être résilié.

---

## Comment ça marche

Les fichiers `.html` sont **générés**, jamais édités à la main. Tout part de :

```
build.py              assemble les pages ; contient la structure HTML et le dict PARCOURS
lang/fr.py            tous les textes français (dict L)
lang/{en,es,de,ru,ar}.py   mêmes clés, autres langues
lang/testimonials.py  les 24 témoignages réels, en français (traductions : lang/testimonials_{en,es,de,ru,ar}.py)
assets/style.css      styles
assets/main.js        scripts (loader, menu, formulaires, sélecteur de langue)
assets/logo*.png      logo officiel
site.conf             adresse de publication + mode aperçu
pics.json             illustrations SVG des 6 programmes (extraites du template d'origine)
part_classroom.html   bloc "classe virtuelle" du hero
youtube.json          inventaire de la chaîne YouTube (playlists + vidéos), produit par l'action « Inventaire YouTube »
scripts/inventaire-youtube.py  le script de cette action (pages publiques YouTube, aucune clé)
```

### Construire

```bash
python3 build.py --inline        # ← MODE UTILISÉ EN PRODUCTION
python3 build.py                 # version avec assets externes (non déployée)
python3 build.py fr en           # seulement certaines langues
python3 build.py --site https://exemple.fr --preview
```

**`--inline` est important.** Il intègre CSS et JS dans chaque page (les logos et polices sont des fichiers
sous `assets/img` et `assets/fonts`, envoyés par le workflow).
Raison : les transferts FTP par FileZilla créaient le dossier `assets` sans y déposer les
fichiers, ce qui cassait tout le site en silence. Avec `--inline`, chaque page est autonome ;
si une page manque au transfert, elle seule est concernée. Pages ~130 Ko (≈ 35 Ko compressées).

### Vérifier

Playwright est installé. Le contrôle systématique après chaque build :

```js
// 72 pages : erreurs JS, débordement horizontal, logo chargé
for (const l of ['','ar/','en/','es/','de/','ru/'])
  for (const f of ['index','programmes','tarifs','faq','temoignages','reglement',
                   'a-propos','contact','essai','inscription','mentions-legales','404'])
    // goto → forcer loader.done + body.ready → scrollWidth <= viewport, pageerror vide
```

Le débordement horizontal est le défaut qui revient le plus (arabe RTL, textes allemands longs).

### Performance (PageSpeed) — ce qui a été fait le 11/09/2026, à ne pas défaire

Mesuré sur le site en ligne (action GitHub « Mesure PageSpeed », Lighthouse 12, un passage) :
accueil **89 mobile / 99 bureau**, accueil arabe 98 / 99, tarifs et programmes 100 / 100
(avant : 75 / 77 d'après PageSpeed Insights). **PageSpeed Insights, accueil, relevé par le client le
11/09 au soir : 99 mobile / 100 bureau.** Ce qui pèse encore un peu sur l'accueil mobile est l'écran
d'ouverture lui-même (index de vitesse, blocage) : rythme voulu par le client, à garder.

- **Mesurer** : onglet *Actions* → « Mesure PageSpeed » → *Run workflow* (adresses modifiables). Le
  journal de l'étape « Mesurer » donne score, délais, décalages, réponse serveur et compression.
  Le site n'est pas joignable depuis l'environnement de Claude Code : c'est la seule mesure fiable.
- **Polices hébergées sur le site** : `assets/fonts/*.woff2` (fichiers Google Fonts, licence OFL) +
  inventaire `assets/fonts/polices.json`. Space Grotesk, Karla, Manrope en version **variable** (un
  fichier par famille et sous-ensemble) ; Tajawal en 4 graisses ; Amiri réduite au bloc arabe
  U+0600-06FF (`pyftsubset`). `build.py` écrit les `@font-face` (`fonts_css`) et précharge titre + texte
  courant (`fonts_preload`). Polices de secours « … Fallback » (Arial ajustée : `FONT_FALLBACKS`,
  calculées avec fontTools) pour que l'arrivée de la vraie police ne déplace rien. `font-display` :
  `swap` partout, sauf **accueil** (toutes) et Tajawal/Amiri (partout) en `block`, car l'intro couvre
  l'accueil et le remplacement de police déplaçait le premier écran.
- **Logos** : fichiers WebP sans perte générés par `build.py` dans `assets/img/` (`logo-intro.webp`
  420 px pour l'écran d'ouverture, préchargé ; `logo-mark.webp` 124 px en-tête / pied de page), cache
  1 an. Plus de base64 dans les pages (accueil 113 → 37 Ko compressés). Favicon : PNG 48 px en data URI.
  Le workflow envoie `assets/fonts` et `assets/img` ; en dépôt manuel FileZilla, **ne pas oublier ces
  deux dossiers** (sinon : police système et « A » de secours, sans casser).
- **Écran d'ouverture** : fond et trame déplacés par `transform` (couches `.ld-bg`, `.ld-dots`) et non
  par `background-position` ; halos, taches `.blob` et bandes `.aur` sans `filter:blur` (dégradés fondus,
  masque pour les bandes) ; trait orange en `scaleX` ; titre en pleine largeur et hauteurs de ligne
  fixes. Le script d'en-tête pose `html.intro-on` (ou `intro-seen`) ; tant que `body.ready` n'est pas
  là, **toutes les animations hors intro sont en pause** (règle `html.intro-on body:not(.ready) …`) et le
  décor `#floatsyms` ne démarre qu'à l'ouverture. Ne pas revenir à `:has()` pour cette règle : elle
  faisait recalculer toute la page à chaque lettre tapée.
- **Hero visible dès le premier rendu** (`.reveal-seq>*{opacity:1}`) ; l'apparition en cascade se joue
  à `body.ready`. Sections sous le hero en `content-visibility:auto` (rendu quand elles approchent).
- **Vidéo YouTube** : image + bouton (`.yt-poster`), lecteur inséré au clic (≈ 1 Mo de script évité).
- **Symboles flottants** : 24 images/s, résolution ≤ 1,5×, déplacement lié au temps écoulé.
- CSS/JS intégrés allégés (`min_css`, `min_js`) ; `.htaccess` : types MIME woff2/webp, cache long,
  Brotli si dispo. Rapport détaillé : `docs/RAPPORT-PAGESPEED-2026-09-11.md` du dépôt de la plateforme.

---

## Décisions à connaître

- **`site.conf`** : `site=` alimente les balises canoniques et le sitemap ; `preview=oui`
  ajoute `noindex` + `robots.txt` bloquant. Passé sur `non` avec `site=https://al-fissah.com`
  (bascule du 21/11/2026) — marche à suivre : `MISE-EN-LIGNE.md`, « Bascule vers al-fissah.com ».
  Le workflow construit deux fois : la version publique selon `site.conf` (dossier `FTP_DOSSIER_FR`,
  hébergement LWS qui sert al-fissah.com et al-fissah.fr), al-fissah.blackirys.com
  toujours avec `--preview` (jamais indexé, canonical vers al-fissah.com). Sitemap avec `lastmod`
  (date du dernier commit), `Sitemap:` dans robots.txt dès que `preview=non`.
- **`appli_publiee=`** (`site.conf`, 16/11/2026) : boutons Google Play / App Store de l'accueil
  masqués tant que `non` (fiches pas encore publiques ; identifiant Play `com.alfissah.app`).
  Microsoft Store toujours affiché.
- **Lot 5 de l'audit (16/11/2026)** : image de partage et logo JSON-LD servis par le site
  (`assets/img/logo-partage.png`, adresse absolue `{site}/…`) ; page 404 en chemins absolus
  (`absolutiser`, elle s'affiche à toute profondeur) ; boutons orange à texte blanc sur
  `--orange-btn` #B85A00 / `--orange-btn-deep` #9C4A00 (contraste ≥ 4,5:1), `--orange` inchangé
  ailleurs ; `.htaccess` : en-têtes de sécurité, www.al-fissah.com et al-fissah.fr → al-fissah.com (21/11/2026), `/en` → `/en/` en https,
  anciennes adresses `/fr/login`, `/fr/register`, `/fr/commander/…`, `/fr/password/…` → etudiant.al-fissah.com,
  anciennes pages de l'ancien site (`/fr/tarifs`, `/fr/pages/faq`, `/fr/programmes/…`…) → page de la vitrine ;
  mention RGPD sous « Envoyer » (`contact.rgpd`).
- **Deux parcours distincts, à ne pas confondre** :
  - « Commencer maintenant » → `inscription.html` = **inscription aux études** (programme,
    formule, professeur, créneaux, paiement)
  - « Demander un essai gratuit » (bouton en haut à droite) → `essai.html` = **cours d'essai**
    30 min, gratuit, sans engagement
  Les libellés et textes des deux pages sont dans le dict `PARCOURS` de `build.py`.
  **Boutons** (demande du client) : en-tête, « Demander un essai gratuit » **orange** ; hero,
  « Commencer maintenant » orange mis en avant (`.btn-hero`) + « Voir le programme » (`home.cta2`,
  contour bleu marine) — le bouton d'essai n'est plus dans le hero. Ailleurs (menu mobile,
  contact) le bouton d'essai est bleu marine.
  L'en-tête porte le libellé complet ; pour qu'il tienne, le menu de bureau n'a pas « Accueil »
  (le logo y mène), le menu passe en « hamburger » sous 1180 px, et sous 560 px le bouton affiche
  le libellé court (`btn_essai_court`). Contrôle : mesurer logo / menu / bloc droit à
  1440-1366-1280-1181-1180-1000-800-700-641-640-480-390 px dans les 6 langues.
- **Chaque page a son propre formulaire**, distinct de l'autre :
  - `essai.html` → `#trial-form` (profil, programme, niveau, coordonnées, disponibilités) ;
    textes dans `lang/*.py` dict `'form'`.
  - `inscription.html` → `#signup-form` (élève, programme, niveau, **formule 1–7 h / binôme /
    collectif**, jours souhaités, début souhaité, coordonnées, acceptation du règlement) ;
    textes dans `lang/*.py` dict `'signup'` (en fin de fichier) + messages `L['js']`.
  - Les deux passent par le même mécanisme que le contact (`assets/main.js` : Web3Forms si
    `FORM_ENDPOINT` est rempli, sinon e-mail pré-rempli). Le champ `_type` vaut
    `inscription` pour l'inscription, ce qui permet de trier les demandes reçues.
  - Les boutons « Choisir » des tarifs et les CTA des programmes préremplissent le
    formulaire d'inscription (`inscription.html?formule=2&programme=coran`).
  - Sous le formulaire, les 6 étapes du parcours cible restent décrites (`PARCOURS`,
    `steps`), avec une note (`steps_p`) précisant que l'administration réalise pour l'instant
    les étapes 3 à 5 à la main. Le parcours réel viendra d'une plateforme existante (voir
    « suite » plus bas).
- **Tarifs sur l'accueil** (demande du client, 11/09/2026) : quatre formules — 1, 2 (étiquette discrète
  « La plus choisie », `tarifs.badge`), **3 « Conseillée »** mise en avant en orange (`tarifs.badge_reco`,
  3 h/semaine, 72 €), binôme. Même mise en avant de la formule 3 sur la page Tarifs. Les étiquettes viennent
  des textes de chaque langue (`data-badge`), plus de texte fixe dans le CSS.
- **Vidéothèque de l'accueil** (section `#video`, demande du client, 11/09/2026) : un lecteur + des onglets par
  thème (dialogues pour enfants par livre, apprendre à lire par partie, invocations, témoignages, l'école) +
  vignettes ; cliquer une vignette lance la vidéo dans le lecteur du haut. Les vidéos viennent de
  `youtube.json`, classées par `load_videos()` dans `build.py` d'après les titres et les playlists de la
  chaîne (`@ecole-al-fissah`). **Pour ajouter les nouvelles vidéos** : onglet *Actions* → « Inventaire
  YouTube » → *Run workflow* sur `main` : l'action relit la chaîne, met `youtube.json` à jour dans le dépôt,
  et la mise en ligne repart toute seule. Textes des onglets : `lang/*.py` → `home.vid`. Les titres des
  vidéos hors dialogues/lecture restent ceux de YouTube (en français). Sans `youtube.json`, la section
  revient au simple lecteur.
- **SEO (audit du 11/09/2026)** : Lighthouse SEO = **100** sur toutes les pages dès que `preview=non`
  (mesuré en local sur une construction sans `noindex`). Sur l'adresse de test, le score reste à 69 : le seul
  point signalé est « page bloquée pour l'indexation », c'est le `noindex` + `robots.txt` voulus par
  `preview=oui` — ne pas le retirer avant la bascule vers al-fissah.com. En place : titre et description
  propres à chaque page et chaque langue (`lang/*.py`), un seul `h1`, `canonical`, `hreflang` ×6 + `x-default`,
  Open Graph + Twitter Card, `lang`/`dir`, sitemap avec alternates, données structurées valides
  (EducationalOrganization partout, WebSite sur l'accueil, BreadcrumbList sur les pages internes, FAQPage sur
  la FAQ, Review sur les témoignages, Course ×5 sur Programmes), `alt` et dimensions sur les images, aucun
  lien interne cassé. Pages `essai`/`inscription` (renvois) et `404` : `noindex`, hors sitemap, c'est voulu.
  Accessibilité : titres de colonnes du pied de page en `p.fh` (plus de `h4` après `h2`), bouton de langue
  dont le nom accessible contient « FR », badge du hero et lien de la note des programmes en orange plus
  foncé (contraste ≥ 4,5). Contrôle : `scratchpad/audit-seo.py` de la session (72 pages) ou l'action
  « Mesure PageSpeed » (qui affiche aussi SEO / accessibilité / bonnes pratiques).
- **Textes** : repris de al-fissah.com (FAQ 18 questions, règlement 9 articles, tarifs,
  programmes). Ne pas les réécrire sans raison, ce sont les textes officiels de l'école.
- **Témoignages** : originaux verbatim en français (`lang/testimonials.py`). Traduits avec
  l'accord du client (29/09/2026) dans `lang/testimonials_{en,es,de,ru,ar}.py` (`TESTI_TR`, même
  ordre, 24 entrées) ; sur ces pages, le texte original reste lisible sous chaque témoignage
  (« Texte original », repliable). Un nouveau témoignage s'ajoute dans les six fichiers ; s'il
  manque dans une langue, cette langue revient aux originaux français.
- **Construire** demande Python 3.12 (`python3.12 build.py --inline`) : avec 3.11, erreur de
  syntaxe dans une f-string.
- **Mentions légales** : rédigées pour une LLC américaine servant des élèves européens
  (droit du Nouveau-Mexique + RGPD + transferts hors UE). Hébergeur : LWS. La rubrique
  « Éditeur du site » (dénomination, siège, immatriculation, agent enregistré, directeur de
  publication) a été **retirée à la demande du client** (30/09/2026), puis **remise** par le client
  (AL-FISSAH LLC, 530B Harkle Rd Ste 100, Santa Fe — reprise le 16/11/2026, lot 5). Domaine
  cité : al-fissah.com (al-fissah.fr jusqu'au 20/11/2026).
- **Formulaires (contact, essai, inscription)** : `assets/main.js`, en haut. Branchés sur **Web3Forms**
  depuis le 29/09/2026 (`FORM_ENDPOINT` + `FORM_KEY`, compte de l'école, formulaire « Site Al-Fissah —
  Contact ») : les messages arrivent directement dans la boîte de l'école, « Répondre » répond au
  visiteur (`replyto`). La clé est publique par nature (elle ne sert qu'à envoyer vers l'école).
  Vider `FORM_ENDPOINT` revient à l'ouverture de la messagerie du visiteur vers `contact@al-fissah.com`.
  **Page Contact, depuis le 07/12/2026** : le message part d'abord à la plateforme
  (`CONTACT_APP_ENDPOINT` = `https://etudiant.al-fissah.com/api/site/contact`, avec `sujet_index` et `langue`), qui
  écrit à l'école un courrier en français validé par l'école (pastille, tableau, « Répondre à <prénom> », heure de
  Paris) ; Web3Forms (modèle anglais imposé) ne sert plus qu'en secours si la plateforme ne répond pas. Courrier :
  `src/lib/courrier-contact-site.ts` du dépôt `al-fissah-app`. L'ordre des sujets (`contact.subjects`) doit rester le
  même dans toutes les langues : la plateforme remet le sujet en français d'après sa place dans la liste.
  **Adresse de l'école : `contact@al-fissah.com`** (07/12/2026, à la place de c.alfissah@gmail.com) partout sur le site
  et comme destinataire des messages. Seul reste : le secours Web3Forms, dont la clé est liée à c.alfissah@gmail.com.
  Web3Forms n'est pas joignable depuis l'environnement de Claude Code : essai réel à faire en ligne.
- **Dépôt GitHub** : `blackirisodein-a11y/al-fissah-site` contient tout le dossier `site` (y compris
  `build.py`, `lang/`, `assets/`) — Netlify en a besoin pour reconstruire. La règle « ne pas
  téléverser » ne concerne que le FTP vers LWS.
- **`ASSET_VER`** dans `build.py` : numéro de version sur `style.css`/`main.js` en mode non
  inline, pour contourner le cache navigateur. Sans effet en mode `--inline`.
- **Écran d'ouverture** (accueil seulement) : fond **clair** et vivant (dégradé blanc → bleu pâle
  → pêche qui glisse, halos orange et bleu qui dérivent, trame de points, lettres arabes
  `LD_SYMS` qui montent lentement — demande du client : « fond plus clair avec des animations »),
  version du 03/11/2026 (client : « plus spectaculaire, technologie plus récente », puis « trop, plus discret mais
  meilleur ») : carte du logo (ombre bleu marine douce, liseré, coins 28 px) qui entre en 3D douce puis traversée
  d'un reflet, halo `conic-gradient` réduit à un fil (masque), titre tapé (`js.typew`, ≈ 85 ms/lettre) lettre par
  lettre en boîtes `.ld-ch` qui se posent (sauf écritures liées — arabe : texte d'un seul tenant), lueur orange qui
  balaie le titre, sous-titre en fondu (`js.typew_sub`), trait orange avec étincelle `.ld-spark` ; sortie en **iris**
  (`clip-path: circle`) dès `closing`, premier écran qui s'avance à peine (`body.intro-fin .hero`). Rayons,
  étincelles et orbites essayés puis retirés à la demande du client : ne pas les remettre. 
  **Pages intérieures** (04/11/2026, même esprit sobre) : View Transitions entre documents (`@view-transition`,
  en-tête `#hd` immobile), entrée du fil d'Ariane / titre / chapeau de `.page-hero` (le chapeau, souvent l'élément
  LCP, ne fait que monter : jamais invisible), apparition au défilement en CSS (`animation-timeline: view()`) pour
  `.qa`, `.art`, `.values .value`, `.stat`, cascade des `.tcard` dans `.tgrid.io`. ≈ 5,5 s au
  total — rythme voulu par le client, ne pas accélérer. Il ne s'affiche qu'à la **première entrée de la session** : `sessionStorage`
  `af-intro` + classe `html.intro-seen` posée par un script inline dans le `<head>` (évite tout
  flash au clic sur le logo). Filet de sécurité CSS (`@keyframes ldfailsafe`) : il s'efface au
  bout de 7 s même si le JS ne se charge pas. Ne pas le retirer — sans lui, un JS absent
  bloquait tout le site derrière l'écran bleu.

---

## Actions GitHub : dépôt public depuis le 30/09/2026

Le compte `blackirisodein-a11y` avait épuisé ses 2 000 minutes d'Actions le 15/09/2026
(tout échouait en cinq secondes, sans journal). Le client a rendu **ce dépôt public** le
30/09/2026 : GitHub ne décompte pas les minutes des dépôts publics, la mise en ligne
automatique refonctionne sans limite (vérifié : mise en ligne n° 37, réussie en ~1 min).
Aucun secret n'est dans l'historique ; les identifiants FTP restent des secrets du dépôt,
invisibles même en public. **Ne jamais y écrire de mot de passe ni de clé privée.**
La plateforme (`al-fissah-app`) reste privée : ses actions (`installer-base.yml`) dépendent
toujours du quota mensuel ; pour installer du SQL, le fichier à coller
(`supabase/a-installer-a-la-main.sql`, fabriqué par `scripts/construire-fichier-a-coller.sh`)
reste la voie sûre.

---

## Déploiement

**Automatique depuis GitHub** (`.github/workflows/mise-en-ligne.yml`) : chaque push sur `main`
reconstruit les pages (`--inline`) et les envoie par FTP dans `/al-fissah.blackirys.com`, puis
dans le dossier d'al-fissah.fr donné par la variable du dépôt `FTP_DOSSIER_FR` (étape sautée
tant qu'elle est vide).
Les identifiants sont des secrets du dépôt (`FTP_HOST`, `FTP_USERNAME`, `FTP_PASSWORD`),
jamais dans le code ni dans la conversation. Suivi : onglet *Actions* du dépôt ; on peut y
relancer l'envoi à la main (*Run workflow*). Le poste du client n'a plus besoin de FileZilla.

Méthode manuelle de secours — FTP (FileZilla), hôte `193.37.145.67`, **FTP simple sans chiffrement** — le TLS échoue,
le certificat LWS ne correspond pas au domaine. Déposer le contenu (pas le dossier) dans
`/al-fissah.blackirys.com`.

**Piège vérifié plusieurs fois** : FileZilla crée les dossiers mais n'y copie pas toujours
les fichiers. Toujours contrôler ensuite qu'une ressource répond, p. ex. ouvrir
`al-fissah.blackirys.com/ru/` dans un navigateur. La formule LWS du client ne donne accès
ni au gestionnaire de fichiers ni à PHP.

Ne jamais téléverser : `build.py`, `lang/`, `scripts/`, `site.conf`, `pics.json`, `youtube.json`,
`part_classroom.html`, les `.md`, `netlify.toml`, `_redirects`.

---

## Plateforme des comptes (dépôt `blackirisodein-a11y/al-fissah-app`)

Décision du client (09/2026) : **ce site reste la vitrine, tel quel.** La plateforme
(adaptée de celle d'une autre école : Next.js + Supabase) ne sert qu'aux **comptes** :
inscription aux études (`/fr/inscription`), demande d'essai gratuit (`/fr/essai`),
connexion et espace élève (`/fr/login`), espace bureau. Ses anciennes pages vitrine
renvoient vers ce site.

Le branchement se fait par **une seule ligne de `site.conf`** : `app=` (adresse de la
plateforme, sans barre finale). Tant qu'elle est vide, rien ne change. Une fois renseignée
et le site reconstruit :
- « Se connecter » / « S'inscrire » (en-tête, menu mobile, pied de page) → `{app}/{langue}/login`
  et `/register` ;
- **« Demander un essai gratuit » et « Commencer maintenant » mènent directement à la
  plateforme** (`{app}/{langue}/essai` et `/inscription`) — demande du client (09/2026) :
  aucune page intermédiaire « S'inscrire aux études » entre le site et la plateforme.
  Idem pour les boutons « Choisir » des tarifs et les CTA des programmes (paramètres
  `?formule=…&programme=…` conservés) et pour tous les liens « essai » du site
  (`essai_url()` / `insc_url()` dans `build.py`).
- `essai.html` et `inscription.html` ne sont plus que des pages de renvoi immédiat
  (`meta refresh` + `location.replace`, `noindex`, hors sitemap) pour les anciens liens ;
  leur formulaire local et l'encart `.app-card` ne servent que si `app=` est vide.
- les pages es/de renvoient vers la version anglaise de la plateforme (elle n'existe qu'en
  fr/en/ar/ru).
Contrôle : `grep -o 'href="https://[^"]*/fr/\(essai\|inscription\)[^"]*"' index.html tarifs.html`.

**Cours d'essai : validation du bureau (09/2026).** Sur la plateforme, la demande d'essai
n'est plus acceptée d'office : l'élève choisit une demi-heure, sa demande arrive « en
attente » et il voit un message le disant. Le bureau accepte ou refuse depuis
« Demandes d'essai » ; l'acceptation crée seule le compte, le cours et l'e-mail
d'identifiants. Rien ne part avant. Détail dans `ADAPTATION-AL-FISSAH.md` du dépôt de
la plateforme.

## Suite prévue

1. Plateforme en service sur **https://al-fissah-app-nine.vercel.app** (Supabase + Vercel,
   06/09/2026) et `app=` renseigné : le site y envoie déjà. Son habillage a été refondu
   (09/2026) sur l'identité de ce site : palette marine / orange, Space Grotesk + Karla,
   cartes 20 px, en-têtes à kicker orange ; règles dans `docs/SYSTEME-GRAPHIQUE.md` du
   dépôt de la plateforme, contrôle par le workflow « Capturer les pages » (branche
   `captures`). Restent : e-mails (Resend, en place, à tester), paiements (Stripe), puis
   domaine définitif (app.al-fissah.com) → mettre à jour `app=`.
2. ~~Compléter les mentions légales~~ (rubrique « Éditeur du site » retirée à la demande du client, 30/09/2026).
3. ~~Brancher le formulaire de contact sur Web3Forms~~ (fait le 29/09/2026 ; essai réel à faire une fois en ligne).
4. ~~Basculer vers al-fissah.com en préservant les URL de l'application élève~~ (21/11/2026).

## Style de travail attendu

Le client n'est pas technicien : instructions pas à pas, une action à la fois, pas de jargon.
Il travaille sous Windows avec FileZilla. Vérifier soi-même le rendu (captures Playwright)
avant d'annoncer que quelque chose fonctionne — plusieurs allers-retours ont été perdus à
supposer qu'un transfert avait réussi.
