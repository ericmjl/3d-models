// Bundle with esbuild and three@0.180.0, fflate@0.8.2. See LICENSES.txt.
import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {STLLoader} from 'three/examples/jsm/loaders/STLLoader.js'
import {unzipSync} from 'fflate'

window.inspectBook=async function(key,heart){
 const canvas=document.querySelector('canvas')
 const scene=new T.Scene()
 const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio))
 const camera=new T.OrthographicCamera(-55,55,40,-40,1,600)
 camera.up.set(0,0,1)
 const controls=new OrbitControls(camera,canvas)
 controls.enablePan=false
 controls.minZoom=.7
 controls.maxZoom=5
 scene.add(new T.HemisphereLight(0xffffff,0xdfedf6,1.8))
 for(const [x,y,z,s] of [[-40,-80,100,2],[80,40,60,1.2],[-50,45,-75,.7]]){
  const lamp=new T.DirectionalLight(0xffffff,s)
  lamp.position.set(x,y,z)
  scene.add(lamp)
 }
 const files=unzipSync(new Uint8Array(await (await fetch(key+'.zip')).arrayBuffer()))
 if(!canvas.isConnected){controls.dispose();renderer.dispose();return ()=>{}}
 function piece(name,tint,base,flip){
  const data=files['1x-'+name+'.stl']
  const geo=new STLLoader().parse(data.slice().buffer)
  if(flip)geo.rotateX(Math.PI)
  geo.center()
  geo.computeBoundingBox()
  geo.translate(0,0,base-geo.boundingBox.min.z)
  const mesh=new T.Mesh(geo,new T.MeshStandardMaterial({color:tint,roughness:.7}))
  mesh.add(new T.LineSegments(new T.EdgesGeometry(geo,26),new T.LineBasicMaterial({color:0x143342,transparent:true,opacity:.35})))
  scene.add(mesh)
  return mesh
 }
 const book=piece('book',heart?0xaa527b:0x247692,0,false)
 const lid=piece('cover',heart?0xffafa3:0x89d6bf,{band:48,slide:51,hinge:21,swing:52,twist:47}[key],['band','twist'].includes(key))
 const draw=()=>renderer.render(scene,camera)
 const range=document.querySelector('#travel')
 const ghost=document.querySelector('#inside')
 function update(){
  const t=Number(range.value)/100
  let step=''
  if(key==='band'){
   lid.position.set(Math.max(0,t-.25)*47,0,Math.min(t*4,1)*10)
   step=t<.25?'Remove the band, then lift the rim clear.':'Move the lid aside.'
  }
  if(key==='slide'){
   lid.position.x=22*t
   step='Slide across the rails. Support the loose end.'
  }
  if(key==='hinge'){
   const a=-Math.PI*t
   lid.rotation.y=a
   lid.position.set(21.35*(Math.cos(a)-1)-21*Math.sin(a),0,21*(1-Math.cos(a))-21.35*Math.sin(a))
   step='The tape folds along the left edge.'
  }
  if(key==='swing'){
   const a=100*t*Math.PI/180
   lid.rotation.z=a
   lid.position.set(14*Math.sin(a),14*(1-Math.cos(a)),0)
   step='The cover turns around the screw hole.'
  }
  if(key==='twist'){
   lid.rotation.z=-Math.min(t*2,1)*Math.PI/2
   lid.position.set(Math.max(0,t-.75)*102,0,Math.max(0,Math.min(.25,t-.5))*32)
   step=t<.5?'Turn clockwise until the tabs line up with the slots.':t<.75?'Lift the tabs through the slots.':'Set the cap aside.'
  }
  document.querySelector('#step').textContent=step
  book.material.transparent=ghost.checked
  book.material.opacity=ghost.checked?.17:1
  book.material.depthWrite=!ghost.checked
  book.material.needsUpdate=true
  draw()
 }
 function reset(){
  const center=key==='hinge'?[-18,0,17]:[key==='band'?12:7,0,30]
  controls.target.set(...center)
  camera.position.set(key==='hinge'?12:-55,-115,147)
  camera.zoom=1
  camera.updateProjectionMatrix()
  controls.update()
  draw()
 }
 const observer=new ResizeObserver(()=>{
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(!w||!h)return
  const y={hinge:54,band:56,swing:52}[key]||46
  const x=y*w/h
  Object.assign(camera,{left:-x,right:x,top:y,bottom:-y})
  renderer.setSize(w,h,false)
  camera.updateProjectionMatrix()
  draw()
 })
 observer.observe(canvas)
 controls.addEventListener('change',draw)
 range.oninput=ghost.onchange=update
 document.querySelector('#reset').onclick=reset
 reset()
 update()
 return ()=>{
  observer.disconnect()
  controls.dispose()
  scene.traverse(node=>{node.geometry?.dispose();node.material?.dispose()})
  renderer.dispose()
 }
}
