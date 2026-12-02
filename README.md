# soorder.ch

Site vitrine Soorder (GitHub Pages). FR à la racine, /de/, /it/, /en/.

## Langues

Le français est la source. Les pages allemandes et italiennes de l’annuaire, de la vitrine, du statut, du paiement, de la page 404 et des pages par ville et catégorie sont générées :

    python3 scripts/build_seo.py && python3 scripts/build_pages.py && python3 scripts/build_i18n.py

Modèles PDF (/modeles/) : python3 scripts/build_templates.py

Textes : scripts/i18n_pages.txt (pages), scripts/seo_i18n.py (pages par ville et catégorie), scripts/pages_content.py (types de restaurant, glossaire, sécurité et données, en quatre langues ; build_pages.py en tire scripts/i18n_gen.txt), assets/i18n.js (textes affichés par les scripts).
