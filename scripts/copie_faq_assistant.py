# Recopie les questions fréquentes du site (assets/aide-*.json, six langues) dans la fonction « site-assistant », qui répond aux visiteurs.
# À lancer après la construction du site quand une question change, puis redéployer la fonction.
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/home/claude/soorder-pro/supabase/functions/site-assistant/faq.ts'
faq = {l: json.load(open(os.path.join(ROOT, 'assets', f'aide-{l}.json'), encoding='utf-8'))['qa'] for l in ('fr', 'de', 'it', 'en', 'es', 'pt')}
assert len({len(v) for v in faq.values()}) == 1, {l: len(v) for l, v in faq.items()}
open(OUT, 'w', encoding='utf-8').write('// Copie des questions fréquentes du site (assets/aide-*.json), faite par scripts/copie_faq_assistant.py. Redéployer quand la FAQ change.\n'
  'export const FAQ: Record<string, [string, string][]> = ' + json.dumps(faq, ensure_ascii=False) + ';\n')
print('questions', len(faq['fr']), 'par langue,', os.path.getsize(OUT) // 1024, 'Ko')
