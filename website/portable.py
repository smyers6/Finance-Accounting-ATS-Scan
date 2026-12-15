import base64,json
from pathlib import Path
def b(f):return base64.b64encode(f.read_bytes()).decode()
files={str(f):b(f) for f in Path('.').rglob('*') if f.is_file() and f.suffix not in ['.html','.css','.woff2'] and f.name not in ['studio.js','worker.js','story.js']}
def read(f):return Path(f).read_text()
h=read('index.html').replace('<script src="story.js"></script>','<script>'+read('story.js').replace('</script','<\\/script')+'</script>').replace("script-src 'self'", "connect-src blob:; font-src data:; script-src blob: 'unsafe-inline'")
css=read('style.css')
for f in Path('.').glob('*.woff2'):css=css.replace(str(f),'data:font/woff2;base64,'+b(f))
h=h.replace('<link rel="stylesheet" href="style.css" />','<style>'+css+'</style>')
loader="""
const jsurl=s=>URL.createObjectURL(new Blob([s],{type:'text/javascript'}))
const decode=k=>Uint8Array.fromBase64?Uint8Array.fromBase64(pack[k]):Uint8Array.from(atob(pack[k]),c=>c.charCodeAt(0))
const code=k=>new TextDecoder().decode(decode(k))
globalThis.fetch=async u=>{
 const k=String(u).replace('https://offline.invalid/','')
 if(!pack[k])throw Error('Missing resource '+k)
 return new Response(decode(k),{headers:{'Content-Type':k.endsWith('.wasm')?'application/wasm':'application/octet-stream'}})
}
"""
worker=read('worker.js').replace('import { loadPyodide } from "./pyodide.mjs";',"""await import(jsurl(code('pyodide.asm.js')))
const {loadPyodide}=await import(jsurl(code('pyodide.mjs')))""").replace('new URL(".", location.href).href','"https://offline.invalid/"')
worker=worker.replace('onmessage = async','const processMessage = async')+'\nself.onmessage=processMessage;for(const event of backlog)processMessage(event);'
s=read('studio.js').replace('new Worker("worker.js",','new Worker(jsurl("const backlog=[];self.onmessage=e=>backlog.push(e);const pack="+JSON.stringify(pack)+";"+runtime),').replace('import("./pdf.mjs")','import(jsurl(code("pdf.mjs")))').replace('"./pdf.worker.mjs"','pdfWorker').replace(', location.href)',', "https://offline.invalid/")')
worker='(async()=>{'+worker+'})()';s=s.replace('{ type: "module" }','{}')
s=s.replace('import("./reports.mjs")','import(jsurl(code("reports.mjs")))')
s=s.replace('isEvalSupported: false,','isEvalSupported: false, useSystemFonts:false, disableFontFace:true,')
prefix='const pack='+json.dumps(files)+';'+loader+'const runtime='+json.dumps(loader+worker)+';const pdfWorker=jsurl("const pack="+JSON.stringify(pack)+";"+'+json.dumps(loader)+'+code("pdf.worker.mjs"));\n'
h=h.replace('<script type="module" src="studio.js"></script>','<script type="module">'+(prefix+s).replace('</script','<\\/script')+'</script>')
Path('../resume-studio.html').write_text(h)
