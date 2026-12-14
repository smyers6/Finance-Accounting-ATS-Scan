from pathlib import Path
import ast,json,shutil
p=Path('dist')
p.mkdir(exist_ok=True)
shutil.copy('bridge.py',p/'bridge.txt')
s=Path('../finance-accounting-ats-scan')
n=Path('node_modules')
for path in ['index.html','style.css','studio.js','worker.js']:
    shutil.copy(path,p)
for pattern in ['pdfjs-dist/build/pdf*.mjs','pyodide/pyodide.asm.*','pyodide/pyodide.mjs','pyodide/python_stdlib.zip','pyodide/pyodide-lock.json','@fontsource*/source*/files/*-latin-wght-normal.woff2','@fontsource/*/files/*-latin-400-normal.woff2']:
    for file in n.glob(pattern):
        if "sandbox" not in file.name and ".min." not in file.name:shutil.copy(file,p)
for pkg in ['@fontsource/source-serif-4','@fontsource-variable/source-sans-3','pdfjs-dist','pyodide']:
    for license in (n/pkg).glob('LICENSE*'):
        shutil.copy(license,p/(pkg.split('/')[-1]+'-LICENSE.txt'))
for d in ['cmaps','standard_fonts','wasm']:
    shutil.copytree(n/'pdfjs-dist'/d,p/d,dirs_exist_ok=True)
def read(path):return (s/path).read_text(encoding='utf8')
files={str(f.relative_to(s)):read(f.relative_to(s)) for f in (s/'scripts').glob('*.py') if f.stem in ['resume_intelligence','job_matching','version_comparison','bullet_tools']}
for name in ['skill-aliases','rubric']:
    path='references/'+name+'.json'
    files[path]=read(path)
src=read('scripts/ats.py')
files['summary.py']='from decimal import Decimal, ROUND_HALF_UP\nRUBRIC='+files['references/rubric.json']+'\n'+'\n'.join(ast.get_source_segment(src,f) for f in ast.parse(src).body if getattr(f,'name','') in ('summarize','grade'))
(p/'engine.json').write_text(json.dumps(files))
roles=[json.loads(read('industries/'+r['id']+'.json')) for r in json.loads(read('industries/registry.json'))]
assert len(roles)==50
(p/'roles.json').write_text(json.dumps(roles))
