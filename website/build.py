from pathlib import Path
import ast,json,shutil
p=Path('dist')
p.mkdir(exist_ok=True)
import subprocess
for stale in p.glob('source-*'):stale.unlink()
subprocess.run(['node_modules/.bin/tailwindcss','-i','utilities.css','-o','dist/utilities.css','--minify'],check=True)
subprocess.run(['node_modules/.bin/esbuild','app/offline.tsx','--bundle','--minify','--format=iife','--outfile=dist/story.js','--define:process.env.NODE_ENV="production"'],check=True)
shutil.copy('bridge.py',p/'bridge.txt')
s=Path('../finance-accounting-ats-scan')
n=Path('node_modules')
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
for weight,name in [(400,'regular'),(700,'bold')]:
    font=TTFont(n/'@fontsource-variable/inter/files/inter-latin-wght-normal.woff2')
    font.flavor=None
    instantiateVariableFont(font,{'wght':weight},inplace=True)
    font.save(p/(name+'.ttf'))
subprocess.run(['node_modules/.bin/esbuild','reports.js','--bundle','--format=esm','--loader:.ttf=base64','--outfile=dist/reports.mjs','--minify','--legal-comments=inline'],check=True)
for name in ['regular','bold']:(p/(name+'.ttf')).unlink()
for path in ['resume-studio-preview.png','index.html','style.css','studio.js','worker.js']:
    shutil.copy(path,p)
for pattern in ['pdfjs-dist/build/pdf*.mjs','pyodide/pyodide.asm.*','pyodide/pyodide.mjs','pyodide/python_stdlib.zip','pyodide/pyodide-lock.json','@fontsource-variable/inter/files/inter-latin-wght-normal.woff2']:
    for file in n.glob(pattern):
        if "sandbox" not in file.name and ".min." not in file.name:shutil.copy(file,p)
for pkg in ['jspdf','exceljs','@fontsource-variable/inter','next','gsap','framer-motion','react','react-dom','tailwindcss','pdfjs-dist','pyodide']:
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

from demo import generate
generate()
(p/'style.css').write_text((p/'utilities.css').read_text()+Path('style.css').read_text()+Path('edition.css').read_text()+Path('press.css').read_text())
(p/'utilities.css').unlink()
pub=Path('public')
pub.mkdir(exist_ok=True)
shutil.copytree(p,pub,dirs_exist_ok=True,ignore=shutil.ignore_patterns('index.html','story.js'))
