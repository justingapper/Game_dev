from pathlib import Path
import re
base=Path(__file__).parent
parts=[]
for f in ['engine.mjs','catalog.mjs','slots.mjs','combat.mjs','physical.mjs','game.mjs','save.mjs','art.mjs','terrain-art.mjs','ui.mjs']:
 s=(base/f).read_text();s=re.sub(r'^import .*?;\n','',s,flags=re.M);s=re.sub(r'\bexport\s+(?=(const|class|function)\b)','',s);parts.append(s)
(base/'battletech-v128.html').write_text((base/'ui.html').read_text().replace('/*__BUNDLE__*/','\n'.join(parts)))
