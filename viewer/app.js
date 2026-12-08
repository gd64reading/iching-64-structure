import {validateGraph,project,visible,dimensions,exactPosition} from './model.js';
const el=id=>document.getElementById(id);
let focus=34, model, render3D=()=>{}, reset3D=()=>{};
const describe=v=>`${v.name} · KW:${v.kw} · v:${v.value}`;
const choose=v=>{focus=v;el('focus').value=String(v);refresh();};
function refresh(){
  const node=model.nodes.get(focus), state=visible(model,focus,el('overview').checked,Number(el('dimension').value));
  el('selected').textContent=describe(node);el('bits').textContent=`Bottom to top: ${node.bits}`;
  el('neighbors').replaceChildren(...state.neighbors.map(n=>{
    const b=document.createElement('button');b.type='button';b.textContent=`L${n.line}: ${describe(model.nodes.get(n.value))}`;b.style.setProperty('--color','#'+dimensions[n.line-1].toString(16).padStart(6,'0'));b.onclick=()=>choose(n.value);return b;
  }));
  el('mode-note').textContent=el('overview').checked?'Global projection: rotation enabled; projected edges may overlap.':'Exact local star: fixed front view, zoom enabled; six distinct spokes.';
  el('status').textContent=`Showing ${state.vertices.length} vertices / ${state.edges.length} edges; focus v:${focus}. Exact graph: 64 / 192.`;
  render3D(state);
}
async function setup3D(){
  // Load dynamically so the exact, keyboard-accessible adjacency panel still works if WebGL or dependency loading fails.
  const THREE=await import('three'); const {OrbitControls}=await import('three/addons/controls/OrbitControls.js');
  const host=el('scene'), scene=new THREE.Scene();scene.background=new THREE.Color(0xeef2f7);
  const camera=new THREE.PerspectiveCamera(42,1,.1,100); const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,2));host.append(renderer.domElement);
  const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=false;controls.minDistance=8;controls.maxDistance=24;controls.enablePan=false;
  let lastOverview=null;
  reset3D=()=>{if(el('overview').checked) camera.position.set(7,6,8); else camera.position.set(0,0,10); controls.target.set(0,0,0);controls.update();};reset3D();
  const group=new THREE.Group();scene.add(group);const sphere=new THREE.SphereGeometry(.095,16,12), ray=new THREE.Raycaster(), pointer=new THREE.Vector2();let meshes=[];
  render3D=state=>{
    const overview=el('overview').checked;
    if(lastOverview!==overview){controls.enableRotate=overview;reset3D();lastOverview=overview;}
    const position=v=>overview?project(v):exactPosition(model,focus,v);
    for(const o of [...group.children]){group.remove(o);if(o.material.map)o.material.map.dispose();o.material.dispose();if(o.geometry&&o.geometry!==sphere)o.geometry.dispose();} meshes=[];
    for(const e of state.edges){const hot=e.a===focus||e.b===focus;const geo=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...position(e.a)),new THREE.Vector3(...position(e.b))]);group.add(new THREE.Line(geo,new THREE.LineBasicMaterial({color:dimensions[e.line-1],transparent:!hot,opacity:hot?1:.22})));}
    const adjacent=new Set(state.neighbors.map(n=>n.value));
    for(const v of state.vertices){const mesh=new THREE.Mesh(sphere,new THREE.MeshBasicMaterial({color:v===focus?0xf59e0b:adjacent.has(v)?0x0369a1:0x64748b}));mesh.position.set(...position(v));mesh.scale.setScalar(v===focus?1.7:1);mesh.userData.value=v;meshes.push(mesh);group.add(mesh);
      if(!overview){
        const n=state.neighbors.find(n=>n.value===v), record=model.nodes.get(v);
        const canvas=document.createElement('canvas');canvas.width=256;canvas.height=96;
        const ctx=canvas.getContext('2d');ctx.fillStyle='#ffffff';ctx.fillRect(0,0,256,96);ctx.fillStyle='#142438';ctx.textAlign='center';ctx.font='bold 26px sans-serif';
        ctx.fillText(`${v===focus?'Focus':`L${n.line}`} · KW:${record.kw}`,128,34);ctx.font='24px sans-serif';ctx.fillText(`v:${v}`,128,69);
        const texture=new THREE.CanvasTexture(canvas);const label=new THREE.Sprite(new THREE.SpriteMaterial({map:texture,depthTest:false}));
        label.position.set(...position(v));label.position.y-=.38;label.scale.set(1.05,.39,1);group.add(label);
      }
    }
  };
  let down=null;renderer.domElement.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY];});renderer.domElement.addEventListener('pointerup',e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5){down=null;return;}down=null;const box=renderer.domElement.getBoundingClientRect();pointer.set((e.clientX-box.left)/box.width*2-1,-(e.clientY-box.top)/box.height*2+1);ray.setFromCamera(pointer,camera);const hit=ray.intersectObjects(meshes)[0];if(hit)choose(hit.object.userData.value);});
  new ResizeObserver(()=>{const w=host.clientWidth,h=host.clientHeight;if(w&&h){camera.aspect=w/h;camera.fov=42; if(camera.aspect<1) camera.fov=2*Math.atan(Math.tan(21*Math.PI/180)/camera.aspect)*180/Math.PI;camera.updateProjectionMatrix();renderer.setSize(w,h,false);}}).observe(host);
  renderer.setAnimationLoop(()=>{controls.update();renderer.render(scene,camera);});
  el('reset').onclick=()=>reset3D();
}
try{
  const response=await fetch('../assets/graph.json');if(!response.ok)throw Error(`Graph HTTP ${response.status}`);const payload=await response.json();model=validateGraph(payload.result);
  for(const v of model.nodes.values()){const o=document.createElement('option');o.value=v.value;o.textContent=describe(v);el('focus').append(o);}
  for(let i=1;i<=6;i++){const o=document.createElement('option');o.value=i;o.textContent=`L${i}`;el('dimension').append(o);}
  el('focus').onchange=e=>choose(Number(e.target.value));el('dimension').onchange=refresh;el('overview').onchange=refresh;choose(focus);
  try{await setup3D();refresh();}catch(e){el('error').textContent=`3D unavailable: ${e.message}. Exact adjacency list remains available. Install the pinned dependency and use a WebGL-capable browser.`;}
}catch(e){el('error').textContent=`Graph unavailable: ${e.message}`;el('status').textContent='Not loaded';}
