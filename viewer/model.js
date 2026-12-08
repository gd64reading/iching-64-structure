// Pure presentation model. The Python-produced graph is the authority.
export const dimensions = [0xc2410c,0x0369a1,0x15803d,0x7e22ce,0xbe185d,0x854d0e];
export function validateGraph(graph) {
  const {vertices, edges} = graph;
  if (!Array.isArray(vertices) || vertices.length !== 64 || !Array.isArray(edges) || edges.length !== 192) throw Error('Expected 64 vertices and 192 edges');
  const nodes = new Map();
  for (const v of vertices) {
    if (!Number.isInteger(v.value) || v.value < 0 || v.value > 63 || nodes.has(v.value) || v.bits !== v.value.toString(2).padStart(6,'0') || typeof v.name !== 'string') throw Error('Invalid vertex');
    nodes.set(v.value, v);
  }
  const adjacency = new Map([...nodes.keys()].map(v=>[v,[]]));
  const keys = new Set();
  for (const e of edges) {
    if (!nodes.has(e.a) || !nodes.has(e.b) || e.a >= e.b || !Number.isInteger(e.line) || e.line < 1 || e.line > 6 || (e.a ^ e.b) !== (1 << (6-e.line))) throw Error('Invalid edge');
    const key = `${e.a}:${e.b}`;
    if (keys.has(key)) throw Error('Duplicate edge');
    keys.add(key); adjacency.get(e.a).push({value:e.b,line:e.line}); adjacency.get(e.b).push({value:e.a,line:e.line});
  }
  for (const list of adjacency.values()) {
    list.sort((a,b)=>a.line-b.line);
    if (list.length!==6 || new Set(list.map(e=>e.line)).size!==6) throw Error('Invalid degree');
  }
  return {nodes,edges,adjacency};
}
export function project(v) {
  if (!Number.isInteger(v)||v<0||v>63) throw Error('Invalid vertex');
  // Pair dimensions (1,4), (2,5), (3,6). Linear, injective on vertices;
  // NOT isometric, and projected edges may overlap or cross.
  return [((v>>5)&1)+2*((v>>2)&1)-1.5,((v>>4)&1)+2*((v>>1)&1)-1.5,((v>>3)&1)+2*(v&1)-1.5];
}
export function visible(model,focus,overview=false,dimension=0) {
  if (!model.nodes.has(focus) || !Number.isInteger(dimension)||dimension<0||dimension>6) throw Error('Invalid view state');
  const neighbors = model.adjacency.get(focus);
  const edges = model.edges.filter(e=>(overview||e.a===focus||e.b===focus)&&(!dimension||e.line===dimension));
  const vertices = overview ? [...model.nodes.keys()] : [focus,...neighbors.filter(n=>!dimension||n.line===dimension).map(n=>n.value)];
  return {vertices,edges,neighbors};
}

// Exact local layout is intentionally NOT a projection of the 6D cube.
// Fixed front view places each changed line on its own radial spoke.
export function exactPosition(model,focus,value) {
  if (!model.nodes.has(focus) || !model.nodes.has(value)) throw Error('Invalid vertex');
  if (value===focus) return [0,0,0];
  const neighbor=model.adjacency.get(focus).find(n=>n.value===value);
  if (!neighbor) throw Error('Not a direct neighbor');
  const t=(neighbor.line-1)*Math.PI/3;
  return [2.15*Math.sin(t),2.15*Math.cos(t),0];
}
