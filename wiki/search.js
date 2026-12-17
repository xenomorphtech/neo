/* Shared offline query engine. File IDs are repository-relative paths. */
(function (root) {
  'use strict';
  const collate = new Intl.Collator('en', {numeric: true, sensitivity: 'base'});
  const docs = new Set(['note', 'guide', 'report', 'plan']);
  const aliases = {proof:'lean', proofs:'lean', check:'script', checks:'script', notes:'note',
    study:'note', module:'lean', dataset:'data', questions:'question', branch:'topic', article:'note',
    doc:'document', documents:'document', formal:'lean', papers:'note'};
  const operators = new Set(['kind','type','in','topic','has','missing','path','tag','state','status',
    'from','to','is','symbol','cites']);
  const normalize = s => String(s ?? '').normalize('NFKD').replace(/\p{M}/gu, '')
    .replace(/([a-z])([A-Z])/g, '$1 $2').toLowerCase()
    .replace(/χ\s*(\^?2|squared?)/g, 'chi squared').replace(/non[- ]linear/g,'nonlinear')
    .replace(/[^a-z0-9\p{L}\p{N}]+/gu, ' ').trim();
  const words = s => normalize(s).replace(/\s+/g,' ');
  function parse(query) {
    const terms = [], excluded = [], filters = [];
    const tokens = String(query || '').match(/(?:[^\s"]+|"[^"]*"?)+/gu) || [];
    for (const raw of tokens) {
      const neg = raw.startsWith('-') && raw.length > 1;
      const text = (neg ? raw.slice(1) : raw).replaceAll('"','');
      const colon = text.indexOf(':');
      let key = text.slice(0, colon).toLowerCase();
      if (colon > 0 && operators.has(key) && text.slice(colon+1)) {
        const value = text.slice(colon + 1);
        key = ({type:'kind', topic:'in', status:'state'})[key] || key;
        const choices=value.split('|').filter(Boolean).map(s=>['symbol','tag'].includes(key)?s:s.toLowerCase());
        filters.push({key,value,neg,choices});
      } else {
        const term = words(text);
        if (term) (neg ? excluded : terms).push(term);
      }
    }
    return {terms, excluded, filters};
  }

  function create(data) {
    const graph = data.graph;
    const ids = new Map(graph.nodes.map(n => [n.id, n]));
    const kids = new Map(), outgoing = new Map(), incoming = new Map();
    function put(map, key, item) {
      if (!map.has(key)) map.set(key, []);
      map.get(key).push(item);
    }
    for (const n of ids.values()) if (n.parent) put(kids, n.parent, n);
    for (const edge of graph.edges) if (edge.type !== 'contains') {
      put(outgoing, edge.source, edge);
      put(incoming, edge.target, edge);
    }
    const get = id => ids.get(id);
    const children = id => kids.get(id) || [];
    const out = id => outgoing.get(id) || [];
    const into = id => incoming.get(id) || [];
    const ancestors = node => {
      const result = [];
      for (let cur=get(node?.parent); cur && cur.id !== '@all'; cur=get(cur.parent)) result.unshift(cur);
      return result;
    };
    const kindOrder = ['topic','guide','note','report','plan','question','lean','script','figure','reference','data','record'];
    const compare = (a,b) => kindOrder.indexOf(a.kind) - kindOrder.indexOf(b.kind) ||
      (a.order ?? 9999) - (b.order ?? 9999) || collate.compare(a.title,b.title) || collate.compare(a.id,b.id);
    for (const group of kids.values()) group.sort(compare);
    const active = n => n.kind !== 'root' && !(n.kind==='topic' && !data.coverage[n.id]?.files &&
      !Object.keys(data.coverage[n.id]?.questions || {}).length);
    const topics = id => children(id).filter(n => n.kind === 'topic' && active(n));
    const scopes=new Map(graph.nodes.map(n=>[n.id,new Set(ancestors(n).map(p=>p.id))]));
    const within = (n,id) => !id || id==='@all' || n.id===id || scopes.get(n.id)?.has(id);
    const all = Array.from(ids.values()).filter(active);
    const records = all.map(n => {
      const parents = ancestors(n);
      const tags = (n.tags || []).concat(...parents.map(p => p.tags || []));
      const page = data.pages[n.id];
      const sections = (page?.sections || []).map(([at,text])=>({at,text,normal:words(text)}));
      const symbols = (n.symbols || []).map(s=>({name:words(s.name), short:words(s.name.split('.').pop()),s}));
      const heads = (n.headings || []).map(h=>({name:words(h.title),h}));
      const title = words(n.title), id = words(n.id), label = words(n.label);
      const short = title.replace(/^\d+(?: \d+)? /,'');
      const summary = words([n.summary, n.scope].join(' '));
      const related = [n.kind, n.state, ...tags, ...parents.map(p=>p.title)].join(' ');
      const fields = [title, id, label, short, summary, words(related), ...heads.map(h=>h.name),
        ...symbols.map(s=>s.name), ...sections.map(s=>s.normal)];
      return {n, parents, title, label, short, id, summary, heads, sections, symbols,
        text:fields.join('\u0001'), tags:tags.map(words)};
    });

    function named(citation, name) {
      const full=citation.name.toLowerCase();
      return full===name || full.endsWith('.'+name);
    }
    function filter(r, key, test, saved) {
      const n = r.n, alias = aliases[test] || test;
      switch (key) {
        case 'kind':
          return alias==='document' ? docs.has(n.kind) : alias==='file' ? !!n.digest :
            alias==='theorem' ? n.theorems>0 : n.kind===alias;
        case 'in':
          return [n,...r.parents].some(p=>p.kind==='topic' &&
            (p.id.slice(1)===test.replace(/^@/,'') || words(p.title)===words(test)));
        case 'state': return n.state===test;
        case 'path': return !!n.digest && n.id.toLowerCase().includes(test.replace(/^\.\//,''));
        case 'tag': return r.tags.some(t=>t.includes(words(test)));
        case 'symbol': return r.symbols.some(e=>e.name.includes(words(test)));
        case 'cites': return !!n.citations?.some(c=>named(c,test));
        case 'from': return into(n.id).some(e=>e.source.toLowerCase()===test);
        case 'to': return out(n.id).some(e=>e.target.toLowerCase()===test);
        case 'has': case 'missing': {
          if (alias==='backlink') return (!!into(n.id).length) === (key==='has');
          if (alias==='symbol') return key==='has' ? !!n.citations?.length : n.kind==='note'&&!n.citations?.length;
          if (alias==='both' || alias==='either') {
            if(n.kind!=='note') return false;
            const l=!!n.evidence?.lean?.length, s=!!n.evidence?.script?.length;
            return (key==='has') === (alias==='both' ? l && s : l || s);
          }
          if (!['lean','script','data','record'].includes(alias)) return false;
          return (key==='has' ? docs.has(n.kind) && !!n.evidence?.[alias]?.length :
            n.kind==='note' && !n.evidence?.[alias]?.length);
        }
        case 'is':
          if (test==='saved') return !!saved?.has(n.id);
          if (test==='archive' || test==='archived') return n.branch==='@archive';
          if (test==='current') return n.branch!=='@archive';
          if (test==='unassigned') return n.branch==='@inbox' && n.kind!=='topic';
          if (test==='unfiled') return !!n.needsTopic;
          if (test==='unreferenced') return n.documented===false;
          return n.state===test;
      }
      return false;
    }

    function score(r, terms) {
      const phrase = terms.join(' ');
      let rank = ({topic:19,question:11,note:14,guide:10,lean:5,report:4})[r.n.kind] || 0;
      let at='', focus='', symbol=null;
      if (!terms.length) return {rank, at, focus, symbol};
      if ([r.title, r.short, r.label, r.id].includes(phrase)) rank += 280;
      else if ([r.title, r.short, r.label].some(v=>v.startsWith(phrase))) rank += 120;
      for (const term of terms) {
        if (r.title.includes(term) || r.label.includes(term)) rank+=50;
        if (r.id.includes(term)) rank+=25;
        if (r.summary.includes(term)) rank+=16;
        if (r.tags.includes(term)) rank+=9;
      }
      const relevance = (s, max) => s===phrase ? max : s.includes(phrase) ? max/2 :
        terms.reduce((a,b)=>a+(s.includes(b) ? 1 : 0),0)/terms.length * max/3;
      let best = 0;
      for (const {name, short, s} of r.symbols) {
        const value = Math.max(relevance(short,120),relevance(name,110)) +
          ((name===phrase || short===phrase) ? 330 : 0);
        if (value>best) {best=value; at='L'+s.line; focus=s.name; symbol=s;}
      }
      for (const {name,h} of r.heads) {
        const value = relevance(name, h.level === 1 ? 65 : 100);
        if(value>best){best=value;at=h.id;focus=h.title;}
      }
      rank+=best;
      let excerpt = '', weight = 0;
      for (const section of r.sections) {
        const value = relevance(section.normal, 60);
        if (value>weight) {
          weight=value; excerpt=section.text;
          if(!best || value > best) {at=section.at;focus='';}
        }
      }
      rank+=weight;
      if (r.n.branch==='@archive') rank-=8;
      return {rank, at, focus, symbol, excerpt};
    }

    function query(q, opts={}) {
      const {terms,excluded,filters} = parse(q);
      const wantedNames=filters.filter(f=>f.key==='symbol'&&!f.neg)
        .flatMap(f=>f.value.split('|').map(words)).filter(Boolean);
      const cites=filters.filter(f=>f.key==='cites'&&!f.neg).flatMap(f=>f.choices);
      const forced = opts.in==='@archive' || get(opts.in)?.branch==='@archive' ||
        filters.some(f=>!f.neg && f.choices.some(t=>
          (f.key==='in' && (get('@'+t.replace(/^@/,''))?.branch==='@archive' ||
            words(t)===words(get('@archive')?.title))) ||
          (f.key==='is' && ['archive','archived'].includes(t)) ||
          (['path','from','to'].includes(f.key) && /^(\.\/)?archive\//.test(t)))) ||
        /(^|\s)archive\//i.test(q);
      const matches = [];
      let archived=0;
      for (const r of records) {
        const n=r.n;
        if (!within(n,opts.in) || (opts.skip && n.id===opts.skip)) continue;
        if (opts.kind && !filter(r,'kind',opts.kind,opts.saved)) continue;
        if (opts.state && n.state!==opts.state) continue;
        if (opts.savedOnly && !opts.saved?.has(n.id)) continue;
        if (filters.some(f=>f.choices.some(t=>filter(r,f.key,t,opts.saved))===f.neg)) continue;
        if (terms.some(t=>!r.text.includes(t)) || excluded.some(t=>r.text.includes(t))) continue;
        if (n.branch==='@archive' && !opts.archive && !forced) {archived++;continue;}
        const hit={n,...score(r,terms)};
        if(cites.length){
          const ref=n.citations.find(c=>cites.some(name=>named(c,name)));
          if(ref){
            hit.at=ref.section;
            hit.focus=ref.name;
            hit.citation=ref;
          }
        }
        if(wantedNames.length){
          const exact=r.symbols.find(s=>wantedNames.includes(s.short)||wantedNames.includes(s.name));
          const symbol=exact || r.symbols.find(s=>wantedNames.some(k=>s.name.includes(k)));
          if(symbol){
            hit.symbol=symbol.s;
            hit.at='L'+symbol.s.line;
            hit.focus=symbol.s.name;
            if(exact)hit.rank+=330;
          }
        }
        matches.push(hit);
      }
      if(terms.length||wantedNames.length) matches.sort((a,b)=>b.rank-a.rank || compare(a.n,b.n));
      else matches.sort((a,b)=>compare(a.n,b.n));
      return {matches, archived, forced, terms, filters};
    }

    // Breadth first, ignoring tree membership. Retain edge orientation in the result.
    function trace(start, goal, opts={}) {
      if (!get(start) || !get(goal))return null;
      const queue=[start], previous=new Map([[start,null]]);
      const archive=get(start).branch==='@archive'||get(goal).branch==='@archive';
      for(let i=0;i<queue.length && !previous.has(goal);i++){
        const id=queue[i];
        for(const e of [...out(id),...into(id)]) {
          const next=e.target===id?e.source:e.target;
          if(previous.has(next) || (!archive && get(next).branch==='@archive'))continue;
          if(next!==goal && !opts.guides && get(next).kind==='guide')continue;
          if(opts.direct && (e.type==='related'||e.type==='source'))continue;
          previous.set(next,{via:e,from:id,to:next});
          queue.push(next);
        }
      }
      if(!previous.has(goal))return null;
      const result=[];
      for(let id=goal; id!==start; id=previous.get(id).from)result.unshift(previous.get(id));
      return result;
    }
    return {get, all, children, topics, ancestors, out, into, within, compare, query, trace};
  }

  function compareCoverage(before,after) {
    const prior = new Set(before.noteIds), next = new Set(after.noteIds);
    const differences = {
      added:after.noteIds.filter(k=>!prior.has(k)),
      removed:before.noteIds.filter(k=>!next.has(k)),
    };
    for(const type of ['lean','script','symbol']){
      if(!before.missing[type] || !after.missing[type])continue;
      const old = new Set(before.missing[type]), now = new Set(after.missing[type]);
      differences['gained_'+type]=before.noteIds.filter(k=>next.has(k)&&old.has(k)&&!now.has(k));
      differences['lost_'+type]=after.noteIds.filter(k=>prior.has(k)&&now.has(k)&&!old.has(k));
    }
    return differences;
  }
  function compareStates(before,after) {
    return Array.from(new Set([...Object.keys(before),...Object.keys(after)])).sort()
      .filter(id=>before[id]!==after[id])
      .map(id=>({id,before:before[id]||'new',after:after[id]||'removed'}));
  }
  const api = {create, parse, normalize:words, docs, compareCoverage, compareStates};
  if (typeof module==='object' && module.exports) {
    module.exports=api;
    if (require.main===module) {
      const text = require('node:fs').readFileSync(require('node:path').join(__dirname,'data.js'),'utf8');
      const data = JSON.parse(text.slice(text.indexOf('{'),text.lastIndexOf('}')+1));
      const args = process.argv.slice(2);
      const result = create(data).query(args.filter(v=>v!=='--archive').join(' '),{archive:args.includes('--archive')});
      console.log(result.matches.length+' matches, '+result.archived+' additional archived matches');
      for(const m of result.matches.slice(0,30)) console.log(m.n.id+(m.at?'#'+m.at:'')+'  '+(m.focus||m.n.title));
    }
  } else root.NeoSearch=api;
})(typeof window==='object'?window:null);
