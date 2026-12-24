#!/bin/bash
# Construit tout le site. À lancer depuis la racine :  bash scripts/chaine.sh   (deux fois après un gros changement : la deuxième ne doit plus rien corriger)
cd "$(dirname "$0")/.." || exit 1
python3 scripts/vitesse.py debut || exit 1
for s in build_vente build_seo build_pages build_i18n build_native build_ptes build_guides build_questions selfhost_fonts build_ld titres build_geo build_a11y build_coherence fix_meta fix_small_screens; do python3 scripts/$s.py || { echo "ARRET $s"; exit 1; }; done
python3 scripts/vitesse.py fin || exit 1
python3 scripts/check_csp.py --fix; python3 scripts/check_csp.py
