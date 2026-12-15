import {jsPDF} from "jspdf"
import ExcelJS from "exceljs/dist/exceljs.min.js"
import regular from "./dist/regular.ttf"
import bold from "./dist/bold.ttf"
const green="08674C",ink="172B39",paper="F6F7F4"
const label=s=>s[0].toUpperCase()+s.slice(1)
const status=x=>x.reviewed?"Reviewed":"Open"
const context=d=>[d.draft,d.career,d.stage].join("   /   ")
const warning="Replace bracketed prompts with verified facts. These suggestions are automated estimates."
function pdf(d){
 const doc=new jsPDF({unit:"pt",format:"letter",compress:true,putOnlyUsedFonts:true})
 for(const [style,font] of [["normal",regular],["bold",bold]]){
  doc.addFileToVFS(style+".ttf",font)
  doc.addFont(style+".ttf","Inter",style)
 }
 doc.setProperties({title:"Resume Studio · Fixes and suggestions"})
 let y=0
 const font=(size,weight="normal",color=ink)=>doc.setFont("Inter",weight).setFontSize(size).setTextColor("#"+color)
 function page(){
  if(y)doc.addPage()
  font(10,"bold",green).text("RESUME STUDIO     /     REVIEW",44,43)
  font(10,"bold").text(d.score+" / 100     "+d.grade,568,43,{align:"right"})
  doc.setDrawColor("#CDDCD6").line(44,56,568,56).line(44,745,568,745)
  font(9).text("Private draft review",44,765).text("Page "+doc.getNumberOfPages(),568,765,{align:"right"})
  y=84
 }
 function text(s,size=10,weight="normal",color=ink,indent=0){
  const rows=font(size,weight,color).splitTextToSize(String(s).replace(/\s+/g," ").trim(),522-indent)
  for(const line of rows){
   if(y>727)page()
   font(size,weight,color).text(line,44+indent,y);y+=size*1.44
  }
 }
 page()
 text("Fixes & suggestions",23,"bold")
 text(context(d),12,"bold",green)
 text(d.items.filter(x=>!x.reviewed).length+" open   /   "+d.items.length+" total")
 text(warning,9);y+=12
 if(!d.items.length)text("No automatic issues found. Verify contact details, dates and figures before submitting.")
 d.items.forEach((x,i)=>{
  if(y>600)page()
  doc.line(44,y,568,y);y+=20
  text([String(i+1).padStart(2,"0"),x.level,x.line?"Line "+x.line:"Document",status(x)].join("    /    "),9,"bold",green)
  text(x.topic,12,"bold")
  text(x.quote,10,"normal","49605C",10);y+=3
  text(x.msg)
  if(x.example){y+=4;text("Suggested wording",9,"bold",green);text(x.example,10,"normal",ink,10)}
  y+=12
 })
 return doc.output("arraybuffer")
}
async function xlsx(d){
 const book=new ExcelJS.Workbook()
 book.creator="Resume Studio"
 const paint=color=>({type:"pattern",pattern:"solid",fgColor:{argb:"FF"+color}})
 function sheet(name,widths,head,rows){
  const s=book.addWorksheet(name,{views:[{state:"frozen",ySplit:4}],pageSetup:{orientation:"landscape",fitToPage:true,fitToWidth:1,fitToHeight:0,printTitlesRow:"1:4"}})
  s.columns=widths.map(width=>({width}))
  for(const [i,title] of ["Resume Studio   /   "+name,context(d)+"    ·    "+d.score+" / 100    "+d.grade,warning].entries()){
   s.mergeCells(i+1,1,i+1,widths.length)
   const c=s.getCell(i+1,1)
   c.value=title;c.fill=paint(i===0?ink:paper);c.font={name:"Inter",size:i===0?15:11,bold:i!==2,color:{argb:"FF"+(i===0?"FFFFFF":ink)}}
   c.alignment={vertical:"middle",indent:1,wrapText:true}
   s.getRow(i+1).height=i===0?34:32
  }
  const h=s.addRow(head);h.height=27
  h.eachCell(c=>{c.fill=paint(green);c.font={name:"Inter",bold:true,color:{argb:"FFFFFFFF"}};c.alignment={vertical:"middle",indent:1}})
  rows.forEach((data,i)=>{
   const r=s.addRow(data.map(v=>typeof v==="string"?v.slice(0,32767):v))
   r.height=Math.min(405,17+16*Math.max(1,...data.map((v,j)=>Math.ceil(String(v).length/(widths[j]*.79)))))
   r.eachCell({includeEmpty:true},(c,j)=>{c.fill=paint(i%2?paper:"FFFFFF");c.font={name:"Inter",size:10,bold:j===1,color:{argb:"FF"+(j===1?green:ink)}};c.alignment={wrapText:true,vertical:"top",horizontal:typeof c.value==="number"?"right":"left"}})
  })
  s.autoFilter={from:{row:4,column:1},to:{row:Math.max(4,s.rowCount),column:widths.length}}
  return s
 }
 const s=sheet("Suggestions",[15,14,13,25,45,51,47,25],["Status","Priority","Line","Topic","Original or evidence","Recommended fix","Suggested wording","My notes"],d.items.map(x=>[status(x),x.level,x.line||"Document",x.topic,x.quote,x.msg,x.example,""]))
 for(let i=5;i<=s.rowCount;i++)s.getCell(i,1).dataValidation={type:"list",formulae:['"Open,Reviewed,Done"']}
 if(!d.items.length)s.addRow(["","","","","No automatic issues found.","Check dates, figures and contact details."])
 sheet("Assessment",[34,22,22,24],["Category","Earned","Available","Points remaining"],Object.entries(d.categories).map(([k,v])=>[label(k),v.earned,v.coverage,v.coverage-v.earned]).concat([["Total",d.score,100,100-d.score]]))
 return book.xlsx.writeBuffer()
}
export async function makeReport(format,data){return format==="pdf"?pdf(data):xlsx(data)}
