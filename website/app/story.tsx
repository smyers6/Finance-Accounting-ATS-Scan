"use client"
import {Band,Wheel} from "./press"
import React,{useState,useRef,useLayoutEffect} from "react"
import {createRoot} from 'react-dom/client'
import {gsap} from 'gsap'
import {ScrollTrigger} from 'gsap/ScrollTrigger'
import {motion,useReducedMotion} from 'framer-motion'
type Draft={name:string,label:string,score:number,rating:number,text:string,note:string}
type StoryProps={drafts:Draft[]}
function Icon({name}:{name:string}){
 const paths:Record<string,string>={
 upload:"M12 16V3m-6 6 6-6 6 6M4 15v5h16v-5",
 arrow:"M4 12h16m-6-6 6 6-6 6",
 down:"M12 3v17m-7-7 7 7 7-7",
 lock:"M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3m-4 4v3",
 pen:"M4 20l4-1L21 6l-3-3L5 16zM15 6l3 3M4 20h16"}
 return <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name]}/></svg>
}
function Story({drafts}:StoryProps){
 const [step,setStep]=useState(0),reduce=useReducedMotion()
 const stage=useRef<HTMLDivElement>(null),track=useRef<ScrollTrigger|null>(null)
 const value=useRef<HTMLSpanElement>(null),current=useRef(drafts[0].score)
 const d=drafts[step],previous=drafts[step-1]
 useLayoutEffect(()=>{
  gsap.registerPlugin(ScrollTrigger)
  const media=gsap.matchMedia()
  media.add("(min-width: 900px) and (min-height: 660px) and (prefers-reduced-motion: no-preference)",()=>{
    const s=stage.current!
    const update=(p:number)=>setStep(Math.min(3,Math.floor(p*4)))
    const t=ScrollTrigger.create({trigger:s,start:"top top",end:"bottom bottom",onUpdate:self=>update(self.progress),onRefresh:self=>update(self.progress)})
    track.current=t
    return ()=>{track.current=null;t.kill()}
  })
  return ()=>media.revert()
 },[])
 useLayoutEffect(()=>{
   const number={v:current.current}
   const tween=gsap.to(number,{duration:reduce?0:.38,v:d.score,ease:'power2.out',onUpdate(){
    current.current=number.v
    if(value.current)value.current.textContent=String(Math.round(number.v*100)/100)
   }})
   return ()=>{tween.kill()}
 },[d,reduce])
 function jump(i:number){
   const t=track.current
   setStep(i)
   if(t)window.scrollTo({top:t.start+(t.end-t.start)*(i===0?0:(i+.26)/4),behavior:'instant'})
 }
 return <div ref={stage} className="hero">
 <div className="storyPin">
 <div className="stageGrid">
 <section className="pitch">
 <div className="eyebrow flex items-center gap-3"><Wheel/> Finance &amp; Accounting</div>
 <h1>Make every<br/><span>line count.</span></h1>
 <p>Choose from 50 finance and accounting roles. Get a score out of 100, see what to fix and compare drafts.</p>
 <div className="heroActs flex items-center"><button data-a="upload" className="solid"><Icon name="upload"/>Upload resume</button>
 <button data-a="sample" data-v={step} className="textAct">Try the demo <Icon name="arrow"/></button></div>
 <div className="local flex items-center gap-2"><Icon name="lock"/>Files stay in your browser <button className="pasteNow" data-a="paste">Paste text</button></div>
 </section>
 <section className="proof" aria-label="Alex Jones resume evolution">
 <div className="deskArt">
 <div className="pile"><Band/>
 <div className="backPage"/><div className="backPage closest"/>
 <motion.div className="page" animate={{rotate:reduce?0:[-5,-3,-1.5,0][step]}} transition={{duration:reduce?0:.45,ease:[.22,.61,.36,1]}}>
 <div className="docHead"><div>Alex Jones</div><div className="docMono">RESUME &nbsp; / &nbsp; 0{step+1}</div></div>
 <motion.div key={step} initial={reduce?false:{opacity:.4,y:3}} animate={{opacity:1,y:0}} transition={{duration:reduce?0:.24,ease:"easeOut"}}>
 {d.text.split('\n').map((line,i)=>{
 if(!i)return null
 const head=[2,5,9,13,16].includes(i),strong=[3,6,10,14].includes(i)
 const changed=previous&&previous.text.split('\n')[i]!==line
 return <div key={i} className={head?'sectionTitle':strong?'subTitle':i===1?'contact':i===7?'selectedLine':i===17?'skillsText':'docLine'}><div><span className={changed&&i!==7?'changedLine':''}>{line}</span></div></div>
 })}
 </motion.div>
 </motion.div>
 <Band front/><div className="paperScore"><span>Resume score</span><div><span ref={value}>{drafts[0].score}</span><small> / 100</small></div><div className="meter"><motion.i style={{width:"100%",transformOrigin:"left"}} animate={{scaleX:d.score/100}} transition={{duration:reduce?0:.38}}/></div></div>
 <motion.div className="proofNote" aria-live="polite" key={step} initial={reduce?false:{y:4,opacity:0}} animate={{y:0,opacity:1}} transition={{duration:reduce?0:.25,ease:"easeOut"}}><div><b><Icon name="pen"/>Invoice bullet · {d.rating}/10</b><div className={/^[“‘"']/.test(d.note)?"quotation hangStart":"quotation"}>{d.note}</div></div></motion.div>
 </div>
 </div>
 <div className="draftRail flex" role="group" aria-label="Example versions">{drafts.map((v,i)=><button key={i} aria-pressed={step===i} data-preview={i+1} onClick={()=>jump(i)}>{v.name}<small>{v.score}</small></button>)}</div>
 <span className="sr" aria-live="polite">{d.name} · {d.score} of 100 · External Audit student</span>
 </section>
 </div>
 <div className="storyFoot flex items-center justify-between">
 <button className="scrollGuide" onClick={()=>step<3?jump(step+1):document.querySelector('#start')?.scrollIntoView({behavior:reduce?'instant':'smooth'})}><Icon name="down"/>{step<3?'Explore the drafts':'Start your review'}</button>
 <motion.div className="excerpt" key={step} initial={reduce?false:{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{duration:reduce?0:.25}}><b>Alex Jones &nbsp; / &nbsp; External Audit &nbsp; / &nbsp; {d.name}</b>{d.text.split('\n')[7].replace(/^• /,'')}</motion.div>
 <div className="counter flex items-center gap-3"><b>0{step+1}</b><span className="railLine"><i style={{width:"100%",transformOrigin:"left",transform:"scaleX("+((step+1)/4)+")"}}/></span>04</div>

 </div>
 </div>
 </div>
}
declare global{interface Window{mountStudioStory:(el:HTMLElement,d:Draft[])=>()=>void}}
export function installStory(){
 window.mountStudioStory=(el,drafts)=>{
   const root=createRoot(el)
   root.render(<Story drafts={drafts}/>)
   return ()=>root.unmount()
 }
}
