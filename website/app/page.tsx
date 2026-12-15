"use client";
import {useEffect} from 'react'
import {installStory} from './story'
export default function Studio(){
 useEffect(()=>{
   installStory()
   if(!document.querySelector('#studio-module')){
     const script=document.createElement('script')
     script.type='module'; script.id='studio-module';script.src='./studio.js';document.body.append(script)
   }
 },[])
 return <><header><button className="brand" data-a="home"><span className="mark" aria-hidden="true"><i/><i/><i/></span>Resume Studio</button><div id="links"/></header>
 <main><p className="boot">Opening Resume Studio…</p></main><dialog aria-label="Studio controls"/><div role="status" id="notice"/><input type="file" id="file" accept=".pdf,.txt" hidden/><article id="print"/></>
}
