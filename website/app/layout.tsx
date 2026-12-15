import type { ReactNode } from 'react'
export const metadata={title:'Resume Studio — Finance & Accounting',description:'Check your resume, match a job and compare drafts privately in your browser.'}
export default function Layout({children}:{children:ReactNode}){
 return <html lang="en"><head><link rel="stylesheet" href="./style.css" /></head><body>{children}</body></html>
}
