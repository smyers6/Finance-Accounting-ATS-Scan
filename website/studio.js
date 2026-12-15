const $ = (s) => document.querySelector(s),
  main = $("main"),
  dlg = $("dialog");
const esc = (x) =>
  String(x ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const btn = (a, t, c = "", v = "") =>
  `<button title="${esc(t)}" class="${c}" data-a="${a}" data-v="${esc(v)}">${esc(t)}</button>`;
const select = (id, label, items, v) =>
  `<select id="${id}" aria-label="${label}">${items.map(([k, t]) => `<option value="${esc(k)}" ${k == v ? "selected" : ""}>${esc(t)}</option>`).join("")}</select>`;
const title = (x) =>
  x.replaceAll("_", " ").replace(/^./, (m) => m.toUpperCase());
const lines = (x) => x.map((i) => `<li>${esc(i)}</li>`).join("");
const roles = await fetch("roles.json").then((r) => r.json());
let worker,
  serial = 0,
  pending = new Map();
function run(...args) {
  if (!worker) {
    worker = new Worker("worker.js", { type: "module" });
    worker.onmessage = ({ data: [id, result, error] }) => {
      let [ok, bad] = pending.get(id);
      pending.delete(id);
      error
        ? bad(Error("Analysis failed. Check the text or reload the studio."))
        : ok(result);
    };
    worker.onerror = () => {
      for (let [, bad] of pending.values())
        bad(Error("Could not load the analysis engine. Reload and try again."));
      worker = null;
      pending.clear();
    };
  }
  return new Promise((ok, bad) => {
    pending.set(++serial, [ok, bad]);
    worker.postMessage([serial, args]);
  });
}
let timer;
function note(s, sticky = false) {
  clearTimeout(timer);
  $("#notice").textContent = s;
  if (!sticky) timer = setTimeout(() => note("", true), 5000);
}
function modal(t, body) {
  dlg.innerHTML =
    btn("close", "Close ×", "close") + `<h2>${esc(t)}</h2>` + body;
  if (!dlg.open) dlg.showModal();
}
function fail(e) {
  note("");
  modal(
    "Please check this",
    `<p>${esc(e.message)}</p>` + btn("paste", "Paste resume text"),
  );
}
const empty = () => ({
  drafts: [],
  jobs: [],
  seq: 0,
  active: 0,
  events: [],
  role: 0,
  stage: "student",
  job: "",
  favorite: 0,
});
let state = empty(),
  saved = false,
  db,
  screen = "Review",
  home = true,
  textMode = false,
  zoom = 1,
  rev = 0,
  busy = false,
  oldId,
  newId,
  comparison,
  highlight = 0,
  mobile = false,
  bullet = 0,
  match,
  mode = "Changes";
const draft = () => state.drafts.find((x) => x.id === state.active),
  job = () => state.jobs.find((x) => x.id == state.job);
function persist(event) {
  if (event) state.events.unshift([new Date().toLocaleString(), event]);
  if (!saved) return;
  return new Promise((resolve) => {
    try {
      const tx = db.transaction("studio", "readwrite");
      tx.oncomplete = () => resolve(true);
      tx.onabort = () => {
        note(
          "Save failed. Storage may be full. Previous data may remain. Export a copy.",
          true,
        );
        resolve(false);
      };
      tx.objectStore("studio").put(state, "workspace");
    } catch {
      note("Local save unavailable. Export your work.", true);
      resolve(false);
    }
  });
}
try {
  db = await new Promise((ok, bad) => {
    const r = indexedDB.open("resume-studio-v1", 1);
    r.onupgradeneeded = () => r.result.createObjectStore("studio");
    r.onsuccess = () => ok(r.result);
    r.onerror = bad;
  });
  const data = await new Promise((ok, bad) => {
    let r = db.transaction("studio").objectStore("studio").get("workspace");
    r.onsuccess = () => ok(r.result);
    r.onerror = bad;
  });
  if (data) {
    state = data;
    saved = true;
    home = !draft();
  }
} catch {
  note("Storage unavailable. This tab is temporary.");
}
const examples=await fetch("demo.json").then(r=>r.json());
const sample=i=>examples[i].text
let unmount=null
function exampleNote(i){
 const d=examples[i]
 return `<div class="exampleNote"><b>${d.name} · ${d.label}</b><div class="quotation">${esc(d.note)}</div><details><summary>Invoice bullet · ${d.rating}/10</summary><p>Each check earns one point in this example only. The resume score is calculated separately.</p>${Object.entries(d.checks).map(([name,met])=>`<div>${met?"✓":"–"} ${esc(name)}</div>`).join("")}</details></div>`
}
const drop = () =>
  `<div class="drop"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M12 16V3m-6 6 6-6 6 6M3 14v6h18v-6"/></svg><div><strong>Drop your resume here</strong><small>PDF or TXT · up to 10 MB</small></div>${btn("upload", "Choose file", "primary")}</div>`;
function landing(){
  main.innerHTML=`<div id="story"></div><section id="start"><div><div class="eyebrow">Your workspace</div><h2>Review your resume.</h2><p>Choose a role, edit your bullets and download your suggestions as a PDF or Excel workbook.</p>${btn("paste","Paste resume text","link")} &nbsp; ${btn("profiles","Explore 50 roles","link")}</div>${drop()}</section><footer><span>Resume Studio &nbsp; / &nbsp; Finance &amp; Accounting</span><a href="https://github.com/smyers6/Finance-Accounting-ATS-Scan" target="_blank" rel="noreferrer">GitHub ↗︎</a></footer>`
  unmount=window.mountStudioStory($("#story"),examples)
}
function paper(text, mark = 0, short = false) {
  return `<div class="sheet">${text
    .split("\n")
    .slice(0, short ? 13 : undefined)
    .map(
      (l, i) =>
        `<div data-line="${i + 1}" class="${i === 0 ? "name" : /^(Education|Experience|Projects|Leadership|Skills|Summary|Certifications)$/i.test(l) ? "heading" : /^•/.test(l) ? "point" : ""} ${i + 1 === mark ? "marked" : ""}">${esc(l) || "<br>"}</div>`,
    )
    .join("")}</div>`;
}
let pdfjs;
async function pdf(file) {
  pdfjs ??= await import("./pdf.mjs");
  pdfjs.GlobalWorkerOptions.workerSrc = "./pdf.worker.mjs";
  if (!(await file.slice(0, 5).text()).startsWith("%PDF-"))
    throw Error("This file has no PDF header.");
  return pdfjs.getDocument({
    data: new Uint8Array(await file.arrayBuffer()),
    isEvalSupported: false,
    standardFontDataUrl: new URL("standard_fonts/", location.href).href,
    cMapUrl: new URL("cmaps/", location.href).href,
    cMapPacked: true,
    wasmUrl: new URL("wasm/", location.href).href,
    maxImageSize: 16000000,
  }).promise;
}
let queue = Promise.resolve();
function serialize(task) {
  const next = queue.then(task);
  queue = next.catch(() => {});
  return next;
}
const draw = (el, d) =>
  serialize(() => (el.isConnected ? renderDoc(el, d) : null));
const extract = (f) => serialize(() => readFile(f));
async function readFile(f) {
  if (!f.size || f.size > 10000000)
    throw Error("Choose a nonempty file under 10 MB.");
  if (/\.txt$/i.test(f.name)) return { text: await f.text(), source: f.name };
  if (!/\.pdf$/i.test(f.name))
    throw Error("Export your document as PDF or plain text first.");
  const doc = await pdf(f),
    pages = [], layout={count:0,sized:0,inside:0,margin:0};
  try {
    if (doc.numPages > 12) throw Error("Please limit the PDF to 12 pages.");
    for (let i = 1; i <= doc.numPages; i++) {
      let page = await doc.getPage(i),
        last, right,
        out = "";
      for (let item of (await page.getTextContent()).items) {
        if (!item.transform) continue;
        if(item.str.trim()){
          const [l,b,r,t]=page.view, x=item.transform[4],y=item.transform[5],h=Math.abs(item.height);
          const inset=Math.min(x-l,r-x-item.width,y-b,t-y-h);
          layout.count++;
          if(h>=9&&h<=24)layout.sized++;
          if(inset>=-1)layout.inside++;
          if(inset>=12)layout.margin++;
        }
        if (
          last &&
          Math.abs(item.transform[5] - last) > 3 &&
          !out.endsWith("\n")
        )
          out += "\n";
        if(item.str && right!=null && !/\s$/.test(out) && !/^\s/.test(item.str) &&
           (item.transform[4]-right>Math.max(1,item.height*.18)||/[•●▪◦‣]$/.test(out))) out+=" ";
        if(item.str)right=item.transform[4]+item.width;
        out += item.str + (item.hasEOL ? "\n" : "");
        last = item.transform[5];
      }
      if (!out.trim())
        throw Error(
          "A page has no readable text. OCR is unavailable. Paste your text or upload a searchable PDF.",
        );
      pages.push(out.trim());
    }
    return {
      text: pages.join("\n"),
      source: f.name,
      file: f,
      pages: pages.length, layout,
    };
  } finally {
    await doc.destroy();
  }
}
async function renderDoc(el, d) {
  if (!d.file || (textMode && screen !== "Compare")) {
    el.innerHTML = paper(d.text, highlight || (d.example !== undefined && screen === "Review" ? 8 : 0));
    let sheet = el.firstChild;
    sheet.style.width = Math.min(1,zoom) * 100 + "%";
    sheet.style.fontSize = zoom + "em";
    if(screen==="Review")for(const {line} of d.a.bullets){
      const row=sheet.querySelector('[data-line="'+line+'"]')
      if(!row)continue
      row.dataset.a="edit";row.dataset.v=line;row.tabIndex=0
      row.setAttribute("role","button")
      row.setAttribute("aria-label","Edit bullet on line "+line+" · "+row.textContent)
      row.title="Edit this bullet"
      row.onkeydown=e=>{if(["Enter"," "].includes(e.key)){e.preventDefault();row.click()}}
    }
    sheet.querySelector(".marked")?.scrollIntoView({ block: "center" });
    return;
  }
  const doc = await pdf(d.file);
  try {
    for (let i = 1; i <= doc.numPages && el.isConnected; i++) {
      const p = await doc.getPage(i),
        canvas = document.createElement("canvas"),
        view = p.getViewport({ scale: 1 });
      let scale = Math.min(2.5, 2600 / Math.max(view.width, view.height)),
        viewport = p.getViewport({ scale });
      canvas.width = viewport.width;
      canvas.height = viewport.height;
      canvas.style.width = 100 * zoom + "%";
      let surface=canvas
      if(zoom>1){
        surface=document.createElement("div")
        surface.className="magnified"
        surface.append(canvas)
        const pan=x=>canvas.style.transform="translateX("+(-x*(zoom-1)*100/zoom)+"%)"
        pan(.5)
        surface.onpointermove=e=>{if(e.pointerType==="mouse")pan(Math.max(0,Math.min(1,(e.clientX-surface.getBoundingClientRect().left)/surface.clientWidth)))}
        const control=document.createElement("input")
        control.type="range";control.value="50";control.setAttribute("aria-label","Move magnified PDF view on page "+i)
        control.oninput=()=>pan(+control.value/100)
        el.append(control)
      }
      canvas.setAttribute("aria-label", "PDF page " + i);
      el.append(surface);
      await p.render({ canvasContext: canvas.getContext("2d"), viewport })
        .promise;
    }
  } finally {
    await doc.destroy();
  }
}
async function add(input) {
  input.text = input.text.replace(
    /\r\n?|[\u2028\u2029\v\f\x1c-\x1e\x85]/g,
    "\n",
  );
  const { text, source } = input;
  if (
    !text.trim() ||
    text.length > 50000 ||
    text.includes("\0") ||
    text.split("\n").length > 1500
  )
    throw Error("Use readable text up to 50,000 characters and 1,500 lines.");
  note("Checking resume text…", true);
  const a = await scoreDraft(input);
  let id = ++state.seq;
  state.drafts.push({
    ...input,
    id,
    name: "Draft " + id,
    date: new Date().toLocaleString(),
    a,
    status: {},
    notes: "",
  });
  state.active = id;
  oldId = state.drafts.at(-2)?.id;
  newId = id;
  await persist("Added Draft " + id + " · " + source);
  note("");
}
function visible() {
  return state.drafts
    .filter((x) => !x.archived)
    .sort((a, b) => (a.rank ?? a.id) - (b.rank ?? b.id));
}
function scrollTabs() {
  let el = $("#stripTabs .active");
  if (el) el.scrollIntoView({ block: "nearest", inline: "center" });
}
window.addEventListener("resize", scrollTabs);
function openDraft(id) {
  filterBy="All"
  state.active = +id;
  if (draft()) draft().archived = false;
  screen = "Review";
  home = textMode = mobile = false;
  highlight = bullet = 0;
  zoom = 1;
  persist();
  render();
}
async function loadFile(f) {
  if(!f)return;
  if(busy){note("Finish the current check, then drop the PDF again.");return}
  busy = true;
  dlg.close();
  note("Reading file…", true);
  try {
    await add(await extract(f));
    openDraft(state.active);
  } catch (e) {
    fail(
      e.name === "PasswordException"
        ? Error("Remove the PDF password first.")
        : e,
    );
  } finally {
    busy = false;
  }
}
$("#file").onchange = (e) => {
  loadFile(e.target.files[0]);
  e.target.value = "";
};
document.ondragover = (e) => {
  e.preventDefault();
  document.body.classList.add("drag");
};
document.ondragleave = (e) => {
  if (!e.relatedTarget) document.body.classList.remove("drag");
};
document.ondrop = (e) => {
  e.preventDefault();
  document.body.classList.remove("drag");
  loadFile(e.dataTransfer.files[0]);
};

const point = (d) =>
  d.a.summary.coverage
    ? d.a.summary.earned + " / " + d.a.summary.coverage
    : "Unassessed";
function scoreDraft(d,role=state.role,stage=state.stage){
 return run("analyze",d.text,roles[role],stage,d.layout||null)
}
let previousScores=new Map(), requested=null, changing=false;
async function rescore(role,stage){
 busy=true;note("Scoring drafts for "+roles[role].name+"…",true);
 try{
 const results=[]
 for(const d of state.drafts){
 if(d.file&&!d.layout)d.layout=(await extract(d.file)).layout
 results.push(await scoreDraft(d,role,stage))
 }
 previousScores=new Map(state.drafts.filter(d=>d.a.method==="Studio 2.1").map(d=>[d.id,{role:roles[state.role].name,stage:state.stage,score:d.a.summary.earned,grade:d.a.summary.grade}]))
 state.role=role;state.stage=stage
 state.drafts.forEach((d,i)=>{if(d.a.method!=="Studio 2.1")d.status={};d.a=results[i]})
 await persist();note("")
 }finally{busy=false}
}
function findings(d) {
 const a=d.a, f=[], role=roles[state.role].name
 const push=(key,level,topic,quote,msg,line=0,example="")=>{
   const id=[a.role,a.stage,key].join("/")
   f.push({id,level,topic,quote,msg,line,example,reviewed:!!d.status[id]})
 }
 for(const b of a.bullets){
   const gaps=b.missing_checks||[], raw=b.text.replace(/^[•●▪◦*–—-]\s*/,"").trim()
   const missed=key=>gaps.includes(key)
   if(!gaps.length&&!b.flags.length)continue
   const steps=[]
   const weak=/^(helped|assisted|worked on|supported|responsible for|tasked with|involved in)\b/i.test(raw)
   if(weak||missed("clarity"))steps.push(weak?"Replace the opening with what you personally did. Keep a supporting role clear if someone else led the work.":"Check the first verb. If it already describes your action precisely, keep it.")
   if(missed("specificity"))steps.push("Name the records, tool or method you used. A number is optional.")
   if(missed("impact"))steps.push("Explain what you produced, who used it or what changed.")
   if(missed("conciseness"))steps.push("Cut "+(b.characters-150)+" characters to reach 150. Keep the action and result, and move unrelated work to another bullet.")
   if(!steps.length)steps.push(...b.flags)
   let example=""
   if(!missed("conciseness")){
    if(weak && /invoices?/i.test(raw))example="[Action you took] invoices using [method or records checked] and [what you found or delivered]."
    else if(weak && /case|project/i.test(raw))example="[Action you took] [your part of the project] using [method] to [purpose]."
    else if(weak)example="[Your action] "+raw.replace(/^(helped|assisted|worked on|supported|responsible for|tasked with|involved in)\s*(with |on |the )?/i,"").replace(/[.]$/,"")+" using [method] for [recipient or purpose]."
    else if(missed("specificity")||missed("impact"))example=raw.replace(/[.]$/,"")+(missed("specificity")?" using [method or source]":"")+(missed("impact")?" to [purpose]":"")+"."
   }
   push("line-"+b.line,weak||gaps.length>1?"Priority":"Check",gaps.length?gaps.map(title).join(" · "):"Bullet wording",b.text,steps.join(" "),b.line,example)
 }
 const fields=["Contact","Dates","Education","Role titles"].filter(x=>!a.scores.formatting.field_clarity.evidence.includes(x))
 const terms=Object.entries(a.profile_evidence).filter(([,ids])=>!ids.length).slice(0,3).map(([t])=>t)
 const advice={
  extraction:"Check the extracted text for missing words and broken characters. If it differs from your PDF, paste a clean copy before editing.",
  structure:"Use familiar headings such as Education, Experience and Skills for the sections you have. Put each heading on its own line.",
  visual:d.file?"Check the page edges and small type in the original PDF. Keep text within the margins and make body copy easy to read.":"Inspect the longest lines in the original document. Split unrelated details if they wrap awkwardly.",
  field_clarity:"Check whether the reader can find these details easily — "+fields.join(", ")+". If they are present, check the extracted text first.",
  consistency:"Use one bullet symbol throughout. Remove extra spaces before commas and periods.",
  core:"Describe how you applied a skill relevant to "+role+"."+(terms.length?" Possible topics to consider if accurate — "+terms.join(", ")+".":" Connect the skill to a specific decision or output."),
  applied:"Pick a relevant project and name both the method and the work product. For example, specify which records you compared and what you reported.",
  tools:"Move a tool you used from the skills list into the bullet where you used it. Describe the task it helped you complete.",
  terminology:"Use the specific "+role+" term for a procedure you performed and explain the context. Skip unfamiliar terms.",
  differentiators:"Add a verified scope or method to a second relevant task. A sample size, reporting period or source document can establish scope.",
  practical:"Describe the part of a job or project you completed yourself. Include the input, your action and the deliverable.",
  academic:"Pair the institution or training provider with the subject, degree or credential and its completion date.",
  projects:"If you completed a case or project, give it a title and a separate bullet explaining what you delivered.",
  transferable:"Give an example of coordinating people, explaining a finding or training someone. Name the audience and your responsibility.",
  stage:roles[state.role].stage_adjustments[a.stage]+" Use the experience that best shows this in your opening section.",
  hierarchy:"Start with a clear section heading near the top and place supporting bullets beneath each role or project.",
  relevance:"Move your strongest evidence for "+role+" into the first half of the resume.",
  narrative:"Connect a method with an outcome in the same bullet. For example, state what you compared and what the comparison revealed.",
  supporting:"Group relevant skills, projects, certifications or leadership under clear headings when you have enough material."
 }
 if(!a.bullets.length)push("markers","Priority","Bullet formatting","No bullet markers detected","Check the extracted text. Start each accomplishment with a bullet and a space so it can be reviewed individually.")
 for(const x of a.diagnostics)push("diagnostic-"+x.code,"Check","Document check",title(x.code.toLowerCase()),x.message)
 for(const [cat,group] of Object.entries(a.scores)){
  if(cat==="bullets")continue
  for(const [key,r] of Object.entries(group)){
   const max=a.rubric[cat][key]
   if(r.score>=max)continue
   push(key,r.score===0?"Check":"Detail",title(cat)+" · "+title(key),r.score+" / "+max+" points · "+r.evidence.join(" · "),advice[key]||r.reason)
  }
 }
 return f.sort((x,y)=>["Priority","Check","Detail"].indexOf(x.level)-["Priority","Check","Detail"].indexOf(y.level))
}
const suggestionButtons=()=>'<div class="suggestDownloads">'+btn("suggestions","Download PDF","primary","pdf")+btn("suggestions","Excel (.xlsx)","","xlsx")+'</div>'
let filterBy="All"
function applyFilter(){
 const wrap=$(".fixes")
 if(!wrap)return
 let shown=0
 for(const item of wrap.querySelectorAll("article")){
   item.hidden=!(filterBy==="All"||item.dataset.status===filterBy||filterBy==="Priority"&&item.dataset.level==="Priority"&&item.dataset.status==="Open")
   if(!item.hidden)shown++
 }
 for(const button of wrap.querySelectorAll("[data-a=filter]"))button.setAttribute("aria-pressed",String(button.dataset.v===filterBy))
 const empty=wrap.querySelector(".emptyFixes")
 if(empty)empty.hidden=!!shown
}
function fixes(d){
 const items=findings(d),open=items.filter(x=>!x.reviewed).length
 return '<section class="fixes"><div class="split"><h2>Fixes &amp; suggestions</h2><b>'+open+' open</b></div>'+suggestionButtons()+
 (items.length?`<div class="fixFilters" role="group" aria-label="Filter suggestions">${["All","Open","Priority","Reviewed"].map(k=>btn("filter",k,"",k)).join("")}</div><p class="emptyFixes" hidden>No suggestions match this filter. ${btn("filter","Show all","link","All")}</p>`:"")+
 (items.length?items.map(x=>`<article class="finding" data-status="${x.reviewed?"Reviewed":"Open"}" data-level="${x.level}"><div class="split"><b>${x.reviewed?"Reviewed":x.level}</b>${x.line?btn("line","Line "+x.line+" ›","link",x.line):""}</div>
 <h3>${esc(x.topic)}</h3><blockquote>${esc(x.quote)}</blockquote><p>${esc(x.msg)}</p>
 ${x.example?`<div class="rewriteHint"><b>Suggested wording</b><p>${esc(x.example)}</p><small>Replace brackets with verified details. Keep only what you did.</small></div>`:""}
 ${x.line?btn("edit","Edit bullet","",x.line):btn("revise","Edit text copy")} ${btn("resolve",x.reviewed?"Reopen":"Mark reviewed","link",x.id)}</article>`).join(""):"<p>No automatic issues found. Before submitting, confirm your dates, figures and contact details against the original.</p>")+"</section>"
}
function fieldSummary(d) {
 if(!d)return "";
 const a=d.a, prior=previousScores.get(d.id), delta=prior?a.summary.earned-prior.score:0;
 const areas=Object.entries(a.profile_evidence||{}).filter(([,ids])=>ids.length).map(([term])=>term);
 const change=prior?`<small>${delta===0?"Same score":(delta>0?"+":"")+delta+" points"} vs. ${esc(prior.role)} · ${title(prior.stage)} (${prior.score}, ${prior.grade})</small>`:"";
 return `<div class="fieldResult" aria-live="polite"><div class="score"><div><small>${esc(roles[state.role].name)} · ${title(state.stage)}</small><strong>${point(d)}</strong></div><div class="grade">${a.summary.grade}</div></div>
 ${change}<small>Technical alignment · ${a.summary.categories.technical.earned} / 25</small><small>Matched · ${esc(areas.join(", ")||"No profile terms found")}</small></div>`;
}
function breakdown(d) {
  const a = d.a;
  const names={formatting:"Formatting",technical:"Technical alignment",experience:"Experience",bullets:"Bullet quality",organization:"Organization"};
  return `${screen==="Review"?'<label class="fieldPick">Career field'+roleSelect("")+'</label>':""}
  ${fieldSummary(d)}
  ${screen==="Review"?`<div class="reviewNav"><button class="link" data-a="rubric" aria-controls="scoreDetails" aria-expanded="false">Score breakdown ↓</button>${btn("nav","Career settings ›","link","Profiles")}</div>`:""}
  <div id="scoreDetails" hidden>
  <small>Studio 2.1 · Automated estimate${d.file?" · PDF layout measured":" · Text layout only"}</small>
  <div class="criteria">${Object.entries(a.rubric).map(([c,group])=>{
  const {earned,coverage}=a.summary.categories[c]
  return `<details><summary><span>${names[c]}</span><b>${earned} / ${coverage}</b><progress aria-label="${names[c]}" max="${coverage}" value="${earned}"></progress></summary>
  ${Object.entries(group).map(([k,max])=>{const row=a.scores[c][k];return `<div class="criterion"><div class="split">${title(k)} <b>${row.score} / ${max}</b></div><small>${esc(row.reason)}</small><small>${esc(row.evidence.join(" · "))}</small></div>`}).join("")}</details>`
  }).join("")}</div>${btn("method","How the score works","link")}</div>`;
}
function review(d) {
  const a = d.a;
  return (
    breakdown(d) + fixes(d) +
    (examples[d.example]?.text===d.text ? exampleNote(d.example) : "") +
    `<details><summary>Reading order &amp; skills</summary><p>${a.word_count} words · ${a.bullets.length} bullets · ${a.line_count} lines</p><p>Headings found · ${esc(a.recognized_sections.join(", ") || "None")}</p><p>Skill terms · ${esc(Object.keys(a.skill_evidence).join(", ") || "None recognized")}</p><p>Verify columns, fonts and missing lines against your original.</p>${btn("text", "See extracted text")}</details>
`
  );
}
function profiles() {
  let r = roles[state.role];
  return `<h2>Career profile</h2><input id="search" placeholder="Find a career" aria-label="Find a career">${roleSelect("")}
 ${select(
   "stage",
   "Career stage",
   [
     ["student", "Student / internship"],
     ["experienced", "Experienced professional"],
     ["career_changer", "Career changer"],
   ],
   state.stage,
 )}
 ${fieldSummary(draft())}<p>${esc(r.stage_adjustments[state.stage])}</p><h3>${esc(r.name)} · evidence to show</h3>${r.competencies.map((c) => `<p><b>${esc(title(c.name))}</b> · ${draft()?.a.profile_evidence?.[c.name]?.length ? "Lines "+draft().a.profile_evidence[c.name].slice(0,5).join(", ") : "Check for related evidence"}</p><small>${esc(c.evidence)}</small>`).join("")}
 <h3>Tools</h3>${esc(r.tools.join(", "))}<h3>Practice project</h3>${esc(r.project)}<p>Editorial guidance. Employers may use different criteria.</p>`;
}
function roleSelect(q) {
  return select(
    "role",
    "Career",
    roles
      .map((r, i) => [i, r.name])
      .filter((x) => x[1].toLowerCase().includes(q.toLowerCase())),
    state.role,
  );
}
function jobs() {
  return `<h2>Job alignment</h2>${select("job", "Saved job", [["", "Choose a job"], ...state.jobs.map((j) => [j.id, j.name])], state.job)}
 ${btn("newJob", "Add job", "primary")} ${job() ? btn("removeJob", "Delete job") : ""}
 <div id="match">${job() ? "Checking requirements…" : "Paste the posting to compare required and preferred skills."}</div>`;
}
async function showMatch(d, n) {
  if (!job()) return;
  const m = await run("match", d.text, job().text);
  if (n !== rev) return;
  match = m;
  $("#match").innerHTML =
    `<h2>${m.alignment_score == null ? "No classified skills" : m.alignment_score + "% coverage"}</h2><p>${esc(m.calculation)}</p>${Object.entries(
      m.requirements,
    )
      .map(
        ([k, r]) =>
          `<h3>${title(k)} · ${r.demonstrated} / ${r.total}</h3>${r.items.map((x) => `<div class="split">${esc(x.skill_name)} ${x.demonstrated_in_resume ? btn("line", "Line " + x.resume_evidence[0].line, "link", x.resume_evidence[0].line) : "No match"}</div>`).join("")}`,
      )
      .join("")}
 <p>Only add skills you can substantiate. Eligibility and proficiency require manual review.</p><details><summary>Original posting</summary><pre>${esc(job().text)}</pre></details>`;
}
const original = () =>
  draft().text.split("\n")[draft().a.bullets[bullet]?.line - 1] || "";
const edits=new WeakMap()
function rememberEdit(){
 const box=$("#rewrite"),d=draft()
 if(!box||!d)return
 if(!edits.has(d))edits.set(d,new Map())
 const changes=edits.get(d)
 if(box.value===original())changes.delete(bullet)
 else changes.set(bullet,{text:box.value,hint:box.dataset.template==="yes"})
 $("#editState").textContent=changes.has(bullet)?"Unsaved · kept in this tab":"Original wording"
}
function editor(d) {
  const edit=edits.get(d)?.get(bullet)
  if (!d.a.bullets.length)
    return `<h2>No bullet markers found</h2><p>Start a line with • and a space to mark a bullet.</p>${btn("revise", "Edit a text copy")}`;
  const hint=findings(d).find(x=>x.line===d.a.bullets[bullet]?.line)
  return `<h2>Edit a bullet</h2>${select(
    "bullet",
    "Bullet",
    d.a.bullets.map((b, i) => [
      i,
      "Line " + b.line + " · " + b.text.slice(0, 48),
    ]),
    bullet,
  )}
 <blockquote>${esc(original())}</blockquote>${hint?`<div class="rewriteHint"><p>${esc(hint.msg)}</p>${hint.example?`<b>Suggested wording</b><p>${esc(hint.example)}</p>${btn("useHint","Use as starting point")}<small>Replace each bracket with details you can verify.</small>`:""}</div>`:""}<div class="editMeta"><label for="rewrite">Revised bullet</label><small id="editState">${edit?"Unsaved · kept in this tab":"Original wording"}</small></div><textarea id="rewrite" ${edit?.hint?'data-template="yes"':""}>${esc(edit?.text??original())}</textarea>
 <div class="row"><label>Character target<input type="number" min="1" id="limit" value="125" list="sizes"></label><datalist id="sizes">${[100, 120, 125, 130, 150].map((i) => "<option>" + i + "</option>").join("")}</datalist><label>Word limit<input type="number" id="words" min="1" value="30"></label></div>
 <label><input type="checkbox" checked id="strip"> Exclude bullet marker</label><p id="audit" aria-live="polite"></p>${btn("apply", "Save as new text draft", "primary")}<p>The original file stays intact. Verify every claim before using it.</p>${job() ? `<details><summary>Target job</summary><pre>${esc(job().text)}</pre></details>` : ""}`;
}
let auditId = 0;
async function audit() {
  let id = ++auditId,
    limit = Math.max(1, +$("#limit").value || 125),
    s = $("#rewrite").value;
  let a = await run("audit", original(), s, limit, $("#strip").checked);
  if (id !== auditId || !$("#audit")) return;
  $("#audit").innerHTML =
    `<b>${a.count.characters} / ${limit} characters · ${a.count.difference_to_limit === 0 ? "Exact" : Math.abs(a.count.difference_to_limit) + (a.count.within_limit ? " short" : " over · Shorten before submitting.")}</b><br>${a.words} words ${a.words > +$("#words").value ? "· Shorten this bullet to meet your word limit." : ""}<br>${a.new_numeric_claims.length || a.removed_numeric_claims.length ? `<strong class="warn">Before saving, verify the numbers you changed.</strong>` : ""}
 <br>Numbers · ${esc(a.numeric_claims_before.join(", ") || "none")} → ${esc(a.numeric_claims_after.join(", ") || "none")}<br>Skills · ${esc(a.skills.join(", ") || "none")} ${a.lost.length ? " · Removed " + esc(a.lost.join(", ")) : ""}<br>${esc(a.flags.join(" "))}`;
  return a;
}
function history() {
  return `<h2>Draft history</h2>${state.drafts.map((d) => `<div class="finding">${btn("open", (d.id === state.favorite ? "★ " : "") + d.name, "link", d.id)} ${d.archived ? "· Archived · click to restore" : ""} · ${point(d)}<small>${esc(d.source)} · ${d.date}</small></div>`).join("")}<h3>Activity</h3>${state.events.map(([t, x]) => `<p>${esc(x)}<small>${esc(t)}</small></p>`).join("")}`;
}
let baseline
function evolution(d){
 const ds=state.drafts,idx=ds.indexOf(d),base=ds.find(r=>r.id===baseline&&r!==d)||ds[idx-1]||ds[idx+1]
 if(!base)return `<p>Add a second draft to inspect improvements and regressions.</p>${btn("add","Add draft","primary")}`
 const diff=d.a.summary.earned-base.a.summary.earned
 const change=v=>v>0?"+"+v:String(v).replace("-","−")
 const rows=Object.entries(d.a.scores).flatMap(([cat,g])=>Object.entries(g).map(([key,row])=>({cat,key,row,old:base.a.scores[cat][key],delta:row.score-base.a.scores[cat][key].score}))).filter(r=>r.delta)
 const prior=new Set(base.text.split("\n").map(t=>t.trim()))
 const added=d.text.split("\n").map((s,i)=>({s:s.trim(),i:i+1})).filter(x=>x.s&&!prior.has(x.s))
 return `<div class="evo"><label>Compare ${esc(d.name)} with ${select("base","Previous version",ds.filter(r=>r!==d).map(r=>[r.id,r.name]),base.id)}</label>
 <div class="split"><b>${base.a.summary.earned} → ${d.a.summary.earned} / 100</b><strong class="${diff<0?"negative":"positive"}">${change(diff)} points</strong></div>
 ${!!base.file!==!!d.file?'<small>Presentation changed between PDF and text. Layout checks differ.</small>':''}
 ${[1,-1].map(sign=>{const group=rows.filter(r=>r.delta*sign>0);return group.length?`<h3>${sign===1?"Improvements":"Regressions"}</h3>${group.map(({cat,key,old,row,delta})=>`<details><summary>${title(cat)} · ${title(key)} <b class="${delta>0?'positive':'negative'}">${change(delta)}</b></summary><p>${esc(row.reason)}</p><small>Before · ${old.score} points · ${esc(old.evidence.join(", "))}</small><small>Now · ${row.score} points · ${esc(row.evidence.join(", "))}</small></details>`).join("")}`:""}).join("")||"<p>No rubric points changed.</p>"}
 ${btn("inspectPair","Compare both documents","primary",base.id)}
 ${added.length?`<h3>New or revised lines</h3>${added.map(x=>`<div class="evoLine">${btn("inspectLine","Line "+x.i,"link",x.i)} ${esc(x.s)}</div>`).join("")}`:""}</div>`
}
function progress(d) {
  let all = state.drafts,
    group = all.filter((x) => x.a.summary.coverage === d.a.summary.coverage),
    max = d.a.summary.coverage;
  const x = (i) =>
      group.length === 1 ? 150 : 12 + (276 * i) / (group.length - 1),
    y = (r) => 115 - (100 * r.a.summary.earned) / (max || 1);
  return `<h2>Resume Evolution</h2>${evolution(d)}<p>All drafts scored for ${esc(roles[state.role].name)} · ${title(state.stage)}. Job coverage is separate.</p>${max ? `<svg viewBox="0 0 300 135" aria-label="Points by draft"><path d="M10 15H290M10 115H290" stroke="#cdd3d7"/><polyline fill="none" stroke="#153760" stroke-width="2" points="${group.map((r, i) => [x(i), y(r)].join(",")).join(" ")}"/>${group.map((r, i) => `<circle data-a="open" data-v="${r.id}" cx="${x(i)}" cy="${y(r)}" r="6" fill="#153760"><title>${esc(r.name)} · ${point(r)}</title></circle>`).join("")}</svg>` : ""}
 <table><thead><tr><th>Draft</th><th>Formatting</th><th>Bullets</th><th>Points</th></tr></thead><tbody>${group.map((r) => `<tr><td>${btn("open", r.name, "link", r.id)}</td><td>${r.a.summary.categories.formatting.earned}</td><td>${r.a.summary.categories.bullets.earned}</td><td>${point(r)}</td></tr>`).join("")}</tbody></table><p>${all.length - group.length} excluded for different coverage.</p>`;
}
function diffSummary(a, b) {
  let same = a.a.summary.coverage === b.a.summary.coverage;
  return `${point(a)} → ${point(b)} · ${same && a.a.summary.coverage ? "Change " + (b.a.summary.earned - a.a.summary.earned) : "No comparable total"}`;
}
async function compare(n) {
  let list = state.drafts;
  if (list.length < 2) {
    $("#desk").innerHTML =
      "<section><h2>Add another draft to compare.</h2>" +
      btn("add", "Add draft") +
      "</section>";
    return;
  }
  let opts = list.map((x) => [x.id, x.name]);
  if (!list.some((x) => x.id == oldId)) oldId = list[0].id;
  if (!list.some((x) => x.id == newId)) newId = list.at(-1).id;
  const a = list.find((x) => x.id == oldId),
    b = list.find((x) => x.id == newId);
  $("#desk").innerHTML =
    `<section class="compare"><div class="compareTop"><h2>Compare drafts</h2>${btn("swap","Swap drafts ⇄","link")}</div><div class="row">${select("old", "Earlier draft", opts, oldId)} → ${select("new", "Later draft", opts, newId)}${select(
      "mode",
      "Comparison mode",
      ["Changes", "Documents", "Bullets", "Scores"].map((x) => [x, x]),
      mode,
    )}</div><div id="diff"></div></section>`;
  if (a === b) {
    $("#diff").textContent = "Select two different drafts.";
    return;
  }
  let c = await run("compare", a.text, b.text);
  if (n !== rev) return;
  comparison = {
    before: a.name,
    after: b.name,
    points: diffSummary(a, b),
    ...c,
    previous: findings(a),
    current: findings(b),
  };
  const ch = c.changes;
  const delta=b.a.summary.earned-a.a.summary.earned
  const caption=[a,b].map((d,i)=>`<div><small>${i?"After":"Before"} · ${esc(d.name)}</small><strong>${d.a.summary.earned}</strong> / 100</div>`).join("")
  const scoreRow=`<div class="scoreRow">${caption}<div><small>Point change</small><strong class="${delta<0?"negative":"positive"}">${delta>0?"+":""}${delta}</strong></div></div>`
  $("#diff").innerHTML =
    `${scoreRow}<div class="summary">${ch.added_lines.length} lines added · ${ch.removed_lines.length} removed<br>Skills added · ${esc(ch.skills_added.join(", ") || "none")} &nbsp; Removed · ${esc(ch.skills_removed.join(", ") || "none")}</div>`;
  if (mode === "Documents") {
    $("#diff").innerHTML +=
      '<label><input id="sync" type="checkbox" checked> Scroll together</label><div class="pair"><div class="viewer" id="left"></div><div class="viewer" id="right"></div></div>';
    const l = $("#left"),
      r = $("#right");
    for (let [one, two] of [
      [l, r],
      [r, l],
    ])
      one.onscroll = () => {
        if ($("#sync")?.checked && one.matches(":hover"))
          two.scrollTop =
            (one.scrollTop / Math.max(1, one.scrollHeight - one.clientHeight)) *
            (two.scrollHeight - two.clientHeight);
      };
    await Promise.all([draw(l, a), draw(r, b)]);
  } else if (mode === "Scores"){
    const rows=Object.entries(a.a.scores).map(([cat,group])=>{
      const before=a.a.summary.categories[cat],after=b.a.summary.categories[cat]
      const fmt=n=>`<b class="${n<0?"negative":n>0?"positive":""}">${n>0?"+":""}${n}</b>`
      return `<details><summary><span>${title(cat)}</span><span>${before.earned}</span><span>${after.earned}</span>${fmt(after.earned-before.earned)}</summary>${Object.entries(group).map(([name,old])=>{
        const now=b.a.scores[cat][name]
        return `<div class="scoreDetail"><span>${title(name)}</span><span>${old.score}</span><span>${now.score}</span>${fmt(now.score-old.score)}<small>${esc(now.reason)}</small></div>`
      }).join("")}</details>`
    })
    $("#diff").innerHTML+=`<div class="scoreTable"><div><b>Category</b><b>Before</b><b>After</b><b>Change</b></div>${rows.join("")}</div>`
  }
  else if (mode === "Bullets") {
    const rows = [
      ...ch.removed_bullets.map((x) => ["−", x]),
      ...ch.added_bullets.map((x) => ["+", x]),
    ];
    $("#diff").innerHTML +=
      rows
        .map(
          ([k, v]) =>
            `<p class="${k === "+" ? "gain" : "loss"}">${k} ${esc(v.text)} <small>${Array.from(v.text).length} characters including marker · Numbers ${esc(v.text.match(/\d[\d,.%]*/g)?.join(", ") || "none")}</small></p>`,
        )
        .join("") || "No bullet changes.";
  } else
    $("#diff").innerHTML += c.diff
      .map(
        ([k, t]) =>
          `<div class="change ${k === "+" ? "gain" : k === "-" ? "loss" : ""}">${k}  ${esc(t)}</div>`,
      )
      .join("");
}

const tools = [
  "Review",
  "Jobs",
  "Bullets",
  "Compare",
  "Evolution",
  "Profiles",
  "History",
];
function render() {
  if(unmount){unmount();unmount=null;window.scrollTo(0,0)}
  let n = ++rev,
    d = draft();
  match = comparison = null;
  $("#links").innerHTML =
    (home
      ? d
        ? btn("open", "Return to draft", "primary", d.id)
        : btn("method", "Scoring", "link")
      : btn("export", "Export")) +
    btn("privacy", saved ? "Saved locally" : "Privacy", "link")+(home?btn("upload","Upload resume ↗","headerUpload"):"");
  if (home || !d) {
    home = true;
    return landing();
  }
  main.innerHTML = `<h1 class="sr">${esc(d.name)} · ${screen}</h1><div class="tabs"><div id="stripTabs" aria-label="Drafts">${visible()
    .map((x) =>
      btn(
        "open",
        x.name + (x.id === state.favorite ? " ★" : ""),
        d === x ? "active" : "",
        x.id,
      ),
    )
    .join(
      "",
    )}</div>${btn("add", "+ Add draft", "primary")}${btn("manage", "Manage")}</div>
 <nav>${tools.map((t) => btn("nav", t, t === screen ? "active" : "", t)).join("")}</nav><div id="desk" class="${mobile ? "feedback" : ""}"></div>`;
  for(const x of main.querySelectorAll(".active"))x.setAttribute("aria-current","true")
  scrollTabs();
  $("nav .active").scrollIntoView({ block: "nearest", inline: "nearest" });
  if (screen === "Compare") return compare(n).catch(fail);
  $("#desk").innerHTML =
    `<button class="switch" data-a="switch">${mobile ? "Show document" : "Show fixes & feedback"}</button>
 <section class="document"><div class="bar"><span>${esc(d.source)} ${d.pages ? " · " + d.pages + " pp." : ""}</span>${d.file ? btn("toggle", textMode ? "Original PDF" : "View text") : ""}${btn("minus", "−")}${btn("plus", "+")}${btn("fit", "Fit")}</div><div class="viewer" id="doc"></div></section>
 <div role="separator" tabindex="0" aria-label="Resize review panel" aria-orientation="vertical" aria-valuemin="38" aria-valuemax="70" class="divider"></div><section class="panel">${{ Review: review, Profiles: profiles, Jobs: jobs, Bullets: editor, History: history, Evolution: progress }[screen](d)}</section>`;
  for(const q of main.querySelectorAll("blockquote,.quotation")){
    const value=q.textContent.trim()
    q.classList.toggle("hangStart",/^[“‘"']/u.test(value))
    q.classList.toggle("hangEnd",/[”’"']$/u.test(value))
  }
  applyFilter();resizeEditor();draw($("#doc"), d).catch(fail);
  if (screen === "Jobs") showMatch(d, n).catch(fail);
  if (screen === "Bullets" && $("#rewrite")) audit().catch(fail);
}
async function report() {
  const d = draft(),
    m = job() ? await run("match", d.text, job().text) : null;
  let data = {
    method: "Studio 2.1 · 100-point estimate",
    draft: d.name,
    career: roles[state.role].name,
    stage: state.stage,
    posting: job(),
    alignment: m,
    analysis: d.a,
    recommendations: findings(d),
    reviewed: d.status,
    notes: d.notes,
    comparison,
  };
  const body = `# Resume Studio · ${d.name}
${data.career} / ${state.stage} · ${data.method}
Estimated readiness ${point(d)} · ${d.a.summary.grade}

## Evidence
${Object.entries(d.a.scores)
  .map(
    ([c, g]) =>
      title(c) +
      "\n" +
      Object.entries(g)
        .map(
          ([k, v]) =>
            "- " +
            title(k) +
            " · " +
            (v.score ?? "Unassessed") +
            " / " +
            d.a.rubric[c][k] +
            " " +
            (v.reason || "") +
            " " +
            (v.evidence ? JSON.stringify(v.evidence) : ""),
        )
        .join("\n"),
  )
  .join("\n")}
Skills · ${Object.keys(d.a.skill_evidence).join(", ")}

## Job
${job()?.text || "None selected"}
${
  m
    ? (m.alignment_score ?? "Unassessed") +
      " · " +
      m.calculation +
      "\n" +
      Object.entries(m.requirements)
        .map(
          ([k, g]) =>
            k +
            " · " +
            g.items
              .map(
                (x) =>
                  x.skill_name + (x.demonstrated_in_resume ? " ✓" : " missing"),
              )
              .join(", "),
        )
        .join("\n")
    : ""
}

## Review notes
${data.recommendations.map((x, i) => "- " + (x.reviewed ? "Reviewed" : x.level) + " · " + (x.line || "Document") + " · " + x.quote + "\n" + x.msg + (x.example?"\nSuggested wording · "+x.example:"")).join("\n")}
${d.notes}
${comparison ? "\n## " + comparison.before + " → " + comparison.after + "\n" + comparison.points + "\n" + comparison.diff.map((row) => row.join(" ")).join("\n") : ""}

## Limits
${d.a.limitations.join("\n")}`;
  return { data, body };
}
function download(text, ext) {
  let a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([text], { type: ext==="pdf"?"application/pdf":ext==="xlsx"?"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":"text/plain;charset=utf-8" }),
  );
  a.download = (["pdf","xlsx"].includes(ext)?"Resume-Suggestions-":"Resume-Studio-") + state.active + "." + ext;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
async function action(a, v) {
  let d = draft();
  if (a === "close") return dlg.close();
  if (a === "home") {
    home = true;
    render();
    return;
  }
  if(a==="sample"&&examples.every((x,i)=>state.drafts.some(d=>d.example===i&&d.text===x.text)))return openDraft(state.drafts.find(d=>d.text===examples[Number(v)||0].text).id)
  if (a === "sample") {
    if (busy) return;
    busy = true;
    try {
      if (!state.jobs.length) {
        state.jobs = [
          "Audit",
          "Tax",
          "Internal audit",
          "Corporate finance",
          "Financial analytics",
        ].map((name, i) => ({
          name: name + " internship · sample",
          id: i + 1,
          text:
            name +
            " internship\nRequired: Excel and " +
            [
              "financial statements",
              "tax",
              "internal controls",
              "financial modeling",
              "SQL",
            ][i] +
            "\nPreferred: Power BI",
        }));
        state.job = 1;
      }
      for (let i = 0; i < examples.length; i++)
        await add({ text: sample(i), source: "Alex Jones · " + examples[i].name, example:i });
      oldId=state.drafts.at(-4).id;newId=state.active;
      openDraft(state.drafts.at(-4+(Number(v)||0)).id);
    } finally {
      busy = false;
    }
    return;
  }

  if (a === "profiles") return modal("Explore 50 careers", profiles());
  if (a === "method")
    return modal(
      "How scoring works",
      `<p>Studio 2.1 uses the GitHub rubric’s five weights, 23 criteria and letter grades. Each criterion earns points in quarter-point increments. Open any category to see its evidence.</p><p>Career and stage changes rescore all drafts. Job matching stays separate. PDF layout uses font size and page geometry. For text drafts, line length is a proxy for wrapping in Studio.</p><p>The invoice bullet in the Alex Jones example has a separate ten-point writing checklist. Open the example to inspect each check.</p><p>These are automated estimates. Check extracted text and technical context before relying on the score. A grade cannot predict interviews.</p>${btn("profiles", "Browse careers")}`,
    );
  if (a === "add")
    return modal("Add a draft", drop() + btn("paste", "Paste text", "link"));
  if (a === "upload") return $("#file").click();
  if (a === "paste" || a === "revise")
    return modal(
      "New text draft",
      `<p>Creates a separate text version. PDF layout is not carried over.</p><textarea id="input" aria-label="Resume text" maxlength="50000">${a === "revise" ? esc(d.text) : ""}</textarea>${btn("create", "Analyze draft", "primary")}`,
    );
  if (a === "create" || a === "duplicate" || a === "apply") {
    let input;
    if (a === "apply") {
      if($("#rewrite").dataset.template&&/\[|\]/.test($("#rewrite").value)){note("Replace the bracketed prompts before saving.");$("#rewrite").focus();return}
      const result = await audit();
      if (!result || !$("#rewrite").value.trim()) return note("Enter a bullet before saving.")
      if (
        (result.new_numeric_claims.length ||
          result.removed_numeric_claims.length) &&
        !confirm("Numbers changed. Have you verified them?")
      )
        return;
      const arr = d.text.split("\n");
      arr[d.a.bullets[bullet].line - 1] = $("#rewrite").value;
      input = { text: arr.join("\n"), source: "Revision of " + d.name };
    } else
      input =
        a === "duplicate"
          ? { text: d.text, file: d.file, source: d.source, pages: d.pages, layout:d.layout }
          : { text: $("#input").value, source: "Pasted text" };
    dlg.close();
    await add(input);
    if(a==="apply")edits.get(d)?.delete(bullet);
    return openDraft(state.active);
  }
  if (a === "open") {
    dlg.close();
    return openDraft(v);
  }
  if(a==="swap"){[oldId,newId]=[newId,oldId];await compare(++rev);$(".compare [data-a=swap]")?.focus();return}
  if(a==="inspectPair"){oldId=+v;newId=state.active;screen="Compare";mode="Documents";return render()}
  if(a==="inspectLine"){highlight=+v;textMode=true;mobile=false;return render()}
  if (a === "nav") {baseline=null;
    screen = v;highlight=0;
    mobile = true;
    highlight = 0;
    zoom = 1;
  }
  if (a === "switch") {
    mobile = !mobile;
    $("#desk").classList.toggle("feedback", mobile);
    $(".switch").textContent = mobile ? "Show document" : "Show fixes & feedback";
    return;
  }
  if (a === "toggle" || a === "line" || a === "text") {
    textMode = a === "toggle" ? !textMode : true;
    highlight = +v;
    mobile = false;
  }
  if (["plus", "minus", "fit"].includes(a)) {
    zoom =
      a === "fit"
        ? 1
        : Math.min(2.5, Math.max(0.6, zoom + (a === "plus" ? 0.2 : -0.2)));
    let el = $("#doc");
    el.innerHTML = "";
    let replacement = el.cloneNode();
    el.replaceWith(replacement);
    return draw(replacement, d);
  }
  if(a==="useHint"){
    const box=$("#rewrite"),hint=findings(d).find(x=>x.line===d.a.bullets[bullet].line)
    if(box.value!==original()&&!confirm("Replace your unsaved wording with the suggested starting point?"))return
    box.value="• "+hint.example
    box.dataset.template="yes";rememberEdit()
    box.focus()
    const first=box.value.match(/\[[^\]]+\]/)
    if(first)box.setSelectionRange(first.index,first.index+first[0].length)
    return audit()
  }
  if (a === "edit") {
    bullet = d.a.bullets.findIndex((b) => b.line == v);
    screen = "Bullets";
    highlight = +v;
    textMode = mobile = true;
  }
  if(a==="filter"){
    filterBy=v
    applyFilter()
    return
  }
  if (a === "resolve") {
    d.status[v] = !d.status[v];
    persist(
      d.name +
        " · note " +
        v +
        (d.status[v] ? " reviewed" : " reopened"),
    );
    let y = $(".panel").scrollTop;
    $(".fixes").outerHTML = fixes(d);
    applyFilter()
    const item=Array.from(document.querySelectorAll("[data-a=resolve]")).find(el=>el.dataset.v===v&&!el.closest("article").hidden)
    ;(item||$(".fixFilters [aria-pressed=true]"))?.focus({preventScroll:true})
    $(".panel").scrollTop = y;
    note(d.status[v]?"Marked reviewed. Your score changes when you edit the draft.":"Suggestion reopened.")
    return;
  }
  if (a === "manage")
    return modal(
      "Manage draft",
      `<label>Name<input id="rename" maxlength="60" value="${esc(d.name)}"></label><label>Private notes<textarea id="notes">${esc(d.notes)}</textarea></label>${btn("rename", "Save details", "primary")} ${btn("star", state.favorite === d.id ? "Unmark favorite" : "Mark favorite")}<hr>${btn("duplicate", "Duplicate")} ${btn("revise", "Edit text copy")} ${btn("archive", "Archive")} ${btn("back", "Move tab left")} ${btn("forward", "Move tab right")} ${btn("delete", "Delete", "danger")}`,
    );
  if (a === "rename") {
    d.name = $("#rename").value.trim() || d.name;
    d.notes = $("#notes").value;
    d.modified = new Date().toLocaleString();
    persist("Updated " + d.name);
    dlg.close();
  }
  if (a === "star") {
    state.favorite = state.favorite === d.id ? 0 : d.id;
    persist();
    dlg.close();
  }
  if (a === "archive") {
    if (visible().length === 1)
      return modal(
        "Keep one tab open",
        "Add or restore another draft before archiving this one.",
      );
    d.archived = true;
    persist("Archived " + d.name);
    dlg.close();
    openDraft(visible()[0].id);
    note("Archived. Open History to restore.");
    return;
  }
  if (a === "back" || a === "forward") {
    const list = visible(),
      i = list.indexOf(d),
      j = i + (a === "back" ? -1 : 1);
    if (list[j]) {
      [list[i], list[j]] = [list[j], list[i]];
      list.forEach((x, k) => (x.rank = k + 1));
      persist("Moved " + d.name);
    }
    dlg.close();
  }
  if (a === "delete" && confirm("Permanently delete this version?")) {
    state.drafts = state.drafts.filter((x) => x !== d);
    state.active = state.drafts.at(-1)?.id || 0;
    state.events = [];
    persist("Deleted a draft");
    dlg.close();
    home = !draft();
    return openDraft(state.active);
  }
  if (a === "newJob")
    return modal(
      "Add a target",
      `<input id="jobName" aria-label="Job title" placeholder="Role and company" maxlength="120"><textarea id="posting" aria-label="Posting" placeholder="Paste the job description" maxlength="30000"></textarea>${btn("saveJob", "Check requirements", "primary")}`,
    );
  if (a === "saveJob") {
    let text = $("#posting").value.trim();
    if (!text) return;
    state.job = Date.now();
    state.jobs.push({
      name: $("#jobName").value.trim() || text.slice(0, 50),
      text,
      id: state.job,
    });
    persist("Added a job");
    dlg.close();
  }
  if (a === "removeJob" && confirm("Delete this job from the workspace?")) {
    state.jobs = state.jobs.filter((j) => j.id != state.job);
    state.job = "";
    persist();
  }
  if (a === "privacy")
    return modal(
      "Privacy & storage",
      `<p>PDFs, text, jobs and notes are processed here. No account, analytics or remote AI service. Save or export your drafts before reloading. Reloading clears temporary work.</p><p>Local saving uses this browser’s storage. Anyone using the same browser profile can reopen your work. Storage limits vary and clearing site data removes saved drafts. Downloads are separate.</p>${btn("save", saved ? "Erase saved copy" : "Keep drafts on this device", "primary")} ${btn("erase", "Delete all data", "danger")}`,
    );
  if (a === "save" || a === "erase") {
    if (saved || a === "erase") {
      if (
        !confirm(
          a === "erase"
            ? "Delete all drafts, jobs and history?"
            : "Erase the saved copy and keep this tab temporary?",
        )
      )
        return;
      if (db)
        await new Promise((ok, bad) => {
          let tx = db.transaction("studio", "readwrite");
          tx.objectStore("studio").clear();
          tx.oncomplete = ok;
          tx.onabort = () =>
            bad(Error("Could not erase storage. Clear browser site data."));
        });
      saved = false;
      if (a === "erase") {
        window.erasing = true;
        location.reload();
        return;
      }
    } else {
      if (!db) throw Error("Storage unavailable in this browser.");
      saved = true;
      saved = !!(await persist());
    }
    dlg.close();
  }
  if(a==="rubric"){
    const box=$("#scoreDetails")
    box.hidden=!box.hidden
    const toggle=$("[data-a=rubric]")
    toggle.setAttribute("aria-expanded",String(!box.hidden))
    toggle.textContent=box.hidden?"Score breakdown ↓":"Hide breakdown ↑"
    if(box.hidden)return
    const target=$(".panel .criteria summary")
    target.focus({preventScroll:true})
    target.scrollIntoView({block:"center"})
    return
  }
  if(a==="suggestions"){
    busy=true
    dlg.close()
    note("Preparing your suggestions…",true)
    try{
      const {makeReport}=await import("./reports.mjs")
      const bytes=await makeReport(v,{draft:d.name,career:roles[state.role].name,stage:title(state.stage),score:d.a.summary.earned,grade:d.a.summary.grade,items:findings(d),categories:d.a.summary.categories})
      download(bytes,v)
      note((v==="pdf"?"PDF":"Excel")+" download started.")
    } finally {busy=false}
    return
  }
  if (a === "export")
    return modal(
      "Export review",
      `<h3>Fixes &amp; suggestions</h3>${suggestionButtons()}<h3>Full review</h3><p>Includes the selected draft, job and notes${comparison ? " plus the selected comparison" : ""}. Downloads may contain personal information.</p>${["Print / PDF", "Markdown", "JSON", "Plain text", "Resume text"].map((t, i) => btn("download", t, "", i)).join(" ")}`,
    );
  if (a === "download") {
    let { data, body } = await report();
    dlg.close();
    if (v === "0") {
      $("#print").textContent = body;
      window.print();
      $("#print").textContent = "";
      return;
    }
    return download(
      v === "2" ? JSON.stringify(data, null, 2) : v === "4" ? d.text : body,
      ["", "md", "json", "txt", "txt"][v],
    );
  }
  render();
}
window.addEventListener("beforeunload", (e) => {
  if (!saved && state.drafts.length && !window.erasing) {
    e.preventDefault();
    e.returnValue = true;
  }
});
function resizeEditor(){
 const grip=$(".divider"), desk=$("#desk")
 if(!grip)return
 function apply(v){
   const width=Math.max(38,Math.min(70,v))
   desk.style.setProperty("--split",width+"%")
   grip.setAttribute("aria-valuenow",Math.round(width))
   document.body.dataset.split=width
 }
 apply(+(document.body.dataset.split||58))
 grip.onpointerdown=e=>grip.setPointerCapture(e.pointerId)
 grip.onpointermove=e=>{if(grip.hasPointerCapture(e.pointerId))apply(100*(e.clientX-desk.getBoundingClientRect().left)/desk.clientWidth)}
 grip.onkeydown=e=>{if(["ArrowLeft","ArrowRight"].includes(e.key)){e.preventDefault();apply(+document.body.dataset.split+(e.key==="ArrowRight"?2:-2))}}
 grip.ondblclick=()=>apply(58)
}
document.onclick = (e) => {
  let el = e.target.closest("[data-a]");
  if(el&&!busy){
    const {a,v}=el.dataset
    action(a,v).then(()=>{
      if(a==="edit")$("#rewrite")?.focus()
      if(a==="nav"||a==="open"||a==="filter"){
        const target=Array.from(main.querySelectorAll('[data-a="'+a+'"]')).find(x=>x.dataset.v===v&&x.getClientRects().length)
        target?.focus({preventScroll:true})
      }
    }).catch(fail)
  }
};
document.oninput = (e) => {
  if(e.target.id==="rewrite")rememberEdit()
  if (["rewrite", "limit", "words", "strip"].includes(e.target.id))
    audit().catch(fail);
  if (e.target.id === "search") {
    const field=e.target.parentElement.querySelector("#role");
    field.outerHTML=roleSelect(e.target.value);
    e.target.parentElement.querySelector("#role").selectedIndex=-1;
  }
};
document.onchange = async (e) => {
  let { id, value } = e.target;
  if(id==="base"){baseline=+value;return render()}
  if (id === "old") oldId = +value;
  else if (id === "new") newId = +value;
  else if (id === "mode") mode = value;
  else if (id === "bullet") {bullet = +value;highlight=draft().a.bullets[bullet]?.line||0;textMode=true}
  else if (["role", "job", "stage"].includes(id)) {
    if(id==="job"){if(busy)return;state.job=value;persist()}
    else {
      if(!value)return;
      if(busy&&!changing){e.target.value=state[id];return}
      const parent=e.target.parentElement;
      const next={role:parent.querySelector("#role")?.value||state.role,stage:parent.querySelector("#stage")?.value||state.stage};
      next[id]=value;requested=next;
      if(changing)return;
      changing=true;
      try{
        while(requested){
          const pending=requested;
          requested=null;
          await rescore(pending.role,pending.stage)
        }
      }catch(e){requested=null;render();fail(e);return}finally{changing=false}
      if(dlg.open){render();return modal("Explore 50 careers",profiles())}
      if(screen==="Review" && draft()){
        filterBy="All";$(".panel").innerHTML=review(draft());applyFilter()
        $(".panel").scrollTop=0;
        $("#role").focus({preventScroll:true});
        return;
      }
    }
  } else return;
  render();
};
if(state.drafts.some(d=>d.a.feedback_version!==2||d.a.method!=="Studio 2.1"||d.a.role!==roles[state.role].id||d.a.stage!==state.stage)){
 try{await rescore(state.role,state.stage)}catch(e){fail(e);home=true}
}
render();
