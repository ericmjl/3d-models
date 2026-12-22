import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {STLLoader} from 'three/examples/jsm/loaders/STLLoader.js';
const el=id=>document.getElementById(id);
async function start(){
const canvas=el('model'),scene=new T.Scene();
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(2,devicePixelRatio));
const cam=new T.OrthographicCamera(-200,200,200,-200,1,3000);
cam.up.set(0,0,1);
const controls=new OrbitControls(cam,canvas);
controls.enablePan=false;controls.minZoom=.65;controls.maxZoom=4;
scene.add(new T.HemisphereLight(0xffffff,0xddedf1,1.68));
for(const [x,y,z,p] of [[-350,-300,450,2.05],[240,180,320,1],[150,-100,-450,1.6]]){
 const light=new T.DirectionalLight(0xffffff,p);light.position.set(x,y,z);scene.add(light)
}
let view='stack';
const loader=new STLLoader();
const models=await Promise.all(['bottom','middle','tray-lid'].map(name=>loader.loadAsync(name+'.stl')));
const colors=[0x26706e,0x69bba6,0xf2b86f];
const groups=models.map((geo,i)=>{
 const group=new T.Group();
 group.add(new T.Mesh(geo,new T.MeshStandardMaterial({color:colors[i],roughness:.78})));
 if(i!==0)group.add(new T.LineSegments(new T.EdgesGeometry(geo,28),new T.LineBasicMaterial({color:0x243c3b,transparent:true,opacity:.4})));
 return group;
});
const stack=[groups[0],...Array.from({length:5},()=>groups[1].clone()),groups[2]];
stack.forEach(m=>scene.add(m));
const puzzles=[];
const texture=await new T.TextureLoader().loadAsync('../challenge/guide.png');
for(let i=0;i<6;i++){
 const map=texture.clone();map.colorSpace=T.SRGBColorSpace;map.repeat.set(600/1830,600/1220);
 map.offset.set((5+i%3*610)/1830,(615-Math.floor(i/3)*610)/1220);map.needsUpdate=true;
 const materials=Array(6).fill(new T.MeshStandardMaterial({color:0xf5f4ef}));
 materials[4]=new T.MeshBasicMaterial({map});
 const tile=new T.Mesh(new T.BoxGeometry(171,171,3.6),materials);
 tile.position.z=(i===0?7.4:3.8)+1.8;stack[i].add(tile);puzzles.push(tile);
}
function render(){renderer.render(scene,cam)}
function update(reset=false){
 const n=+el('qty').value,gap=+el('gap').value;
 stack.forEach((m,i)=>{
  m.visible=view==='stack'?(i<n||i===6&&el('cover').checked):i===({base:0,bottom:0,middle:1,lid:6})[view];
  m.position.z=view==='stack'&&i?12.4+((i===6?n:i)-1)*8.8+gap*(i===6?n:i):0;
 });
 puzzles.forEach(p=>p.visible=view==='stack'&&el('loaded').checked);
 const height=view==='stack'?(el('cover').checked?stack[6].position.z+4:stack[n-1].position.z+(n===1?14.6:11)):(view==='lid'?4:view==='middle'?11:14.6);
 const w=canvas.clientWidth,h=canvas.clientHeight;
 const size=Math.max(325*h/w,245+height*.84);
 cam.left=-size*w/h/2;cam.right=-cam.left;cam.top=size/2;cam.bottom=-cam.top;
 cam.updateProjectionMatrix();
 const target=new T.Vector3(0,0,height/2);
 if(reset){
  cam.zoom=1;cam.position.set(210,-460,view==='base'?-410:315).add(target);cam.updateProjectionMatrix()
 }else cam.position.add(target.clone().sub(controls.target));
 controls.target.copy(target);controls.update();render();
}
function resize(){renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);update()}
controls.addEventListener('change',render);
document.querySelectorAll('button[data-part]').forEach(b=>b.onclick=()=>{
 view=b.dataset.part;
 for(const button of document.querySelectorAll('button[data-part]'))button.setAttribute('aria-pressed',button===b);
 el('options').disabled=view!=='stack';
 update(true);
});
for(const id of ['gap','loaded','cover','qty'])el(id).addEventListener('input',()=>update());
el('home').onclick=()=>update(true);
el('status').hidden=true;
resize();update(true);new ResizeObserver(resize).observe(canvas)
}
start().catch(e=>{console.error(e);el('status').textContent='3D preview unavailable. Open the 3MF to inspect all three parts.'})
