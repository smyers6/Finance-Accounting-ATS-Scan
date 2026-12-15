import type { ReactNode } from 'react'
const title='Resume Studio — Finance & Accounting'
const description='Check a resume against 50 finance and accounting roles, edit individual bullets and compare drafts privately in your browser.'
const image={url:'https://raw.githubusercontent.com/smyers6/Finance-Accounting-ATS-Scan/feat/resume-studio/website/resume-studio-preview.png',width:1200,height:630,alt:'Resume Studio showing Alex Jones’s final audit resume, highlighted invoice review and 91.75 out of 100 assessment.'}
export const metadata={
 title,description,
 openGraph:{type:'website',siteName:'Resume Studio',title,description,images:[image]},
 twitter:{card:'summary_large_image',title,description,images:[image]}
}
export const viewport={themeColor:'#0c100e'}
export default function Layout({children}:{children:ReactNode}){
 return <html lang="en"><head><link rel="stylesheet" href="./style.css" /></head><body>{children}</body></html>
}
