// Run from the repository root with Chrome and playwright-core installed.
const {chromium}=require('playwright-core')
const fs=require('node:fs')
function drawing(name,x,y,scale,angle,view){
 const svg=fs.readFileSync('src/sketches/'+name+'.svg','utf8')
 const paths=svg.match(/<g fill="none".*?<\/g>/s)[0]
 const labels=name==='think-big'?'<text x="63" y="55">large</text><text x="201" y="55">small</text>':name==='prq'?'<text x="56" y="65">16 bits</text>':''
 return '<g transform="translate('+x+' '+y+') rotate('+angle+') scale('+scale+') translate('+view+')">'+paths+labels+'</g>'
}
const art=[
drawing('think-big',245,122,1.24,-8,'-146 -44'),
drawing('cyclical-pruning',934,117,1.2,6,'-146 -48'),
drawing('hyperbolic',1042,302,1.02,-5,'-222 -57'),
drawing('replayssm',209,313,1.26,5,'-190 -53'),
drawing('input-pruning',271,505,1.05,7,'-146 -45'),
drawing('prq',958,503,1.03,-7,'-146 -58')].join('')
const logo=fs.readFileSync('assets/favicon.svg','utf8')
const font=fs.readFileSync('assets/fonts/italic.woff2').toString('base64')
const html=`<style>@font-face{font-family:EB;src:url(data:font/woff2;base64,${font});font-style:italic}
body{margin:0;background:#fbfaf6;color:#223cad}
aside{position:absolute;left:425px;top:143px;width:350px}
aside svg{width:100%;height:auto}
main{position:absolute;top:384px;width:100%;text-align:center;font:italic 78px/1 EB;color:#1c1b18;letter-spacing:-2px}
.paper path{stroke-width:2.35}text{text-anchor:middle;fill:currentColor;font:italic 20px EB}
</style>
<svg class="paper" width="1200" height="627" viewBox="0 0 1200 627" style="opacity:.82">${art}</svg>
<aside>${logo}</aside><main>askliar.dev</main>`
;(async()=>{const b=await chromium.launch({channel:'chrome'})
try{const p=await b.newPage({viewport:{width:1200,height:627}})
await p.setContent(html);await p.evaluate(()=>document.fonts.ready)
await p.screenshot({path:'public/askliar-linkedin.png'})}finally{await b.close()}})()
