const designs = [
 {id:'flower',title:'First tooth',count:1,parts:2,size:['48 × 47.6 × 19','49.2 × 47.4 × 19'],mass:[31,34],
  note:'One tiny pot for the very first tooth.',
  how:'Lift the lid and place the tooth in the center. Write the date and a name on the 30 mm circle, then stick it on the lid.',
  trade:'The easiest label for little hands. Each new tooth needs another pot.',
  build:'The lid rests in a 22 mm well. Its locating ring leaves 11 mm of height under the rim. Use a wide elastic around the pot to keep the lid on. The star version has gear teeth and the heart version has petals.'},
 {id:'smile',title:'Smile ring',count:20,parts:2,size:['Ø 148.4 × 18.4'],mass:[302],
  note:'One shallow case for all 20 teeth.',
  how:'Number the wells with the round stickers. Put a tooth in the next empty spot, then write the date beside the same number on the lid.',
  trade:'You can read every date at once. Lift the lid on a flat surface because all 20 wells open together.',
  build:'Each well is 17 mm across and 14 mm deep. Cut out the 83 × 101 mm card and attach it to the lid. Apply numbers 1–10 along the top arc from right to left, then 11–20 along the bottom from right to left. The slip cover needs an elastic band for storage.'},
 {id:'library',title:'Little library',count:5,parts:11,size:['114 × 44 × 55'],mass:[258],
  note:'A miniature book for each memory.',
  how:'Take a book off the shelf, lift its cap and slip the tooth inside. Write the date lengthwise on the spine label before sticking it on.',
  trade:'Each tooth stays separate. Start with one shelf and add three more to keep all 20.',
  build:'Print five books and five matching caps per shelf. Each opening is 17 mm across and 20 mm deep, with a 5 mm locating ring on the cap. These caps lift straight off. Place the 15 × 31 mm labels above the shelf lip and tape the cap seams after filling.'},
 {id:'dial',title:'Wishing wheel',count:10,parts:2,size:['Ø 112 × ~20.4'],mass:[171],
  note:'Turn the window to choose a tooth.',
  how:'Line the window up with a well. Add the tooth and write the date on its 22 × 10 mm rim label. Turn the window back to the matching symbol over the solid spot.',
  trade:'The other teeth stay covered when a well is selected. The disk has no lock. Make two wheels for a full set.',
  build:'Each well is 17 mm across and 14 mm deep. An adult fits one M3 × 10 mm pan-head screw through the disk into the 2.5 mm pilot. Tap M3 first. Adjust so the disk turns with slight resistance. The height includes a 2 mm screw head. Put the colored symbol on the disk between the window and the screw.'},
 {id:'cabinet',title:'Tiny drawers',count:20,parts:5,size:['116 × 34 × 78'],mass:[247],
  note:'Four drawers with five places in each.',
  how:'Pinch the overhanging ends and slide out one drawer. Put the tooth in a well, then write the date on the label directly in front of it.',
  trade:'The narrowest shelf footprint for all 20. Use a fine pen on the 18 × 9 mm labels. Support the drawer as you pull it out. There is no stop.',
  build:'Print the case on its back as supplied. The four drawers each have five wells, 17 mm across and 14 mm deep. Stick the labels 20 mm apart, center to center. Store flat on the base and hold the cabinet steady when opening it.'}
]
const current=designs.find(d=>d.id===document.body.dataset.page)
const main=document.querySelector('main')
let hearts=location.hash==='#hearts', openView=true
const logo='<svg width="37" height="37" viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M18 8C9 2 2 9 6 19c2 5 2 15 7 15 3 0 2-11 6-11s3 11 7 11 4-9 6-14q2-5 0-8M18 8q3-2 6-2"/><path d="M31 2q0 6-6 6 6 0 6 6 0-6 6-6-6 0-6-6Z" fill="currentColor"/><path d="M14 15q4 6 9 0"/></svg>'
function choices(items,active,kind){
 return '<div class="switch">'+items.map((t,i)=>'<button data-kind="'+kind+'" data-index="'+i+'" aria-pressed="'+(i===active)+'">'+t+'</button>').join('')+'</div>'
}
function show(){
 const theme=hearts?'hearts':'stars',hash='#'+theme
 const style=choices(['<b>★</b> Boys · Stars','<b>♥</b> Girls · Hearts'],+hearts,'theme')
 const path=d=>d.id+'-'+theme+'-'
 const link=d=>d.id+'.html'+hash
 const capacity=d=>d.count===1?'1 tooth':d.count+' teeth'
 const nav='<header><a href="index.html'+hash+'">'+logo+'Baby teeth</a><a href="'+(current?'index.html'+hash:'../')+'">↖ &nbsp;'+(current?'All five designs':'3D Models')+'</a></header>'
 const gallery=designs.map((d,i)=>'<a '+(d===current?'aria-current="page"':'')+' href="'+link(d)+'"><img alt="" src="'+path(d)+'open.webp"><span><small>0'+(i+1)+'</small> '+d.title+'</span>'+(current?'':'<p>'+d.note+'</p>')+'</a>').join('')
 document.title=(current?current.title:'Five designs')+' · Baby teeth'
 if (!current){
  main.innerHTML=nav+'<section class="intro"><div><small>THE KEEPSAKE COLLECTION</small><h1>Five ways to keep a smile</h1></div>'+style+'</section><section class="gallery">'+gallery+'</section>'
  return
 }
 const d=current,i=designs.indexOf(d)
 const dim=d.size[+hearts]||d.size[0], mass=d.mass[+hearts]||d.mass[0]
 const photo=path(d)+(openView?'open':'closed')+'.webp'
 main.innerHTML=nav+`
 <article><figure><a href="${photo}" target="_blank" aria-label="Enlarge rendering"><img src="${photo}" alt="${d.title}, ${theme}, ${openView?'open':'closed'}"><em>↗</em></a>
 ${choices(['Open','Closed'],+!openView,'view')}</figure>
 <section class="copy"><small>DESIGN &nbsp; 0${i+1} / 05</small>
 <h1>${d.title}</h1><p class="lead">${d.note}</p>${style}
 <dl><div><dt>Holds</dt><dd>${capacity(d)}</dd></div><div><dt>Closed size</dt><dd>${dim} mm</dd></div></dl>
 ${d.id==="library"?`<p><a href="books/index.html${hash}"><strong>Explore five new lids in 3D →</strong></a></p>`:""}
 <p>${d.how}</p><p class="trade">${d.trade}</p>
 <div class="actions"><button data-kind="print">Print date labels</button><a download href="${d.id}-${theme}.zip">STL files ↓</a></div>
 <details><summary>Prototype notes · ${d.parts} printed parts</summary><p>${d.build}</p>
 <p>One set in solid PLA would weigh about ${mass} g at 1.24 g/cm³. Infill changes this. Slice for time and filament usage. Colors come from filament and paper stickers. ${i?'Both themes use the same plastic parts.':''}</p>
 <p>Print on adhesive paper at 100% scale. Check the 50 mm line before cutting along the outlines.</p></details></section></article>
 <nav>${gallery}</nav>`
 document.querySelector('aside').innerHTML=labels(d.id,hearts)
}
main.addEventListener('click',event=>{
 const btn=event.target.closest('button')
 if(!btn)return
 const {kind,index}=btn.dataset
 if(kind==='print'){window.print();return}
 if(kind==='theme'){
  hearts=index==='1'
  history.replaceState(null,'',hearts?'#hearts':'#stars')
 }else openView=index==='0'
 const expanded=main.querySelector('details')?.open
 show()
 if(expanded)main.querySelector('details').open=true
 main.querySelector('[data-kind="'+kind+'"][data-index="'+index+'"]').focus({preventScroll:true})
})
function labels(id,love){
 const ink=love?'#ba3f6b':'#225277'
 let content=''
 function shape(x,y,w,h){
  content+=h?`<rect x="${x-w/2}" y="${y-h/2}" width="${w}" height="${h}" rx="1"/>`:`<circle cx="${x}" cy="${y}" r="${w/2}"/>`
 }
 function text(x,y,s,size=3,color='#23334c'){
  content+=`<text x="${x}" y="${y}" fill="${color}" font-size="${size}" text-anchor="middle" stroke="none">${s}</text>`
 }
 function symbol(x,y,r,col=ink){
  content+=`<path transform="translate(${x},${y}) scale(${r/10})" stroke="none" fill="${col}" d="${love?'M0 9 C-21 -5 -4 -14 0 -6 C4 -14 21 -5 0 9':'M0 -10 3 -3 10 -3 5 2 6 9 0 5 -6 9 -5 2 -10 -3 -3 -3Z'}"/>`
 }
 if(id==='flower')for(let i=0;i<4;i++){
  shape(23+i*36,20,30);symbol(23+i*36,14,4)
 }
 if(id==='smile'){
  shape(45,55,83,101);symbol(45,12,4)
  for(let i=0;i<20;i++){
   const x=25+40*Math.floor(i/10),y=22+i%10*8.4
   text(x-14,y+1,i+1)
   content+=`<path d="M${x-9} ${y+3}h26"/>`
   const u=98+i%5*13,v=12+Math.floor(i/5)*13
   shape(u,v,10);text(u,v+1,i+1)
  }
  symbol(124,81,23)
 }
 if(id==='library')for(let i=0;i<5;i++){
  shape(15+i*21,22,15,31);symbol(15+i*21,12,3.3)
 }
 if(id==='dial'){
  for(let i=0;i<10;i++)shape(16+i%5*28,11+Math.floor(i/5)*14,22,10)
  for(let i=0;i<12;i++)symbol(11+i*13,43,4.3,i===0?'#e67840':ink)
 }
 if(id==='cabinet'){
  for(let i=0;i<20;i++)shape(14+i%5*22,10+Math.floor(i/5)*13,18,9)
  for(let i=0;i<5;i++)symbol(14+i*22,65,7)
 }
 return '<h2>'+current.title+' · '+(love?'Hearts':'Stars')+'</h2><p>Print at 100% on sticker paper. Check the line below with a ruler.</p><svg width="165mm" height="133mm" viewBox="0 0 165 133" fill="none" stroke="#999" stroke-width=".2">'+content+'<path d="M5 118v4m0-2h50m0-2v4" stroke="black"/><text x="24" y="127" fill="black" stroke="none" font-size="3">50 mm</text></svg>'
}
show()
main.insertAdjacentHTML('afterend','<footer>Unprinted prototypes · For adult-supervised keepsakes. Keep teeth and loose parts out of young children’s reach. These designs do not lock.</footer>')
