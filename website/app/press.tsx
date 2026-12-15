import React from "react"

// The two planes share page coordinates so the printed band winds behind the sheet.
export function Band({front=false}:{front?:boolean}){
 const id=front?'near':'far'
 const band=front?"M-84 415 C-79 459 6 518 118 471 L136 511 C30 551 -75 511 -84 415Z":"M-84 415 C-102 314 54 213 215 154 C406 84 547 85 515 182 C498 232 408 295 307 343 L277 279 C398 229 525 140 467 134 C342 121 -78 320 -84 415Z"
 return <svg aria-hidden="true" focusable="false" className={'pressBand '+id} viewBox="0 0 400 510" overflow="visible">
 <defs>
 <linearGradient id={id} x1="0" y1="0" x2={front?1:.95} y2={front ? .12 : .48}>
 {['#315014','#b1d22b','#eeff6c','#e5ff38','#9dae05','#405203','#d4eb32','#faffb9','#eaff41'].map((v,i)=><stop key={i} offset={i/8} stopColor={v}/>)}
 </linearGradient>
 <pattern id={'dots'+id} patternUnits="userSpaceOnUse" width="3.2" height="3.2" patternTransform="rotate(24)"><circle cx="1.6" cy="1.6" r=".81" fill="#10130c"/></pattern>
 </defs>
 {!front&&<g fill="none">
 <ellipse cx="200" cy="260" rx="347" ry="115" transform="rotate(-32 200 260)" stroke="#ecff54" strokeWidth="1.7" strokeDasharray="1 7" strokeLinecap="round"/>
 <ellipse cx="210" cy="258" rx="304" ry="197" transform="rotate(-48 210 258)" stroke="#fbf8dc" strokeOpacity=".38"/>
 </g>}
 <path d={band} fill={'url(#'+id+')'}/>
 <path d={band} fill={'url(#dots'+id+')'} opacity=".5"/>
 {front&&<g transform="translate(120 488) rotate(-21)">
 <path d="M-17 -46 L63 0 -17 46Z" fill="#ebff47"/>
 <path d="M-17 46 L63 0 -17 3Z" fill="#b8d01a"/>
 <path d="M-17 46 L63 0 -17 3Z" fill={'url(#dots'+id+')'} opacity=".7"/>
 </g>}
 {!front&&<g stroke="#ff7655" strokeWidth="6" strokeLinecap="round"><path d="M-25 55l-37 -13m50 -6l-25 -34m46 24l-5 -33"/></g>}
 </svg>
}
export function Wheel(){
 return <svg className="wheel" viewBox="-50 -50 100 100" aria-hidden="true">
 <defs><linearGradient id="curl" x2=".85" y2=".8"><stop stopColor="#fffdeb"/><stop offset=".43" stopColor="#fffdeb"/><stop offset=".85" stopColor="#dfff38"/><stop offset="1" stopColor="#67730a"/></linearGradient></defs>
 {[0,90,180,270].map(i=><path key={i} transform={'rotate('+i+')'} fill="url(#curl)" d="M0 0Q44 -1 44 -44A44 44 0 0 0 0 0"/>)}
 </svg>
}
