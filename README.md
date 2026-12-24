# soorder.ch

Site vitrine SoOrder (GitHub Pages). FR à la racine, /de/, /it/, /en/.

## Langues

Le français est la source. Les pages allemandes et italiennes de l’annuaire, de la vitrine, du statut, du paiement, de la page 404 et des pages par ville et catégorie sont générées :

    bash scripts/chaine.sh

La chaîne donne toujours le même résultat : la relancer sans changement ne modifie aucun fichier.

## Référencement et vitesse (décembre 2026)

- Guides de fond (fournisseurs par catégorie, conseils, réponses, 25 termes du glossaire, À propos) : un texte par langue dans scripts/guides/<langue>/*.md, mis en page par scripts/build_guides.py. Ajouter une page = ajouter un fichier. Les deux calculateurs (escompte, coût matière) : scripts/guides/calculs.json et assets/guides.js.
- Aucun nom de grossiste ni de concurrent dans les guides (décision du 24 décembre 2026).
- Questions fréquentes des pages courtes (métiers, institutions, application…) : scripts/guides/questions.txt, posées par scripts/build_questions.py.
- Titres et descriptions Google des pages principales, en six langues : scripts/titres.py.
- Pages gardées par Google, langue par langue : scripts/indexation.py. Les autres restent en ligne avec « noindex, follow ».
- Vitesse (scripts/vitesse.py) : « debut » remet les pages en forme avant la construction, « fin » pose la police woff2, les styles dans la page, l’empreinte des fichiers (?v=…), la page suivante préparée d’avance (speculationrules, assets/rapide.js) et le nom du cache de sw.js.
- L’annuaire d’origine, qui sert de modèle aux pages générées, est dans scripts/modeles/annuaire.html : /annuaire est maintenant un guide.
- Date de chaque page dans le plan du site : dernier vrai changement de texte (scripts/data/pages.json).

Modèles PDF (/modeles/) : python3 scripts/build_templates.py

Pages de vente (accueil, restaurateurs, fournisseurs) : scripts/build_vente.py écrit les blocs <!-- v:nom -->, textes en six langues dans scripts/vente_textes.py, textes des prix repris de l'ancienne page dans scripts/vente_tarifs.json, style assets/vente.css, gestes assets/vente.js. La nuit d'une commande (22:40 à 07:10) suit le défilement ; sans animation, elle devient une liste. L'e-mail au fournisseur sans SoOrder reprend les phrases de la fonction ext-order-send (à changer aux deux endroits, et dans vente.js). Images : assets/vente/caisse-*.webp (caisse composée avec les produits détourés), assets/vente/rayon-*.webp (six rayons de l'accueil, produits détourés), assets/vente/etal/ (quatre photos du téléphone en haut de l'accueil).

Textes : scripts/i18n_pages.txt (pages), scripts/seo_i18n.py (pages par ville et catégorie), scripts/pages_content.py (types de restaurant, glossaire, sécurité et données, en quatre langues ; build_pages.py en tire scripts/i18n_gen.txt), assets/i18n.js (textes affichés par les scripts). Police : assets/fonts (Montserrat, licence OFL), servie par le site. Données structurées : scripts/build_ld.py. Google et assistants IA (annuaire lisible sans JavaScript, pages de ville vides hors de Google, plan du site, llms.txt, IndexNow) : scripts/build_geo.py ; textes de décembre 2026 dans scripts/pages_content4.py et scripts/pages_content5.py (calendrier de saison, calendrier des fêtes, guide Excel) ; une page par fournisseur public avec vitrine (soorder.ch/nom-du-fournisseur, 4 langues) est générée par build_geo.py, la copie des données est dans scripts/data/ ; notification IndexNow après chaque publication : .github/workflows/indexnow.yml. Portugais et espagnol pour les pages principales : scripts/build_ptes.py (textes dans scripts/i18n_ptes.txt). Brochure PDF pour les fournisseurs : scripts/build_templates.py. Page « Avant et après », glossaire (index et une page par terme, /glossaire/terme, données DefinedTerm) et lettre mensuelle des restaurateurs (page /lettre, formulaire en bas de l’accueil et de la page restaurateurs dans les 6 langues, ajouté par build_geo.py, script assets/lettre.js, inscription avec double confirmation dans Supabase, voir features_v108_newsletter.sql) : textes dans scripts/pages_content7.py. Centre d’aide (/aide, recherche dans assets/centre-aide.js, un guide par fonction dans /aide/…, données HowTo) : textes dans scripts/pages_content7.py, captures dans assets/aide/<écran>_<langue>.webp, prises sur les apps avec des données de démonstration (refaire les captures après un changement d’écran). Vitesse et accessibilité (dimensions des images, titres, contrastes, lien « Aller au contenu ») : scripts/build_a11y.py, à lancer en dernier. Pied de page (le même sur toutes les pages, six langues, liens dans COLS), menu de l’en-tête sur tablette et téléphone (repris des liens de chaque page, fermeture dans assets/menu.js) et boutons d’inscription des pages pour fournisseurs : scripts/build_coherence.py. Adresses mal tapées et page introuvable dans la langue du dossier : assets/court.js (chargé par 404.html). Langue portée vers pro.soorder.ch depuis les pages /de/, /it/ et /en/ : assets/ref.js. Les styles propres à une page générée s’ajoutent après les styles communs (fonction _style_end des scripts) ; les dossiers scripts/ et le README ne sont pas publiés (_config.yml). Pages de prix (/prix-fournisseurs/) : python3 scripts/build_prices.py, puis la chaîne ci-dessus. Typographie : les espaces insécables (avant ? ! ; : et dans les guillemets en français, entre un nombre et %, entre CHF et le montant) sont posées par scripts/build_coherence.py à la fin de la chaîne ; les textes s’écrivent avec des espaces ordinaires.
