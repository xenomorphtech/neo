'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const api = require('../search.js');

global.window = {};
require('../data.js');
const data = window.NEO_INDEX;
const db = api.create(data);
const graph = require('../index.json');
const snapshot = require('../coverage.json');
const rows = snapshot.topics;
const note = 'geometry/38-erased-records.md';
const proof = 'Neo/Geometry/ErasedRecords.lean';
const sources = graph.nodes.filter(n=>n.digest);
const ids = (q,opts)=>db.query(q,opts).matches.map(hit=>hit.n.id);

test('the offline bundle, graph and coverage report refer to the identical snapshot',()=>{
  assert.deepEqual(data.graph,graph);
  assert.equal(graph.revision,snapshot.revision);
  assert.deepEqual(data.coverage,rows);
  assert.equal(sources.length,rows['@all'].files);
  assert.equal(graph.issues.length,0);
  assert.match(graph.revision,/^[0-9a-f]{16}$/);
  for(const node of sources){
    const file = path.resolve(__dirname,'../..',node.id);
    assert.ok(fs.existsSync(file),node.id);
    if(node.catalogOnly || node.branch==='@archive')assert.ok(!data.pages[node.id],node.id);
    if(node.kind==='note' && !node.catalogOnly)assert.equal(typeof data.pages[node.id].html,'string');
    if(node.kind==='lean' && data.pages[node.id]?.code){
      const lines=data.pages[node.id].code.split('\n');
      for(const s of node.symbols)assert.ok(lines[s.line-1]?.includes(s.name.split('.').pop()),s.name);
    }
  }
});

test('one acyclic tree covers every record, all graph endpoints are real',()=>{
  const unique=new Set(graph.nodes.map(n=>n.id));
  assert.equal(unique.size,graph.nodes.length);
  const seen=new Set();
  for(const e of graph.edges){
    assert.ok(unique.has(e.source)&&unique.has(e.target));
    assert.notEqual(e.source,e.target);
    const key=JSON.stringify([e.source,e.type,e.target]);
    assert.ok(!seen.has(key),key);
    seen.add(key);
    if(e.type==='contains')assert.equal(db.get(e.target).parent,e.source);
    else {
      assert.ok(db.out(e.source).some(v=>v.type===e.type&&v.target===e.target));
      assert.ok(db.into(e.target).some(v=>v.type===e.type&&v.source===e.source));
    }
    if(e.section)assert.ok(db.get(e.source).headings.some(h=>h.id===e.section));
  }
  const queue=['@all'], visited=new Set();
  while(queue.length){
    const id=queue.shift();
    assert.ok(!visited.has(id),id);
    visited.add(id);
    queue.push(...db.children(id).map(n=>n.id));
  }
  assert.deepEqual(visited,unique);
  assert.equal(graph.edges.filter(e=>e.type==='contains').length,unique.size-1);
  for(const n of graph.nodes.filter(n=>n.kind==='question'))
    assert.ok(db.out(n.id).some(e=>e.type==='source'),n.id);
});

test('every coverage drill-down agrees with the search engine, including empty groups',()=>{
  for(const [id,row] of Object.entries(rows)){
    const opts={in:id,archive:true};
    assert.equal(ids('kind:file',opts).length,row.files,id);
    assert.equal(ids('kind:document',opts).length,row.documents,id);
    assert.deepEqual(ids('kind:note',opts).sort(),row.noteIds,id);
    assert.deepEqual(ids('is:unreferenced',opts).sort(),row.unreferenced,id);
    assert.deepEqual(ids('is:unfiled',opts).sort(),row.needsTopic,id);
    assert.equal(ids('kind:note has:both',opts).length,row.both,id);
    assert.equal(ids('missing:both',opts).length,row.notes-row.both,id);
    const neither=row.missing.lean.filter(i=>row.missing.script.includes(i));
    assert.deepEqual(ids('missing:either',opts).sort(),neither,id);
    for(const k of ['lean','script','symbol']){
      assert.deepEqual(ids('missing:'+k,opts).sort(),row.missing[k],id);
      assert.equal(ids('has:'+k+' kind:note',opts).length,row[k+'Linked'],id);
    }
    const questions=ids('kind:question',opts);
    assert.deepEqual(questions.sort(),Object.keys(row.questionStates).sort(),id);
    for(const [state,count] of Object.entries(row.questions))
      assert.equal(ids('state:'+state,opts).length,count,id);
    for(const [kind,count] of Object.entries(row.byKind))
      assert.equal(ids('kind:'+kind,opts).length,count,id);
  }
});

test('queries combine terms, path, unions, negation, quoted phrases and inherited tags',()=>{
  assert.equal(api.normalize('Non-linear χ²'),api.normalize('nonlinear chi squared'));
  assert.deepEqual(api.parse('kind:lean "affine span" -basis').terms,['affine span']);
  assert.deepEqual(api.parse('kind:lean "affine span" -basis').excluded,['basis']);
  assert.ok(ids('in:geometry kind:note "affine span"').includes(note));
  assert.equal(ids('in:geometry kind:note -in:erasure').length,rows['@geometry'].notes-rows['@erasure'].notes);
  assert.ok(ids('tag:"missing labels" kind:note').includes(note));
  assert.ok(ids('tag:"Boolean cube" kind:note').includes(note));
  assert.deepEqual(ids('kind:file path:./'+proof),[proof]);
  assert.equal(ids('in:geometry kind:lean|script').length,
    rows['@geometry'].byKind.lean+rows['@geometry'].byKind.script);
  assert.ok(!ids('kind:script|lean -kind:lean').includes(proof));
  assert.deepEqual(ids('is:saved'),[]);
  assert.deepEqual(ids('is:saved',{saved:new Set([note])}),[note]);
  assert.deepEqual(ids('impossible_word_abcdefgh123456789'),[]);
  assert.equal(ids('is:unassigned').length,rows['@inbox'].files);
});

test('Lean symbols outrank prose mentions and open the exact source line',()=>{
  const [top,...others]=db.query('random_erasure_score').matches;
  assert.equal(top.n.id,proof);
  assert.ok(others.some(hit=>hit.n.id===note));
  assert.ok(top.focus.endsWith('.random_erasure_score'));
  assert.equal(top.at,'L'+top.symbol.line);
  for(const q of ['symbol:random_erasure_score','symbol:minimum_distance','symbol:random_erasure_score|minimum_distance']){
    const hit=db.query(q).matches[0];
    assert.match(hit.at,/^L\d+$/);
    assert.ok(hit.symbol.name.endsWith('minimum_distance')||hit.symbol.name.endsWith('random_erasure_score'));
  }
});

test('citations resolve in both directions and point into the referenced module',()=>{
  const search=db.query('cites:random_erasure_score').matches;
  assert.ok(search.some(m=>m.n.id===note&&m.at==='evidence'&&m.citation.target===proof));
  for(const source of sources){
    for(const cite of source.citations||[]){
      assert.ok(source.evidence.lean.includes(cite.target));
      const symbol=db.get(cite.target).symbols.find(s=>s.line===cite.line);
      assert.equal(symbol.name,cite.name);
      assert.ok(symbol.citedBy.includes(source.id));
      assert.ok(ids('cites:'+cite.name).includes(source.id));
    }
  }
});

test('archive opt-in works from the archive view, text queries and filters',()=>{
  const plain=db.query('kind:file');
  assert.equal(plain.matches.length,rows['@all'].files-rows['@archive'].files);
  assert.equal(plain.archived,rows['@archive'].files);
  assert.equal(ids('kind:file',{archive:true}).length,rows['@all'].files);
  for(const f of ['in:archive','in:@archive','is:archive','path:archive/','in:"Session archive"'])
    assert.equal(ids(f+' kind:file').length,rows['@archive'].files,f);
  assert.ok(!ids('kind:file -in:archive',{archive:true}).some(id=>id.startsWith('archive/')));
});

test('typed links and shortest paths ignore the taxonomy',()=>{
  assert.ok(ids('from:'+note).includes(proof));
  assert.ok(ids('to:'+proof).includes(note));
  assert.deepEqual(db.trace(note,note),[]);
  assert.equal(db.trace(note,'missing.md'),null);
  assert.equal(db.trace(note,'@geometry'),null);
  const steps=db.trace(note,'FINITE_SPECTRUM.md');
  assert.ok(steps && steps.length<=3);
  assert.equal(steps[0].from,note);
  assert.equal(steps.at(-1).to,'FINITE_SPECTRUM.md');
  for(const [i,e] of steps.entries()){
    assert.notEqual(e.via.type,'contains');
    if(i>0)assert.equal(steps[i-1].to,e.from);
    assert.deepEqual(new Set([e.from,e.to]),new Set([e.via.source,e.via.target]));
  }
  const direct=db.trace(note,'FINITE_SPECTRUM.md',{direct:true});
  if(direct)assert.ok(direct.every(e=>!['source','related'].includes(e.via.type)));
  assert.equal(db.trace(proof,note)[0].via.source,note);
});

test('deltas separate evidence changes from added and removed notes',()=>{
  const before={noteIds:['a','b','c'],missing:{lean:['a','c'],script:['b']}};
  const after={noteIds:['a','b','d'],missing:{lean:['b'],script:['a','d']}};
  assert.deepEqual(api.compareCoverage(before,after),{
    added:['d'],removed:['c'],gained_lean:['a'],lost_lean:['b'],gained_script:['b'],lost_script:['a']});
  assert.deepEqual(api.compareStates({'?a':'open','?b':'proposed'},{'?a':'answered','?c':'active'}),[
    {id:'?a',before:'open',after:'answered'},{id:'?b',before:'proposed',after:'removed'},
    {id:'?c',before:'new',after:'active'}]);
});

test('the terminal query tool uses the same index from another working directory',()=>{
  const result=execFileSync(process.execPath,[path.resolve(__dirname,'../search.js'),'random_erasure_score'],
    {cwd:__dirname,encoding:'utf8'});
  assert.ok(result.split('\n')[1].startsWith(proof+'#L'));
});
