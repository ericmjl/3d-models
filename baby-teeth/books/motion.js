// Rebuild with the isolated dependencies in README.md.
import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {STLLoader} from 'three/examples/jsm/loaders/STLLoader.js'
import {unzipSync} from 'fflate'

const black=0x262626, white=0xe0dfdb
const dates=['6/12/26','8/24/26','1/17/27','5/23/27','9/14/27']
const cache=new Map()
function loadParts(key){
 if(!cache.has(key))cache.set(key,(async()=>{
  const original=key==='original'
  const bytes=window.bookArchives?.[key]
   ?Uint8Array.from(atob(window.bookArchives[key]),ch=>ch.charCodeAt(0))
   :new Uint8Array(await (await fetch(original?'library-stars.zip':key+'.zip')).arrayBuffer())
  const files=unzipSync(bytes)
  function piece(name,base=0,flip=false){
   const geo=new STLLoader().parse(files[name+'.stl'].slice().buffer)
   if(flip)geo.rotateX(Math.PI)
   geo.center()
   geo.computeBoundingBox()
   geo.translate(0,0,base-geo.boundingBox.min.z)
   return geo
  }
  if(key==="twist-hearts")return piece("1x-book")
  return {book:piece(original?'5x-volume':'1x-book'),
   cover:piece(original?'5x-cap':'1x-cover',{original:44,band:48,slide:51,hinge:21,swing:52,twist:45.4}[key],['band','twist','original'].includes(key)),
   shelf:piece('1x-shelf')}
 })())
 return cache.get(key)
}
function label(heart,date,note,large){
 const surface=document.createElement('canvas')
 surface.width=384
 surface.height=large?749:note?520:792
 const ctx=surface.getContext('2d')
 ctx.fillStyle='#fffef9'
 ctx.beginPath()
 ctx.roundRect(0,0,surface.width,surface.height,24)
 ctx.fill()
 ctx.fillStyle='#121215'
 ctx.strokeStyle='#212124'
 ctx.lineWidth=5
 ctx.beginPath()
 ctx.roundRect(10,10,surface.width-20,surface.height-20,18)
 ctx.stroke()
 ctx.textBaseline='middle'
 ctx.textAlign='center'
 ctx.font='bold 136px Georgia,serif'
 if(large){
  ctx.save()
  ctx.translate(192,180)
  ctx.scale(10.3,-10.3)
  ctx.beginPath()
  for(const [x,y] of window.coverShapes[+heart])ctx.lineTo(x,y)
  ctx.fill()
  ctx.restore()
 }else ctx.fillText(heart?'♥':'★',192,135)
 if(note){
  ctx.font='italic 49px Georgia,serif'
  ctx.fillText('My tooth',192,255)
  ctx.fillText(date,192,348)
 }else{
  ctx.translate(192,large?531:481)
  ctx.rotate(-Math.PI/2)
  ctx.font=large?'italic 98px Georgia,serif':'italic 116px Georgia,serif'
  ctx.fillText(date,0,0)
 }
 const map=new T.CanvasTexture(surface)
 map.colorSpace=T.SRGBColorSpace
 map.anisotropy=4
 return map
}
function solid(color){
 return new T.MeshStandardMaterial({color,roughness:.69})
}
function attach(parent,geometry,material,x=0,y=0,z=0){
 const obj=new T.Mesh(geometry,material)
 obj.position.set(x,y,z)
 obj.castShadow=obj.receiveShadow=true
 parent.add(obj)
 return obj
}
function makeBook(parts,key,index){
 const original=key==='original',hinge=key==='hinge'
 const group=new T.Group()
 const body=attach(group,parts.book,solid(black))
 const lid=attach(group,parts.cover,solid(white))
 const accessories=new T.Group()
 group.add(accessories)
 const stickers=[]
 const decorated=key==='twist'
 const decals=[]
 const outlines=[]
 if(decorated){
  for(const geometry of [parts.book,parts.hearts]){
   const line=new T.LineSegments(new T.EdgesGeometry(geometry,32),new T.LineBasicMaterial({transparent:true,opacity:.2}))
   body.add(line)
   outlines.push(line)
  }
  for(const polygon of window.coverShapes){
   const shape=new T.Shape(polygon.map(([x,y])=>new T.Vector2(x,y)))
   const geometry=new T.ShapeGeometry(shape)
   const pair=new T.Group()
   accessories.add(pair)
   for(const side of [-1,1]){
    const decal=attach(pair,geometry,solid(white),side*11.28,0,23)
    decal.rotation.set(Math.PI/2,0,side*Math.PI/2,'ZYX')
    decal.castShadow=false
   }
   decals.push(pair)
  }
 }
 function sticker(parent,width,height,x,y,z,note=false){
  const mat=new T.MeshStandardMaterial({alphaTest:.45,roughness:.85})
  const plane=attach(parent,new T.PlaneGeometry(width,height),mat,x,y,z)
  plane.castShadow=false
  stickers.push({mat,note})
  return plane
 }
 if(hinge){
  sticker(accessories,16,33,-21.06,0,10.5).rotation.y=-Math.PI/2
  sticker(lid,31,42,0,0,20.93,true).rotation.y=Math.PI
 }else if(decorated){
  sticker(accessories,20,39,0,-21.06,30.5).rotation.x=Math.PI/2
 }else{
  sticker(accessories,original?15:16,original?31:33,0,original?-19.06:-21.06,28).rotation.x=Math.PI/2
 }
 const accent=solid(white)
 const closure=new T.Group()
 accessories.add(closure)
 function strip(w,d,h,x,y,z){
  return attach(closure,new T.BoxGeometry(w,d,h),accent,x,y,z)
 }
 if(key==='band'){
  for(const side of [-1,1]){
   strip(.8,5,54.6,side*11.4,0,28)
   strip(23.6,5,.8,0,0,28+side*27.4)
  }
 }
 if(key==='hinge'){
  strip(7,14,.14,17.5,0,24.08)
  strip(.14,14,24,21.08,0,12)
  strip(7,14,.14,17.5,0,-.08)
 }
 if(key==='slide'){
  strip(23.8,3,.14,0,8.8,55.08)
  for(const sign of [-1,1])strip(.12,3,15,sign*12,8.8,47.5)
 }
 if(key==='swing'){
  const metal=new T.MeshStandardMaterial({color:0x979798,metalness:.35,roughness:.42})
  attach(accessories,new T.CylinderGeometry(2.95,2.95,2,48),metal,0,14,55).rotation.x=Math.PI/2
  for(const a of [0,Math.PI/2])attach(accessories,new T.BoxGeometry(4,.65,.12),solid(0x272727),0,14,56).rotation.z=a
 }
 const tooth=new T.Group()
 accessories.add(tooth)
 tooth.position.set(0,key==='swing'?-6:0,{original:29,band:33,slide:37,hinge:6,swing:38,twist:31}[key]+5.5)
 const enamel=solid(0xfff5dc)
 function lobe(x,y,z,r,scale){
  attach(tooth,new T.SphereGeometry(r,24,16),enamel,x,y,z).scale.set(...scale)
 }
 lobe(0,0,0,4,[1.07,.94,1])
 for(const x of [-1,1]){
  lobe(x*1.7,0,-2.6,1.7,[1,1.3,1.7])
  for(const y of [-1,1])lobe(x*1.4,y*1.4,2.1,2.5,[1,1,1])
 }
 let lastHeart
 function finish({inverse,heart,plain,ghost}){
  body.material.color.set(inverse?white:black)
  lid.material.color.set(inverse?black:white)
  accent.color.set(key==='hinge'?(inverse?white:black):(inverse?black:white))
  accessories.visible=!plain
  if(decorated){
   body.geometry=heart?parts.hearts:parts.book
   outlines.forEach((line,i)=>{
    line.visible=plain&&i===+heart
    line.material.color.set(inverse?black:white)
   })
   decals.forEach((pair,i)=>{
    pair.visible=i===+heart&&!ghost
    pair.children.forEach(d=>d.material.color.set(inverse?black:0xfffef9))
   })
  }
  if(lastHeart!==heart){
   for(const {mat,note} of stickers){
    mat.map?.dispose()
    mat.map=label(heart,dates[index],note,decorated)
    mat.needsUpdate=true
   }
   lastHeart=heart
  }
  for(const {mat,note} of stickers)if(note)mat.visible=!plain
  body.material.transparent=!!ghost
  body.material.opacity=ghost?.18:1
  body.material.depthWrite=!ghost
  body.castShadow=!ghost
  body.material.needsUpdate=true
 }
 function move(t){
  closure.visible=t===0
  if(key==='band'||original)lid.position.set(Math.max(0,t-.25)*(original?40:47),0,Math.min(t*4,1)*10)
  if(key==='slide')lid.position.x=22*t
  if(hinge){
   const a=-Math.PI*t
   lid.rotation.y=a
   lid.position.set(21.35*(Math.cos(a)-1)-21*Math.sin(a),0,21*(1-Math.cos(a))-21.35*Math.sin(a))
  }
  if(key==='swing'){
   const a=100*t*Math.PI/180
   lid.rotation.z=a
   lid.position.set(14*Math.sin(a),14*(1-Math.cos(a)),0)
  }
  if(key==='twist'){
   lid.rotation.z=-Math.max(0,Math.min(1,(t-.1)/.5))*Math.PI/2
   const lift=1.1*Math.min(1,t*10)+7*Math.max(0,Math.min(1,(t-.6)/.2))
   lid.position.set(Math.max(0,t-.8)*127.5,0,lift)
  }
 }
 return {group,finish,move}
}

window.inspectBook=async function(canvas,key,options){
 const mixed=key==='mixed'
 const keys=mixed?['band','slide','hinge','swing','twist']:Array(5).fill(key)
 const parts=await Promise.all(keys.map(loadParts))
 if(keys.includes('twist'))parts[keys.indexOf('twist')].hearts=await loadParts('twist-hearts')
 const scene=new T.Scene()
 const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio))
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 const camera=new T.OrthographicCamera(-55,55,40,-40,.1,850)
 camera.up.set(0,0,1)
 const controls=new OrbitControls(camera,canvas)
 controls.enablePan=false
 controls.minZoom=.6
 controls.maxZoom=5
 controls.zoomSpeed=.65
 scene.add(new T.HemisphereLight(0xfffefa,0xdae0eb,1.21))
 const keyLight=new T.DirectionalLight(0xfffdfa,2.15)
 keyLight.position.set(-65,-85,143)
 keyLight.castShadow=true
 keyLight.shadow.mapSize.set(1024,1024)
 Object.assign(keyLight.shadow.camera,{left:-90,right:90,top:90,bottom:-90,near:2,far:320})
 keyLight.shadow.normalBias=.1
 keyLight.shadow.bias=-.00012
 scene.add(keyLight)
 for(const [x,y,z,s] of [[80,50,64,1.45],[-40,-50,-60,.46]]){
  const light=new T.DirectionalLight(0xf9f9ff,s)
  light.position.set(x,y,z)
  scene.add(light)
 }
 const single=mixed?null:makeBook(parts[0],key,0)
 if(single)scene.add(single.group)
 const rack=new T.Group()
 scene.add(rack)
 const shelf=attach(rack,parts[0].shelf,solid(black))
 let row
 function fillShelf(){
  row=keys.map((id,i)=>{
   const b=makeBook(parts[i],id,i)
   if(id==='hinge'){
    b.group.rotation.set(Math.PI/2,0,Math.PI/2,'ZYX')
    b.group.position.set(-12,0,28)
   }
   b.group.position.x+=(i-2)*(id==='original'?21.6:25)
   b.group.position.z+=id==='original'?2:3
   rack.add(b.group)
   return b
  })
 }
 const shade=document.createElement('canvas')
 shade.width=shade.height=256
 const context=shade.getContext('2d')
 const gradient=context.createRadialGradient(128,128,0,128,128,128)
 gradient.addColorStop(0,'rgba(20,16,8,0.55)')
 gradient.addColorStop(.55,'rgba(20,16,8,0.22)')
 gradient.addColorStop(1,'rgba(20,16,8,0)')
 context.fillStyle=gradient
 context.fillRect(0,0,256,256)
 const floor=attach(scene,new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({
  map:new T.CanvasTexture(shade),transparent:true,depthWrite:false
 }),0,0,-.24)
 floor.castShadow=floor.receiveShadow=false
 let shelfMode
 function draw(){
  floor.visible=camera.position.z>3
  renderer.render(scene,camera)
 }
 function resize(){
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(!w||!h)return
  const y=shelfMode?Math.max(58,85*h/w):({hinge:55,band:51,swing:49,original:49}[key]||46)
  const x=y*w/h
  Object.assign(camera,{left:-x,right:x,top:y,bottom:-y})
  renderer.setSize(w,h,false)
  camera.updateProjectionMatrix()
  draw()
 }
 function reset(){
  const center=shelfMode?[0,0,29]:key==='hinge'?[-18,0,19]:[key==='band'?12:7,0,32]
  controls.target.set(...center)
  if(shelfMode)camera.position.set(56,-180,117)
  else if(key==='twist')camera.position.set(160,-131,124)
  else if(key==='hinge')camera.position.set(28,-115,165)
  else camera.position.set(key==='swing'||key==='slide'?-72:68,-153,204)
  camera.zoom=1
  controls.update()
  resize()
 }
 function update(next){
  const onShelf=mixed||next.shelf
  floor.scale.set(...(onShelf?[211,91,1]:key==="hinge"?[78,90,1]:[54,74,1]))
  rack.visible=onShelf
  if(single)single.group.visible=!onShelf
  if(onShelf){
   if(!row)fillShelf()
   shelf.material.color.set(next.inverse?white:black)
   row.forEach(b=>b.finish({...next,ghost:false}))
  }else{
   single.finish(next)
   single.move(next.travel/100)
  }
  if(shelfMode!==onShelf){
   shelfMode=onShelf
   reset()
  }else draw()
 }
 function travel(percent){
  single?.move(percent/100)
  draw()
 }
 const observer=new ResizeObserver(resize)
 observer.observe(canvas)
 controls.addEventListener('change',draw)
 canvas.addEventListener('keydown',e=>{
  const drift={ArrowLeft:-.15,ArrowRight:.15,ArrowUp:.15,ArrowDown:-.15}[e.key]
  if(!drift)return
  e.preventDefault()
  const polar=new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target).applyAxisAngle(new T.Vector3(1,0,0),-Math.PI/2))
  if(e.key==='ArrowLeft'||e.key==='ArrowRight')polar.theta+=drift
  else polar.phi=T.MathUtils.clamp(polar.phi-drift,.02,Math.PI-.02)
  camera.position.setFromSpherical(polar).applyAxisAngle(new T.Vector3(1,0,0),Math.PI/2).add(controls.target)
  controls.update()
 })
 update(options)
 canvas.dataset.ready='true'
 return {update,reset,travel}
}
