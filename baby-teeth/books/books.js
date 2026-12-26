const books=[
 {id:'band',name:'Bookmark band',extra:'5 mm elastic',
 pitch:'The easiest one to make and reopen.',
 hold:'A rectangular rim keeps the lid straight. A flat elastic sits in a groove around the covers and holds the lid down.',
 use:'Roll the band off, lift the lid and put the tooth inside. Reseat the rim and stretch the band back over both covers.',
 risk:'With the band off, the lid lifts freely. Replace the band if it stretches out.',
 make:'The pocket is 17 × 23 mm with 15 mm clear below the rim. Use a flat loop 5 mm wide and at most 1 mm thick. The groove measures 6 mm wide and 1 mm deep. Its path is about 150 mm around. Choose a loop that stays snug under light tension.'},
 {id:'slide',name:'Sliding pages',extra:'Paper seal',
 pitch:'A ridged lid slides sideways like a page.',
 hold:'Two dovetail rails prevent both turning and lifting. On the shelf, neighboring books and the tall sides limit sideways travel when all five slots are full.',
 use:'Take out one book, peel off the seal and push the ridges sideways. Hold the lid as it comes off. Slide it back until both ends are flush.',
 risk:'There is no end stop. Fold a fresh sticker over the lid and down both sides before moving the book.',
 make:'The well is 17 mm across and 14 mm deep. Print the ridged face up. Clear any first-layer flare from the bottom edges, then check that the slider moves by hand. Run the 54 × 3 mm seal across the top beside the ridges, not across the date.'},
 {id:'hinge',name:'Storybook',extra:'Tape + seal',
 pitch:'It opens like a real book, with room for a note.',
 hold:'Bookbinding tape connects the cover to the spine. A folded sticker on the opposite edge keeps it shut.',
 use:'Lay the book flat, peel off the sticker and open the front cover. Write the date on the spine and a memory on the inside page.',
 risk:'The tape keeps the lid attached, but only the sticker holds it closed. Replace it each time you open the book.',
 make:'The cavity is 21 × 24 × 15 mm. Support the open cover so both inside faces are level. Leave a 0.7 mm gap. Attach a 12 × 51 mm strip of thin flexible tape across the inside joint. Close slowly and check the fold before adding the note. Wrap the 38 × 14 mm seal around the free edge. Put the spine label on the 21 mm body, clear of the seam.'},
 {id:'swing',name:'Swing cover',extra:'M3 screw',
 pitch:'A pivot keeps the lid attached while it turns.',
 hold:'A screw near the back holds the lid to the book. Friction under the head resists turning. The round tooth well is independent of the pivot.',
 use:'Hold the book upright and swing the cover sideways. Return the cover until the edges line up.',
 risk:'The lid has no catch. Check the screw periodically because repeated turns may loosen it.',
 make:'The well is 17 mm across and 14 mm deep. An adult should tap the 2.5 mm pilot to M3 and fit an M3 × 10 mm low-head screw. The recess is 6.8 mm wide and 2 mm deep. Choose a head that fits inside it. Tighten just enough for smooth movement with light resistance.'},
 {id:'twist',name:'Quarter turn',extra:'No hardware',
 pitch:'One dated book per tooth. Five books per shelf.',
 hold:'Two tabs turn under a ledge and drop into shallow pockets. The pockets resist turning while the book stands upright.',
 use:'To open, lift the cap about 1 mm and turn clockwise a quarter turn. Lift it out when the groove points front to back.',
 risk:'To close, line up the tabs with the slots. Lower the cap without pressing, turn it counterclockwise until the groove runs across the book, then let it settle.',
 make:'The well is 17 mm across with 14.4 mm clear below the tabs. Keep the book upright. The tabs are held in their pockets by gravity.'}
]
const main=document.querySelector('main')
function buttons(options,active,kind){
 return '<div class="switch">'+options.map((t,i)=>`<button data-kind="${kind}" data-i="${i}" aria-pressed="${active===i}">${t}</button>`).join('')+'</div>'
}
function quarterLabels(){
 const title=hearts?'Hearts':'Stars'
 const points=window.coverShapes[+hearts].map(([x,y])=>[x,-y].join(',')).join(' ')
 let sheet=''
 for(let i=0;i<20;i++){
  const x=1+(i%5)*21.5,y=2+Math.floor(i/5)*40.5
  sheet+=`<rect x="${x}" y="${y}" width="20" height="39" rx="1"/>
    <polygon points="${points}" transform="translate(${x+10} ${y+9.4}) scale(.536)" fill="#111" stroke="none"/>`
 }
 for(let i=0;i<10;i++){
  const x=125+(i%2)*33,y=17+Math.floor(i/2)*32
  sheet+=`<polygon points="${points}" transform="translate(${x} ${y})" fill="${inverse?'#111':'white'}"/>`
 }
 return `<h2>Little Library · ${title}</h2><p>Print at 100% on white adhesive paper. Write the date below the symbol. The shapes on the right fit both covers of five books.</p>
 <svg width="175mm" height="176mm" viewBox="0 0 175 176" stroke="#777" stroke-width=".2" fill="none">${sheet}<path d="M5 165v4m0-2h50m0-2v4" stroke="black"/><text x="24" y="174" font-size="3" fill="black" stroke="none">50 mm</text></svg>`
}
function labels(){
 if(finalBook)return quarterLabels()
 const symbol=hearts?'M0 3.3C-8 -2 -2 -5 0 -2.3C2 -5 8 -2 0 3.3Z':'M0 -3.6 1 -1.2 3.6 -1.2 1.6 .6 2 3 0 1.8 -2 3 -1.6 .6 -3.6 -1.2 -1 -1.2Z'
 let sheet=''
 for(let i=0;i<5;i++){
  let x=6+(i%5)*30,y=Math.floor(i/5)*40
  sheet+=`<rect x="${x}" y="${4+y}" width="${original?15:16}" height="${original?31:33}" rx="1"/><path transform="translate(${x+8} ${10+y})" stroke="none" fill="#121215" d="${symbol}"/>`
  if(item.id==='hinge')sheet+=`<rect x="${4+i*32}" y="44" width="31" height="42" rx="2"/><rect x="${5+i%3*51}" y="${94+17*Math.floor(i/3)}" width="38" height="14"/>`
  if(item.id==='slide')sheet+=`<rect x="5" y="${45+i*10}" width="54" height="3"/>`
 }
 return `<h2>Little library · ${item.name}</h2><p>Print at 100% on adhesive paper. Write dates lengthwise under each symbol.</p>
 <svg width="165mm" height="175mm" viewBox="0 0 165 175" stroke="#888" stroke-width=".22" fill="none">${sheet}<path d="M5 164v4m0-2h50m0-2v4" stroke="black"/><text x="24" y="173" font-size="3" fill="black" stroke="none">50 mm</text></svg>`
}
const key=document.body.dataset.page
const original=key==='original'
const finalBook=key==='twist'
const prefix=original?'books/':''
const item=original?{
 id:'original',name:'Original book',extra:'Tape',
 pitch:'The first design, with a round plug.',
 hold:'Gravity seats the plug. It has 0.35 mm clearance per side, so the lid can turn and lift off. Tape the seam for upright storage.',
 use:'Lift the cap, place a tooth inside and write the date on the spine.',
 risk:'The five newer designs use a larger shelf.',
 make:'The well is 17 mm across and 20 mm deep. The cap projects 5 mm into the well.'
}:books.find(b=>b.id===key)
let hearts=location.hash==='#hearts'
let inverse=new URLSearchParams(location.search).get('body')==='white'
let travel=100,shelf=false
const viewers=[]
const args=()=> (inverse?'?body=white':'')+(hearts?'#hearts':'#stars')
function link(path,content,extra=''){
 return `<a data-path="${path}" href="${path+args()}" ${extra}>${content}</a>`
}
function canvas(id,title){
 return `<div class="scene"><canvas data-book="${id}" tabindex="0" aria-label="${title}. Drag or use arrow keys to rotate."></canvas><button class="reset" aria-label="Reset ${title} angle" title="Reset angle">↺</button></div>`
}
function printFiles(){
 const white=hearts&&inverse
 const rows=estimates[white?"heartsWhite":hearts?"hearts":"stars"].map((p,i)=>`<tr><td>${['Fit test · black','5 books and shelf · '+(white?'white':'black'),'5 caps · '+(white?'black':'white')][i]}</td><td>${p.time}</td><td>${p.grams.toFixed(2)} g</td></tr>`).join('')
 return `<section class="build" id="fit">
 <div><small>BEFORE THE FULL SET</small><h2>Test the cap first</h2>
 <p>Print the short test piece and its cap together. The piece reproduces the top 11 mm of the book and has an open bottom. Keep it empty.</p>
 <p>Seat the cap and check that it resists a gentle turn and a straight pull. Lift it slightly, turn and remove it. Repeat five times. If it binds, check the slots and tabs for stray filament before printing the set.</p>
 <a class="sample" href="quarter-turn-test.3mf" download>Download fit test · 3MF ↓</a></div>
 <div><small>BAMBU LAB X1 CARBON</small><h2>Two plates per shelf</h2>
 <table><thead><tr><th>Print</th><th>Time</th><th>PLA</th></tr></thead><tbody>${rows}</tbody></table>
 <p class="trade">Sliced at 0.20 mm with a 0.4 mm nozzle, Bambu PLA Basic, textured PEI, three walls, 12% infill and no supports. The fit test is separate. ${hearts?'The Hearts download matches the selected colors.':'To reverse the Stars colors, swap the filament assignments in Bambu Studio.'}</p>
 <p class="trade">The shelf measures 131 × 48 × 59 mm. Print four sets in total for 20 teeth. Print the 20 × 39 mm spine labels at 100% on white sticker paper. Check the 50 mm line and write the dates lengthwise. Cut out the ten matching shapes for the recessed covers if you want the contrast shown here.</p></div></section>`
}
function show(){
 const nav='<header>'+link(prefix+'index.html','<svg width="32" height="32" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="4" width="7" height="24" rx="1"/><rect x="10" y="4" width="7" height="24" rx="1"/><path d="M2 9h15M2 23h15M18 6l6 -2 6 22 -6 2z"/></svg>Little library')+link(original?'index.html':item?'index.html':'../library.html','↖ &nbsp;'+(original?'Baby teeth':item?'All five':'Original book'))+'</header>'
 const styles='<div class="styles">'+buttons(['<i></i>Black book','<i></i>White book'],+inverse,'body')+buttons(['★ Stars','♥ Hearts'],+hearts,'theme')+'</div>'
 const cards=books.map((b,i)=>{
  const title=link(prefix+b.id+'.html',`<span><small>0${i+1}</small> ${b.name} ↗</span>`,b===item?'aria-current="page"':'')
  return item?title:`<section>${canvas(b.id,b.name)}${title}<p>${b.pitch}</p></section>`
 }).join('')
 document.title=(item?item.name:'Five ways to close a book')+' · Little library'
 const instructions='Drag to rotate · Pinch or scroll to zoom'
 const controls='<div class="tools"><button data-end="0">Closed</button><input type="range" id="travel" min="0" max="100" value="100" aria-label="Open lid"><button data-end="100">Open</button></div>'
 if(!item){
  main.innerHTML=nav+`<section class="intro"><div><small>ONE TOOTH PER BOOK</small><h1>Five ways to close a book</h1></div>${styles}</section>
   <div class="bar"><p>${link('twist.html','<strong>Final design · Quarter turn ↗</strong>')}<br>${instructions}</p>${controls}</div>
   <section class="gallery">${cards}<section>${canvas('mixed','Mixed shelf')}<span>One shelf, five dates</span><p>All five designs fit together. Four shelves hold 20 teeth.</p></section></section>`
 }else{
  const b=item,m=mass[key]
  const solidEstimate=original?'A full set of five books and a shelf would weigh about 258 g in solid PLA.':`In solid PLA, each book with cover would weigh about ${m.book} g and the shelf ${m.shelf} g.`
  main.innerHTML=nav+`<article><figure>
  ${buttons(['One book','Full shelf'],0,'mode')}
  ${canvas(key,b.name)}
  <div id="single">${controls}<p id="step"></p></div>
  <div class="tools"><label id="ghost"><input type="checkbox" id="inside"> See inside</label>
  <label><input type="checkbox" id="plain"> Printed parts only</label></div>
  <p class="hint">${instructions}</p></figure>
  <section class="copy"><small>${finalBook?'LITTLE LIBRARY · FINAL DESIGN':original?'FIRST EDITION':'BOOK 0'+(books.indexOf(b)+1)+' / 05'}</small><h1>${b.name}</h1>
  <p class="lead">${b.pitch}</p>${styles}
  <dl><div><dt>Book size</dt><dd>${original?'21 × 38 × 53':'24 × 42 × 56'} mm</dd></div><div><dt>Needs</dt><dd>${b.extra}</dd></div></dl>
  ${finalBook?'<p class="trade">The shape is recessed into both covers. Select Printed parts only to hide the contrasting stickers.</p>':''}
  <p>${b.hold}</p><p>${b.use}</p><p class="trade">${b.risk}</p>
  ${original?link('books/index.html','<strong>Compare the five new closures →</strong>'):''}
  ${finalBook?'<div class="project"><a download href="quarter-turn.3mf">Download five-book set · 3MF ↓</a><a href="#fit" id="jump">Fit test and estimates ↓</a></div>':''}
  <div class="actions"><button data-kind="print">${finalBook?'Print labels & cutouts':'Print date labels'}</button><a download href="${original?'library-stars':key}.zip">STL files ↓</a></div>
  ${finalBook?`<p class="trade">${b.make}</p>`:`<details><summary>Assembly, labels and print estimates</summary><p>${b.make}</p>
  <p>Print the ${original?'15 × 31':'16 × 33'} mm stickers at 100% and check the 50 mm line. Write each date below the symbol and center the sticker on the spine. The tooth, sticker, fasteners and hardware are separate from the printed parts.</p>
  <p>Print five matching books and covers plus one ${original?'original shelf (114 × 44 × 55 mm with books)':'131 × 48 × 59 mm shelf'}. Use the same filament for the shelf and bodies, then the opposite color for the covers.</p>
  <p>${solidEstimate} This assumes 1.24 g/cm³. Slice for the actual infill, filament and time. Both themes use the same parts.</p></details>`}</section></article>
  ${finalBook?printFiles():''}
  <nav>${cards}</nav>`
 }
 if(finalBook)document.querySelector('#jump').onclick=e=>{
  e.preventDefault()
  document.querySelector('#fit').scrollIntoView()
 }
 refresh()
 document.querySelectorAll('canvas').forEach(async el=>{
  try{
   const viewer=await window.inspectBook(el,el.dataset.book,options())
   viewers.push(viewer)
   viewer.update(options())
   el.parentElement.querySelector('.reset').onclick=viewer.reset
  }catch(error){
   console.error(error)
   el.parentElement.textContent='Could not load this interactive model. Check your connection and WebGL support, then reload.'
  }
 })
}
function options(){
 return {heart:hearts,inverse,travel,shelf,ghost:document.querySelector('#inside')?.checked,plain:document.querySelector('#plain')?.checked}
}
function step(){
 document.querySelector('#travel').value=travel
 if(!item)return
 document.querySelector('#step').textContent={
  original:'The plug lifts straight out and can turn freely.',
  band:'Remove the elastic before lifting the cover.',
  slide:'Support the lid as it slides off the rails.',
  hinge:'The cover folds back along the taped spine.',
  swing:'The screw keeps the pivot attached.',
  twist:travel<10?'Lift about 1 mm to free the tabs.':travel<60?'Turn clockwise a quarter turn.':travel<80?'Lift through the two slots.':'Slide toward Closed to see the tabs seat.'
 }[key]
}
function refresh(){
 document.querySelectorAll('[data-path]').forEach(a=>a.href=a.dataset.path+args())
 const state={body:+inverse,theme:+hearts,mode:+shelf}
 for(const btn of main.querySelectorAll('[data-i]'))btn.setAttribute('aria-pressed',state[btn.dataset.kind]===+btn.dataset.i)
 if(item){
  if(finalBook){
   const suffix=hearts?'-hearts':''
   const edition=hearts?'Hearts':'Stars'
   const project=document.querySelector('.project a[download]')
   project.href='quarter-turn'+suffix+(hearts&&inverse?'-white':'')+'.3mf'
   project.textContent='Download '+edition+(hearts&&inverse?' · White books':' set')+' · 3MF ↓'
   const stl=document.querySelector('.actions a[download]')
   stl.href='twist'+suffix+'.zip'
   stl.textContent=edition+' STL ↓'
   document.querySelector('.lead').textContent=edition+' · Five books and a shelf'
   document.querySelector('.build').outerHTML=printFiles()
  }
  document.querySelector('aside').innerHTML=labels()
  document.querySelector('#single').hidden=shelf
  document.querySelector('#ghost').hidden=shelf
  if(original)document.querySelector('[download]').href='library-'+(hearts?'hearts':'stars')+'.zip'
 }
 step()
 viewers.forEach(v=>v.update(options()))
}
function move(t){
 travel=t
 step()
 viewers.forEach(v=>v.travel(t))
}
main.addEventListener('click',e=>{
 const btn=e.target.closest('button')
 if(!btn)return
 const {kind,i,end}=btn.dataset
 if(end!==undefined)return move(+end)
 if(!kind)return
 if(kind==='print')return window.print()
 if(kind==='body')inverse=i==='1'
 if(kind==='theme')hearts=i==='1'
 if(kind==='mode')shelf=i==='1'
 history.replaceState(null,'',location.pathname+args())
 refresh()
})
main.addEventListener('input',e=>{
 if(e.target.id==='travel')move(+e.target.value)
 else refresh()
})
show()
window.addEventListener('hashchange',()=>{
 if(location.hash==='#hearts'||location.hash==='#stars'){
  hearts=location.hash==='#hearts'
  refresh()
 }
})
