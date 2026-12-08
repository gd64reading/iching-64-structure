import {test} from 'node:test';import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';import {validateGraph,project,visible} from './model.js';
const raw=JSON.parse(readFileSync(new URL('../assets/graph.json',import.meta.url))).result;
const m=validateGraph(raw);
test('all 64 selections and six filters have exactly the right neighbors',()=>{for(let v=0;v<64;v++){const s=visible(m,v);assert.equal(s.vertices.length,7);assert.equal(s.edges.length,6);assert.deepEqual(s.neighbors.map(n=>n.value),Array.from({length:6},(_,i)=>v^(32>>i)));for(let i=1;i<=6;i++){const f=visible(m,v,false,i);assert.deepEqual(f.vertices,[v,v^(1<<(6-i))]);assert.equal(f.edges.length,1);assert.equal(f.edges[0].line,i);}}});
test('overview is complete and each dimension has 32 edges',()=>{for(let v=0;v<64;v++){assert.equal(visible(m,v,true).vertices.length,64);assert.equal(visible(m,v,true).edges.length,192);for(let d=1;d<=6;d++)assert.equal(visible(m,v,true,d).edges.length,32);}});
test('projection is injective and valid on all 64 vertices',()=>{assert.equal(new Set([...m.nodes.keys()].map(v=>project(v).join(','))).size,64);assert.throws(()=>project(64));});
test('reject bad data and invalid view state',()=>{for(const fn of [g=>g.edges.pop(),g=>g.edges[0].line=7,g=>g.edges[1]=g.edges[0],g=>g.vertices[0].bits='111111']){const g=structuredClone(raw);fn(g);assert.throws(()=>validateGraph(g));}assert.throws(()=>visible(m,-1));assert.throws(()=>visible(m,0,false,7));});

test('exact local geometry: all 64 stars have six separate spokes',async()=>{
 const {exactPosition}=await import('./model.js');
 for(let focus=0;focus<64;focus++){
  const state=visible(m,focus), center=exactPosition(m,focus,focus);
  assert.deepEqual(center,[0,0,0]);
  const vectors=state.neighbors.map(n=>exactPosition(m,focus,n.value));
  for(const v of vectors){assert.ok(Math.abs(Math.hypot(...v)-2.15)<1e-10);assert.equal(v[2],0);}
  for(let i=0;i<6;i++)for(let j=i+1;j<6;j++){
   const cosine=vectors[i].reduce((s,x,k)=>s+x*vectors[j][k],0)/(2.15**2);
   assert.ok(cosine<=0.5+1e-10);
   assert.ok(Math.hypot(...vectors[i].map((x,k)=>x-vectors[j][k]))>=2.15-1e-10);
  }
  for(let d=1;d<=6;d++){
   const s=visible(m,focus,false,d);assert.deepEqual(exactPosition(m,focus,s.vertices[1]),vectors[d-1]);
  }
  assert.throws(()=>exactPosition(m,focus,focus^3));
 }
});
