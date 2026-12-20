import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
const get=s=>document.querySelector(s), canvas=get('canvas'), scene=new T.Scene();
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
const cam=new T.OrthographicCamera(-1,1,1,-1,.1,3000);
cam.up.set(0,0,1);
const orbit=new OrbitControls(cam,canvas);
orbit.enablePan=false;orbit.minZoom=.5;orbit.maxZoom=4;
scene.add(new T.HemisphereLight(0xffffff,0xc4d1d4,1.65));
for(const [x,y,z,p] of [[-250,-300,430,2.1],[250,180,200,1.1]]){
 const l=new T.DirectionalLight(0xffffff,p);l.position.set(x,y,z);scene.add(l)
}
function model(index,color){
 const [v,f]=meshes[index],g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(v.flat(),3));g.setIndex(f.flat());
 const m=new T.Mesh(g,new T.MeshStandardMaterial({color,flatShading:true}));
 m.add(new T.LineSegments(new T.EdgesGeometry(g,28),new T.LineBasicMaterial({color:0x102e33,transparent:true,opacity:.25})));
 scene.add(m);return m
}
const base=model(0,0x397078),top=model(1,0x70aaab),stops=[model(2,0xff8835),model(2,0xff8835)];
function pack(w,d,h,accent){
 const group=new T.Group();scene.add(group);
 function box(a,b,c,y,z,r,color){
  const m=new T.Mesh(new RoundedBoxGeometry(a,b,c,3,r),new T.MeshStandardMaterial({color}));
  m.position.set(0,y,z);group.add(m)
 }
 box(54,d-6,15,-(d-6)/2,7.5,2,0x222b32);
 box(w,d,h-15,-d/2,(h+15)/2,9,0x313943);
 box(w-22,d-24,1,-d/2,h,0.4,accent);
 box(w-28,d-30,1,-d/2,h+.2,.4,0x26323a);
 box(54,2,28,-d,38,1,0x171c22);
 box(36,2,4,-d-1,39,1,accent);
 return group
}
const packs=[pack(101.6,182.88,109.22,0xf3cf47),pack(94,165,80,0x9eda55)];
const scenes=[
 ['Two independent bays','The 8 Ah pack sits below the 7.5 Ah pack. Each shelf has its own orange backstop. Battery shapes are approximate.'],
 ['A 3 × 5 base','Fifteen feet locate the solid frame on a Gridfinity baseplate. The lower opening is 112 mm wide and 128 mm tall.'],
 ['Set the lower stop','Lift both pegs clear, move one row at a time and press down. The fifth pair from the front gives 179 mm between stops.'],
 ['Fit the shelf','Align the four tabs and both finger pulls. Dry-fit first, then bond the shelf to the wall tops. Leave the stops removable.'],
 ['Adjust the upper bay','The 102 mm upper guides have a separate stop. The two rows of sockets allow seven settings at 5 mm intervals.'],
 ['Lift, then pull','Reach under the front through the 32 mm cutout. Lift about 7 mm to clear the 6 mm lips. Support the pack as you withdraw it.']
];
const views=[null,['Set each depth','Select a setting to isolate that shelf and move its stop. These settings preview the physical slots.'],['Lower frame','Solid walls, a split front lip and four tabs support and locate the upper shelf.'],['Upper shelf','The two rear socket rows match the lower bay. The split front lip leaves the center open for your fingers.'],['Removable backstop','Two broad pegs have friction ribs. Press the stop into the test strip first. The recessed center leaves room for the connector.'],scenes[0]];
const tabs=[...document.querySelectorAll('nav button')],sliders=[...document.querySelectorAll('#depth input')];
let mode=0,t=0,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,active=0,last=0,key='',size=320;
function layout(){
 const w=canvas.clientWidth,h=canvas.clientHeight;
 renderer.setSize(w,h,false);
 const half=size/2*Math.max(1,h/w);
 cam.top=half;cam.bottom=-half;cam.left=-half*w/h;cam.right=-cam.left;cam.updateProjectionMatrix();
}
new ResizeObserver(layout).observe(canvas);
function aim(x,y,z,span,az=.6,el=.44){
 size=span;orbit.target.set(x,y,z);cam.zoom=1;
 cam.position.set(Math.sin(az)*Math.cos(el),-Math.cos(az)*Math.cos(el),Math.sin(el)).multiplyScalar(700).add(orbit.target);
 orbit.update();layout()
}
function pause(value){playing=!value;get('#play').textContent=playing?'Pause':'Play'}
function update(){
 const i=Math.floor(t/6),u=t%6, k=mode+'-'+i+'-'+active;
 const ramp=(a,b)=>T.MathUtils.smoothstep(u,a,b);
 const focus=mode===1?active:-1;
 const onlyFrame=mode===2||focus===0,onlyTop=mode===3||focus===1;
 const tour=mode===0;
 const both=mode===5||tour&&(i===0||i===5);
 base.visible=!onlyTop&&mode!==4;
 top.visible=!onlyFrame&&mode!==4&&(!tour||i>=3||i===0);
 top.position.z=seat+(tour&&i===3?74*(1-ramp(.8,4.7)):0);
 if(key!==k){
  key=k;const [title,copy]=views[mode]||scenes[i];
  get('strong').textContent=title;get('p').textContent=copy;
  get('#step').textContent=tour?'0'+(i+1)+' / 06':'';
  if(mode===4)aim(0,0,17,132,.45,.48);
  else if(mode===1)aim(0,57,active?148:20,174,.13,active?1.05:.85);
  else if(onlyFrame)aim(0,0,65,295);
  else if(onlyTop)aim(0,0,153,280,.55,.92);
  else if(tour&&i===1)aim(0,0,50,310,.55,-.67);
  else if(tour&&i===2)aim(0,55,70,268,.21,.81);
  else if(tour&&i===4)aim(0,54,161,220,.38,1.04);
  else if(tour&&i===5)aim(0,-85,98,477,.91,.32);
  else if(tour&&i===3)aim(0,0,136,414);else aim(0,0,118,380)
 }
 if(tour&&playing&&i===0)aim(0,0,118,380,.6-.95*ramp(0,6),.44);
 if(tour&&playing&&i===1)aim(0,0,54,340,-.35+.9*ramp(0,6),-.76);
 for(let j=0;j<2;j++){
  const z=j?seat+thickness:floor,stop=stops[j],m=packs[j];
  stop.visible=mode===4?j===0:mode===1?j===active:both||tour&&(j?i===4:i>=2);
  let y=81,up=0;
  if(mode===1)y=Number(sliders[j].value)-98;
  if(tour&&i===(j?4:2)){
   y+=(j?10:-20)*(1-ramp(1.7,3.8));up=19*(ramp(.5,1.6)-ramp(4,5.3))
  }
  stop.position.set(0,mode===4?0:y,mode===4?0:z+up);
  m.visible=both;
  const pull=tour&&i===5&&j===0?1:0;
  m.position.set(0,81-212*pull*(ramp(1,2.65)-ramp(3.25,5)),z+7*pull*(ramp(.2,.95)-ramp(5.1,5.9)))
 }
 get('#time').value=t
}
function select(n){
 mode=n;key='';tabs.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===n)));
 get('#depth').style.display=n===1?'block':'none';get('#transport').style.display=n===0?'flex':'none';
 pause(n!==0||!playing);update()
}
tabs.forEach((b,j)=>b.onclick=()=>{if(!j){t=0;playing=true}select(j)});
sliders.forEach((s,j)=>{s.oninput=()=>{active=j;s.nextElementSibling.textContent=s.value+' mm';update()};s.onpointerdown=()=>{active=j;update()}});
get('#play').onclick=()=>pause(playing);
orbit.addEventListener('start',()=>pause(true));
get('#time').oninput=e=>{pause(true);t=+e.target.value;update()};
for(const [id,d] of [['#prev',-1],['#next',1]])get(id).onclick=()=>{pause(true);t=(Math.floor(t/6)+d+6)%6*6;update()};
select(0);
function paint(now){
 if(playing){t=(t+Math.min(.1,(now-last)/1000))%36;update()}
 last=now;renderer.render(scene,cam);requestAnimationFrame(paint)
}
requestAnimationFrame(paint)
