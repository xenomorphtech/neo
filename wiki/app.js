/* Neo Research. Browser history and the URL are the state of the current view. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const main=$('main'), sidebar=$('sidebar'), nav=$('navigation'), search=$('query');
  const data=window.NEO_INDEX;
  if(!data || !window.NeoSearch || !window.NeoMap) {
    main.textContent='The local index is missing. Run python3 wiki/build.py from the project root and reload.';
    return;
  }
  const db=NeoSearch.create(data), rows=data.coverage, {get,topics,children,ancestors}=db;
  const escape=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;')
    .replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
  const fmt = x=>Number(x||0).toLocaleString('en-US');
  const plural=(n,name)=>fmt(n)+' '+name+(n===1?'':'s');
  const shorten=(s,n=100)=>s.length<=n ? s : s.slice(0,n).replace(/\s+\S*$/,'')+'…';
  const pathIcons={
    search:'M17 17l4 4M19 11a8 8 0 1 1-16 0 8 8 0 0 1 16 0',
    map:'M7 5h10M6 8l5 8M18 8l-5 8M8 6a3 3 0 1 1-6 0 3 3 0 1 1 6 0M22 6a3 3 0 1 1-6 0 3 3 0 0 1 6 0M15 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
    tree:'M5 3v15h5M5 7h5M10 4h11v6H10zM10 15h11v6H10z',
    books:'M4 4v16M9 4v16M14 5l5-1 3 15-5 1z',
    folder:'M3 6a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zM3 10h18',
    grid:'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
    coverage:'M3 4h18v16H3zM3 9h18M3 14h18M10 4v16M15.5 9v11',
    save:'M6 4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v17l-6-4-6 4z',
    help:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M9 9a3 3 0 1 1 5 2.25c-1.6 1.1-2 1.5-2 3M12 17h.01',
    question:'M21 11a9 9 0 0 1-9 9H4l1.4-3.5A9 9 0 1 1 21 11M9.5 9a2.6 2.6 0 1 1 4.4 1.9Q12 12 12 13.5M12 16h.01',
    info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M11 11h1v5h1M12 7.5h.01',
    archive:'M3 3h18v5H3zM5 8v12h14V8M10 12h4',
    close:'M6 6l12 12M6 18 18 6', menu:'M3 6h18M3 12h18M3 18h18',
    moon:'M20.5 14A9 9 0 0 1 10 3.5 9.2 9.2 0 1 0 20.5 14Z',
    sun:'M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1 1M18 18l1 1M5 19l1-1M18 6l1-1',
    right:'M9 6l6 6-6 6', down:'M6 9l6 6 6-6', left:'M15 6l-6 6 6 6',
    arrow:'M4 12h16M14 6l6 6-6 6', back:'M20 12H4M10 6l-6 6 6 6',
    exit:'M8 5H4v15h15v-4M13 4h7v7M20 4 10 14',
    expand:'M3 9V3h6M15 3h6v6M3 15v6h6M15 21h6v-6',
    minimize:'M3 9h6V3M15 3v6h6M3 15h6v6M15 21v-6h6',
    plus:'M5 12h14M12 5v14', minus:'M5 12h14',
    doc:'M5 3h9l5 5v13H5zM14 3v6h5M8 13h8M8 17h6',
    code:'M8 6l-6 6 6 6M16 6l6 6-6 6M14 4l-4 16',
    proof:'M6 5c3-4 5 1 6 6s3 11 7 8M3 20l7-14',
    data:'M4 6a8 3 0 1 1 16 0 8 3 0 1 1-16 0M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0',
    chart:'M4 4v16h16M8 14l4-4 3 3 5-6',
    copy:'M8 8h12v13H8zM4 16V3h11',
    link:'M10 14l4-4M14 15l-3 3a4.25 4.25 0 1 1-6-6l3-3M10 9l3-3a4.25 4.25 0 1 1 6 6l-3 3',
    check:'M4 12l5 5L20 6', list:'M4 5h.1M4 12h.1M4 19h.1M9 5h11M9 12h11M9 19h11',
    filter:'M4 6h6M14 6h6M4 12h11M19 12h1M4 18h2M10 18h10M10 4v4M15 10v4M6 16v4',
    download:'M12 3v12M7 10l5 5 5-5M4 16v5h16v-5',
    layers:'M3 7l9-4 9 4-9 4zM3 12l9 4 9-4M3 17l9 4 9-4'
  };
  const icon=(name,size=18)=>`<svg width="${size}" height="${size}" viewBox="0 0 24 24" class="icon icon-${name}" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="${pathIcons[name]||pathIcons.doc}"/></svg>`;
  document.querySelectorAll('[data-icon]').forEach(e=>e.innerHTML=icon(e.dataset.icon));
  const kindNames={note:'Study note',guide:'Guide',lean:'Lean',script:'Script',data:'Data',record:'Record',
    topic:'Topic',figure:'Figure',question:'Question',reference:'Reference',plan:'Plan',report:'Report'};
  const kindIcon=n=>icon(({lean:'proof',script:'code',topic:'folder',question:'question',guide:'books',
    data:'data',figure:'chart',reference:'books',record:'list'})[n.kind]||'doc');
  const colors={'@geometry':'teal','@theory':'blue','@fourier':'orange','@features':'violet','@studies':'red',
    '@prism':'cyan','@archive':'gray','@inbox':'gold'};
  const palette=['teal','blue','orange','violet','red','gold','cyan','indigo','gray'];
  const tone=(id,i)=>'var(--'+(typeof i==='number' ? palette[i%palette.length] :
    colors[get(id)?.branch]||colors[id]||'gray')+')';
  const dot=(id,i)=>`<i class="dot" style="--tone:${tone(id,i)}"></i>`;
  const counts=rows['@all'], archived=rows['@archive'];
  const activeFiles=counts.files-archived.files;
  const top=()=>topics('@all').filter(n=>n.id!=='@archive');
  const rawPath=path=>'../'+path.split('/').map(encodeURIComponent).join('/');
  const href=(view,params={})=>{
    const q=new URLSearchParams(Object.entries(params).filter(([,v])=>v!==undefined && v!==null && v!=='' && v!==false));
    return '#/'+view+(q.size?'?'+q.toString().replaceAll('%2F','/'):'');
  };
  const read=(n,at='',q='')=>n.kind==='topic'?href('tree',{id:n.id}):href('read',{id:n.id,at,q});
  const find=(q,more)=>href('search',{q,...more});
  const listFor=(id,kind='',q='')=>find(q,{in:id,kind});
  const storage={
    get(key,fallback){try{return JSON.parse(localStorage.getItem('neo/'+key)??'null')??fallback;}catch{return fallback;}},
    set(key,value){try{localStorage.setItem('neo/'+key,JSON.stringify(value));return true;}catch{return false;}}
  };
  function localIds(key){
    const list=storage.get(key,[]);
    return new Set(Array.isArray(list)?list.filter(id=>get(id)):[]);
  }
  const saved=localIds('saved'), opened=localIds('opened');
  let view='',params={},drawing=null,toastTimer, inputTimer,returnHash='#/map',readerSpy=null;
  function notify(msg) {
    clearTimeout(toastTimer); $('notice').textContent=msg;$('notice').classList.add('show');
    toastTimer=setTimeout(()=>$('notice').classList.remove('show'),2400);
  }
  function saveButton(n,withText=false){
    const state=saved.has(n.id);
    return `<button class="${withText?'btn small':'icon-btn'} favorite" data-save="${escape(n.id)}" aria-pressed="${state}" aria-label="${state?'Remove saved item':'Save for later'}" title="${state?'Remove saved item':'Save for later'}">${icon('save',17)}${withText?' <span>'+(state?'Saved':'Save')+'</span>':''}</button>`;
  }
  function sourceButton(n){
    return n.digest ? `<a class="btn small" href="${escape(rawPath(n.id))}" target="_blank" rel="noopener noreferrer">Source ${icon('exit',15)}</a>` : '';
  }
  function shareButton(){
    return `<button class="icon-btn" data-share aria-label="Copy link" title="Copy link">${icon('link')}</button>`;
  }
  function breadcrumbs(entries) {
    return `<nav class="crumbs" aria-label="Breadcrumb">${entries.map(([label,to])=>to ? `<a href="${escape(to)}">${escape(label)}</a>` : `<span>${escape(label)}</span>`).join(icon('right',14))}</nav>`;
  }
  function crumbPath(n){
    return [['Research map','#/map'],...ancestors(n).map(t=>[t.title,read(t)])];
  }
  function questionBadge(n){
    return `<span class="status ${n.state}">${escape(n.state.charAt(0).toUpperCase()+n.state.slice(1))}</span>`;
  }
  function navLink(id,title,key,value,url=href(id)){
    return `<a class="side-link" href="${escape(url)}" ${view===id?'aria-current="page"':''}>${icon(key)}${title}${value!=null?`<span class="counter">${fmt(value)}</span>`:''}</a>`;
  }
  function renderNavigation(){
    const here=get(params.id||params.in||params.root);
    const activeBranch=here?.branch;
    const scrollTop=nav.scrollTop;
    const entry=n=>{
      const sub=topics(n.id);
      const shown=opened.has(n.id);
      return `<div class="side-topic"><div class="side-item ${activeBranch===n.id?'current':''}">
        <a href="${read(n)}" ${here===n?'aria-current="page"':''}>${dot(n.id)}<span>${escape(n.title)}</span></a>
        ${sub.length?`<button type="button" data-toggle-topic="${n.id}" aria-label="Toggle ${escape(n.title)}" aria-expanded="${shown}">${icon(shown?'down':'right',15)}</button>`:''}
        </div>${shown?`<div class="side-children">${sub.map(t=>`<a href="${read(t)}" ${(here && db.within(here,t.id))?'aria-current="page"':''}>${escape(t.title)}</a>`).join('')}</div>`:''}</div>`;
    };
    nav.innerHTML=`<nav class="main-nav" aria-label="Views">
      ${navLink('map','Research map','map')}
      ${navLink('tree','Topic tree','tree')}
      ${navLink('search','All sources','books',activeFiles)}
      ${navLink('coverage','Coverage','coverage')}
      ${navLink('questions','Questions','question',counts.questions.open)}
      ${navLink('saved','Saved','save',saved.size)}
      </nav>
      <nav aria-label="Directions"><h2 class="nav-heading">Directions</h2>
      ${top().map(entry).join('')}</nav>
      <nav class="archive-nav" aria-label="Historical material">
      ${navLink('archive','Session archive','archive',archived.files)}
      </nav>`;
    nav.scrollTop=scrollTop;
    $('revision').textContent='Index '+data.graph.revision.slice(0,8);
    const about=$('about-link');
    if(view==='about') about.setAttribute('aria-current','page'); else about.removeAttribute('aria-current');
  }
  function openMenu(open){
    document.body.classList.toggle('show-menu',open);
    $('backdrop').hidden=!open;
    $('open-nav').setAttribute('aria-expanded',String(open));
    $('workspace').inert=open;
    if(open)$('close-nav').focus();
  }
  function setTheme(dark) {
    document.documentElement.dataset.theme=dark?'dark':'light';
    $('theme').innerHTML=icon(dark?'sun':'moon');
    $('theme').setAttribute('aria-label',dark?'Use light theme':'Use dark theme');
  }
  setTheme(storage.get('dark',matchMedia('(prefers-color-scheme:dark)').matches));
  $('theme').onclick=()=>{
    const dark=document.documentElement.dataset.theme!=='dark';
    setTheme(dark);storage.set('dark',dark);
  };
  $('open-nav').onclick=()=>openMenu(true);
  $('close-nav').onclick=$('backdrop').onclick=()=>{openMenu(false);$('open-nav').focus();};
  matchMedia('(min-width: 921px)').onchange=e=>{if(e.matches)openMenu(false);};

  function switches(root,where){
    const scope=root && root.id!=='@all' ? root.id : '';
    const networkId=scope && topics(scope).length ? scope : (root?.branch==='@archive'?'':root?.parent);
    return `<nav class="switch" aria-label="View type">
      <a href="${href('map',{root:networkId==='@all'?'':networkId,focus:networkId===scope?'':scope})}" ${where==='map'?'aria-current="page"':''}>${icon('map',16)} Map</a>
      <a href="${href('tree',{id:scope})}" ${where==='tree'?'aria-current="page"':''}>${icon('tree',16)} Tree</a>
    </nav>`;
  }
  function lead(title,meta,actions=''){
    document.title=title+' · Neo Research';
    return `<div class="lead"><div><h1>${escape(title)}</h1>${meta?`<p class="muted">${meta}</p>`:''}</div>${actions}</div>`;
  }
  function readings(n) {
    return children(n.id).filter(f=>NeoSearch.docs.has(f.kind));
  }
  function mini(n,desc='',where='') {
    return `<a class="mini" href="${escape(where||read(n))}">
      <span class="mini-icon" style="--tone:${tone(n.id)}">${kindIcon(n)}</span>
      <span><span class="mini-title">${escape(n.label||n.title)}</span>${desc?`<small>${escape(desc)}</small>`:''}</span>
      ${icon('right',15)}</a>`;
  }
  function inspect(n,groups,root){
    const isTopic=n.kind==='topic', v=rows[n.id], sub=topics(n.id);
    const i = root==='@all' ? undefined : groups.findIndex(g=>db.within(n,g.id));
    const color=tone(n.id,i<0?undefined:i);
    const foot=`<a class="btn primary wide" href="${read(n)}">${isTopic?(sub.length?'Browse direction':'Explore topic'):'Open '+kindNames[n.kind].toLowerCase()} ${icon('arrow',16)}</a>`;
    const rels=[...new Set([...db.out(n.id).map(e=>e.target),...db.into(n.id).map(e=>e.source)])].map(get);
    const related=rels.filter(f=>f.branch!=='@archive').sort(db.compare);
    const quick=isTopic ? (sub.length?sub:readings(n)):related;
    const entry=get(n.entry);
    const counts=isTopic ? [
      [v.documents,'Documents',listFor(n.id,'document')],
      [v.byKind.lean,'Lean files',listFor(n.id,'lean')],
      [v.byKind.script,'Scripts',listFor(n.id,'script')]
    ] : [];
    if(isTopic && !counts[1][0])counts[1]=[v.files,'Sources',listFor(n.id,'file')];
    const topLabel=isTopic ? (sub.length?'Direction':'Topic') : kindNames[n.kind];
    const blurb=n.summary || entry?.summary || (isTopic?
      plural(v.files,'source')+' in '+get(n.branch).title+'.':n.id);
    return `<div class="inspector" style="--tone:${color}">
      <div class="eyebrow">${dot(n.id,i<0?undefined:i)}${escape(topLabel)}<span class="spacer"></span>${saveButton(n)}</div>
      <h2>${escape(shorten(n.title,90))}</h2>
      <p class="muted">${escape(shorten(blurb,158))}</p>
      ${isTopic?`<div class="inspector-numbers">${counts.map(([num,label,link])=>`<a href="${escape(link)}"><b>${fmt(num)}</b><small>${label}</small></a>`).join('')}</div>`:
      `<div class="micro-links"><a href="${href('links',{id:n.id})}">${icon('map',15)} ${plural(rels.length,'connection')}</a></div>`}
      ${foot}
      ${quick.length?`<h3 class="eyebrow">${isTopic?(sub.length?'Topics':'Start here'):'Connected sources'}</h3>
        <div class="paths">${quick.slice(0,4).map(t=>`<a href="${read(t)}"><span>${escape(t.label||t.title)}</span>${icon('right',15)}</a>`).join('')}</div>`:''}
      ${isTopic && sub.length ? `<a class="more-link" href="${href('map',{root:n.id})}">${icon('map',15)} Map ${sub.length} topics</a>`:''}
      </div>`;
  }
  function questionLink(q) {
    return `<a class="question-link" href="${read(q)}"><span class="direction-tag">${dot(q.id)}${escape(get(q.branch).title)}</span>
      <strong>${escape(q.title)}</strong><span class="row-foot">${questionBadge(q)}${icon('arrow',18)}</span></a>`;
  }
  function mapView(){
    let root=get(params.root);
    if(!root || root.kind!=='topic' || root.branch==='@archive' || !topics(root.id).length)root=get('@all');
    const overview=root.id==='@all';
    const groups=overview?top().filter(t=>t.id!=='@inbox'):topics(root.id);
    if(!groups.length) {main.innerHTML=blank('No topics to map','Add sources and rebuild the index.');return;}
    const selected=get(params.focus);
    const initial=selected && (selected.digest||selected.kind==='topic') && groups.some(g=>db.within(selected,g.id))
      ? selected:groups[0];
    const title=overview?'Research map':root.title;
    const visible=new Set(db.all.filter(n=>n.digest && groups.some(g=>db.within(n,g.id))).map(n=>n.id));
    const links=data.graph.edges.filter(e=>visible.has(e.source)&&visible.has(e.target)).length;
    const info=fmt(visible.size)+' mapped sources <b>·</b> '+fmt(links)+' links <b>·</b> '+
      plural(groups.length,overview?'direction':'topic');
    const pool=db.all.filter(n=>n.kind==='question' && db.within(n,root.id) && n.state!=='answered' && n.state!=='deferred');
    const picks=[];
    for(const q of pool) if(!picks.some(p=>p.branch===q.branch))picks.push(q);
    for(const q of pool) if(!picks.includes(q))picks.push(q);
    main.innerHTML=`${overview?'':breadcrumbs([...crumbPath(root),[root.title]])}
      ${lead(title,info,switches(root,'map'))}
      <div class="map-shell" id="graph">
        <section class="map-field" aria-label="Network of research sources">
          <div class="map-canvas"></div>
          <div class="map-tip" hidden></div>
          <button data-expand class="map-expand icon-btn" aria-label="Enlarge map" aria-pressed="false">${icon('expand',16)}</button>
          <div class="map-legend">${icon('info',15)} <span>Each dot is a source</span></div>
          <div class="zoom">
            <button data-zoom="minus" aria-label="Zoom out">${icon('minus',16)}</button>
            <button data-zoom="fit" aria-label="Fit map" title="Fit map">100%</button>
            <button data-zoom="plus" aria-label="Zoom in">${icon('plus',16)}</button>
          </div>
        </section>
        <aside id="inspect" aria-label="Selected research" aria-live="polite">${inspect(initial,groups,root.id)}</aside>
      </div>
      ${picks.length?`<div class="subhead"><h2>Questions to explore</h2><a class="more-link" href="${href('questions',{in:overview?'':root.id})}">View all ${icon('arrow',16)}</a></div>
        <div class="question-grid">${picks.slice(0,3).map(questionLink).join('')}</div>`:''}`;
    const choose=id=>{
      const selected=get(id);
      params.focus=id;
      history.replaceState(null,'',href('map',params));
      $('inspect').innerHTML=inspect(selected,groups,root.id);
      $('inspect').scrollTop=0;
      if(window.innerWidth<690 && selected.kind==='topic')$('inspect').scrollIntoView({block:'nearest'});
    };
    drawing=NeoMap.mount($('graph'),{db,data,groups,selected:initial.id,choose,icon,escape,root:root.id,tone});
  }
  function blank(title,msg,extra=''){
    return `<div class="blank">${icon('search',26)}<h2>${escape(title)}</h2><p>${escape(msg)}</p>${extra}</div>`;
  }

  function parseLocation(){
    const [page,query='']=location.hash.replace(/^#\/?/,'').split('?');
    view=page||'map'; params=Object.fromEntries(new URLSearchParams(query));
  }
  function setSearchBox(){
    const q=(view==='search'||view==='read') ? params.q||'' : '';
    if(search.value!==q)search.value=q;
    $('clear-search').hidden=!q;
    $('search-hotkey').hidden=!!q;
  }
  function render(){
    drawing?.destroy();drawing=null;
    readerSpy?.disconnect();readerSpy=null;
    clearTimeout(inputTimer);
    parseLocation();openMenu(false);setSearchBox();renderNavigation();
    main.className='view-'+(view.match(/^[a-z]+$/)?view:'unknown');
    window.scrollTo(0,0);
    switch(view){
      case 'map':mapView();break;
      case 'tree':treeView();break;
      case 'search':resultsView();break;
      case 'saved':resultsView(true);break;
      case 'archive':treeView(true);break;
      case 'coverage':coverageView();break;
      case 'questions':questionsView();break;
      case 'read':readerView();break;
      case 'links':linksView();break;
      case 'about':aboutView();break;
      default:main.innerHTML=notFound();
    }
  }
  function notFound(){
    return blank('This item is outside the index','It may have moved since this link was saved.',
      '<a class="btn" href="#/map">Research map</a>');
  }
  function go(url,replace=false){
    if(location.hash!==url)history[replace?'replaceState':'pushState'](null,'',url);
    render();
  }
  function runSearch(){
    const q=search.value;
    if(view!=='search')returnHash=location.hash||'#/map';
    const opts=view==='search'?{...params}:view==='archive'?{archive:1}:{};
    delete opts.page;
    if(!q && view!=='search'){
      if(view==='read' && params.q){
        delete params.q;
        history.replaceState(null,'',href(view,params));
        for(const el of main.querySelectorAll('#article mark'))el.replaceWith(el.textContent);
      }
      setSearchBox();
      return;
    }
    go(href('search',{...opts,q}),view==='search');
  }
  search.addEventListener('input',()=>{
    clearTimeout(inputTimer);
    inputTimer=setTimeout(runSearch,125);
  });
  search.addEventListener('keydown',e=>{
    if(e.key==='Enter'){
      e.preventDefault();clearTimeout(inputTimer);runSearch();
      const first=main.querySelector('.result-main');
      if(first)first.focus();
    }
    if(e.key==='Escape'){
      e.preventDefault();e.stopPropagation();clearTimeout(inputTimer);search.blur();
      if(view==='search')go(returnHash,true);else setSearchBox();
    }
  });
  $('clear-search').onclick=()=>{clearTimeout(inputTimer);search.value='';runSearch();search.focus();};
  document.querySelector('.skip').onclick=e=>{e.preventDefault();main.focus();};
  $('guide').onclick=()=>help();
  document.addEventListener('keydown',e=>{
    if($('help').open)return;
    if(e.key==='Escape'){
      if(document.querySelector('.map-shell.expanded')) main.querySelector('[data-expand]').click();
      else if(document.body.classList.contains('show-menu'))$('close-nav').click();
    }
    if(e.target.closest('input,textarea,select,[contenteditable]'))return;
    if(e.key==='/' || ((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k')){
      e.preventDefault();openMenu(false);search.focus();search.select();
    }
    if(e.key==='?'&&!e.ctrlKey&&!e.metaKey)help();
  });
  document.addEventListener('click',async event=>{
    const e=event.target.closest('button,a');
    if(!e)return;
    if(e.closest('dialog') && e.matches('a'))$('help').close();
    if(e.matches('[data-toggle-topic]')){
      const id=e.dataset.toggleTopic;
      if(opened.has(id))opened.delete(id);else opened.add(id);
      storage.set('opened',Array.from(opened));renderNavigation();
      nav.querySelector('[data-toggle-topic="'+id+'"]')?.focus({preventScroll:true});
    }
    if(e.matches('[data-save]')){
      const id=e.dataset.save;
      if(saved.has(id))saved.delete(id);else saved.add(id);
      const ok=storage.set('saved',Array.from(saved));
      if(view==='saved' || (view==='search' && params.q?.includes('is:saved')))render();
      else{
        renderNavigation();
        document.querySelectorAll('[data-save]').forEach(b=>{
          if(b.dataset.save===id){
            b.setAttribute('aria-pressed',String(saved.has(id)));
            b.title=saved.has(id)?'Remove saved item':'Save for later';
            b.setAttribute('aria-label',b.title);
            if(b.querySelector('span'))b.querySelector('span').textContent=saved.has(id)?'Saved':'Save';
          }
        });
      }
      notify((saved.has(id)?'Saved':'Removed from saved')+(ok?'':' for this session'));
    }
    if(e.matches('[data-share]')){
      const url=e.dataset.share||location.href;
      try {await navigator.clipboard.writeText(url);notify('Link copied');}
      catch {window.prompt('Copy link',url);}
    }
    if(e.matches('a') && e.getAttribute('href')===location.hash && !event.ctrlKey && !event.metaKey){
      event.preventDefault();openMenu(false);render();
    }
  });
  window.addEventListener('hashchange',render);

  function treeFile(n){
    return `<div class="tree-file">
      <a href="${read(n)}">${kindIcon(n)}<span>${escape(n.title)}</span></a>
      ${n.evidence?evidence(n):''}${n.state?questionBadge(n):''}${saveButton(n)}</div>`;
  }
  function evidence(n) {
    if(!n.evidence)return '';
    return ['lean','script'].map(k=>{
      const num=n.evidence[k]?.length;
      if(!num)return '';
      return `<a class="chip" href="${href('links',{id:n.id,kind:k})}" title="See ${num} linked ${k==='lean'?'Lean files':'scripts'}">${k==='lean'?'Lean':'Scripts'} ${num}</a>`;
    }).join('');
  }
  function treeBody(topic,full){
    const items=children(topic.id).filter(n=>n.kind!=='topic');
    const groups=topics(topic.id).filter(t=>t.id!=='@archive');
    const guides=items.filter(n=>n.kind==='guide');
    const docs=items.filter(n=>n.kind!=='guide' && NeoSearch.docs.has(n.kind));
    const rest=items.filter(n=>!NeoSearch.docs.has(n.kind));
    const more=[];
    for(const kind of ['question','lean','script','data','figure','record','reference']){
      const files=rest.filter(n=>n.kind===kind);
      if(!files.length)continue;
      const label=({lean:'Lean modules',question:'Questions',script:'Scripts',data:'Data files',
        figure:'Figures & examples',record:'Records',reference:'References'})[kind];
      more.push(`<details class="tree-artifacts"><summary>${icon('right',14)}${label}<small>${fmt(files.length)}</small></summary>
        <div>${files.map(treeFile).join('')}</div></details>`);
    }
    const nested=groups.map(t=>`<details class="tree-branch" data-topic="${t.id}">
      <summary>${icon('right',16)}${dot(t.id)}<strong>${escape(t.title)}</strong>
        <small>${plural(rows[t.id].files,'source')}</small>
        <a href="${read(t)}" aria-label="Browse ${escape(t.title)}" title="Browse topic">${icon('exit',15)}</a>
      </summary>
      <div class="tree-nest"></div></details>`).join('');
    const first=guides.concat(docs).map(treeFile).join('');
    return `${!full?`<div class="tree-actions">
      <a href="${read(topic)}" class="more-link">Open topic ${icon('arrow',14)}</a>
      <a href="${listFor(topic.id,'file')}" class="more-link">All ${fmt(rows[topic.id].files)} sources</a></div>`:''}
      ${first}${nested}${more.join('')}`;
  }
  function treeView(archive=false) {
    let t=get(params.id);
    if(archive)t=get('@archive');
    if(t && t.kind!=='topic')t=null;
    if(!t)t=get('@all');
    const root=t.id==='@all',old=t.branch==='@archive';
    const stats=rows[t.id];
    const desc=root?'Browse '+plural(activeFiles,'current source')+' by direction and topic.':escape(t.summary||'');
    const title=root?'Topic tree':t.title;
    const controls=old ? '' : switches(t,'tree');
    const content=treeBody(t,true);
    main.innerHTML=`${root?'':breadcrumbs([...crumbPath(t),[t.title]])}
      ${lead(title,desc,controls)}
      <div class="context-actions">
        <a class="btn small" href="${listFor(root?'':t.id,'file')}">${icon('filter',15)} Search ${root?'all sources':plural(stats.files,'source')}</a>
        ${!root&&!old?`<a href="${href('coverage',{id:t.id})}" class="btn small">${icon('coverage',15)} Coverage</a>`:''}
        ${!root?saveButton(t,true):''}
        <span class="spacer"></span>
        <button class="text-btn" id="tree-expand">Expand all</button>
      </div>
      <section class="tree" aria-label="Topic tree">${content}</section>
      ${root?`<p class="footer-note"><a class="more-link" href="#/archive">${icon('archive',16)} Browse ${fmt(archived.files)} archived sources separately ${icon('arrow',16)}</a></p>`:''}`;
    const tree=main.querySelector('.tree');
    const expand=$('tree-expand');
    const populate=d=>{
      if(d.dataset.topic && !d.dataset.built) {
        d.querySelector('.tree-nest').innerHTML=treeBody(get(d.dataset.topic),false);
        d.dataset.built='yes';
      }
    };
    tree.addEventListener('toggle',event=>{
      if(event.target.open)populate(event.target);
      expand.textContent=tree.querySelector('details[open]')?'Collapse all':'Expand all';
    },true);
    expand.onclick=()=>{
      const expanding=!tree.querySelector('details[open]');
      const sweep=container=>{
        for(const d of container.querySelectorAll(':scope > details')) {
          if(expanding)populate(d);
          d.open=expanding;
          if(d.dataset.built)sweep(d.querySelector('.tree-nest'));
        }
      };
      sweep(tree);
      expand.textContent=expanding?'Collapse all':'Expand all';
    };
    if(!tree.querySelector('details'))expand.hidden=true;
  }

  function highlight(text,terms){
    if(!text || !terms.length)return escape(text);
    const termsToUse=terms.flatMap(t=>t.split(' ')).filter(t=>t.length>1).slice(0,12);
    if(!termsToUse.length)return escape(text);
    // Terms have already been folded to letters and digits.
    const re=new RegExp('('+Array.from(new Set(termsToUse)).sort((a,b)=>b.length-a.length).join('|')+')','igu');
    return String(text).split(re).map((segment,i)=>i%2?'<mark>'+escape(segment)+'</mark>':escape(segment)).join('');
  }
  function snippet(match,terms) {
    const {n, excerpt, symbol,focus}=match;
    if(match.citation)return `<span class="declaration">Cites ${escape(match.citation.name)} · L${match.citation.sourceLine}</span>`;
    if(symbol)return `<span class="declaration">${escape(symbol.kind)} · L${symbol.line} · ${highlight(symbol.name,terms)}</span>`;
    const summary=n.summary||'';
    const chosen=terms.length && !terms.every(t=>NeoSearch.normalize(summary).includes(t)) && excerpt
      ? excerpt : summary;
    let text=chosen.replace(/\s+/g,' ').trim();
    if(text.startsWith(n.title+' '))text=text.slice(n.title.length+1);
    if(!text)return focus && focus!==n.title?highlight(focus,terms):'';
    if(text.length>214){
      const pos=terms.flatMap(t=>t.split(' ')).map(t=>text.toLowerCase().indexOf(t))
        .filter(i=>i!==-1).sort((a,b)=>a-b)[0]||0;
      if(pos>105)text='…'+text.slice(pos-70).replace(/^\S*\s/,'');
      text=shorten(text,215);
    }
    return highlight(text,terms);
  }
  function resultRow(match,terms=[]) {
    const n=match.n, direct=match.citation?
      href('read',{id:n.id,at:match.at,cite:match.citation.name,q:params.q}):read(n,match.at,terms.length ? params.q : '');
    const context=ancestors(n).map(p=>p.title).join('  /  ');
    const excerpt=snippet(match,terms);
    const label=match.at && n.headings?.find(h=>h.id===match.at && h.title!==n.title)?.title;
    const rel=db.out(n.id).length+db.into(n.id).length;
    return `<article class="result" style="--tone:${tone(n.id)}">
      <div class="mini-icon">${kindIcon(n)}</div>
      <div class="result-content">
        <div class="kicker"><strong>${kindNames[n.kind]}</strong> ${context?'<span>·</span> '+escape(context):''}
          ${n.state?questionBadge(n):''}</div>
        <a class="result-main" href="${escape(direct)}">${highlight(n.title,terms)}</a>
        ${label?`<div class="found-section">${icon('list',13)} ${highlight(shorten(label,118),terms)}</div>`:''}
        ${excerpt?`<p>${excerpt}</p>`:''}
        <div class="result-meta">${evidence(n)}
        ${n.theorems?`<span class="chip">${plural(n.theorems,'theorem')}</span>`:''}
        ${rel?`<a class="ref-count" href="${href('links',{id:n.id})}">${icon('map',14)} ${fmt(rel)} links</a>`:''}
        ${n.digest?`<code>${highlight(n.id,terms)}</code>`:''}</div>
      </div>
      ${saveButton(n)}
    </article>`;
  }

  function selectBox(id,label,options,selected) {
    return `<label class="picker"><span class="sr">${label}</span>
      <select aria-label="${label}" data-field="${id}">
        ${options.map(([v,t])=>`<option value="${escape(v)}" ${selected===v?'selected':''}>${escape(t)}</option>`).join('')}
      </select>${icon('down',15)}</label>`;
  }
  function subjects(full=false) {
    const options=[['','All directions']];
    const add=(g,level)=>{
      options.push([g.id,(level?'  '.repeat(level)+'↳ ':'')+g.title]);
      if(full && (g.id!=='@archive'||get(params.in)?.branch==='@archive'))
        for(const t of topics(g.id))add(t,level+1);
    };
    for(const g of topics('@all'))add(g,0);
    return options;
  }
  function updateFilters(){
    main.querySelectorAll('[data-field]').forEach(input=>{
      input.onchange=()=>{
        const value=input.type==='checkbox'?(input.checked?'1':''):input.value;
        const opts={...params,[input.dataset.field]:value,page:''};
        if(view==='search' && input.dataset.field==='in')opts.archive='';
        go(href(view,opts));
      };
    });
  }
  function pages(items,draw,size=20){
    const last=Math.max(1,Math.ceil(items.length/size));
    const page=Math.max(1,Math.min(last,parseInt(params.page)||1));
    const start=(page-1)*size;
    const nav=last===1?'':`<nav class="paginate" aria-label="Pages">
      ${page>1?`<a href="${href(view,{...params,page:page-1})}" class="btn small">${icon('left',16)} Previous</a>`:'<span></span>'}
      <span>Page ${fmt(page)} of ${fmt(last)}</span>
      ${page<last?`<a href="${href(view,{...params,page:page+1})}" class="btn small">Next ${icon('right',16)}</a>`:'<span></span>'}</nav>`;
    return items.slice(start,start+size).map(draw).join('')+nav;
  }
  function resultsView(savedOnly=false) {
    const opts={...params,savedOnly,archive:savedOnly||params.archive==='1',saved};
    const q=params.q||'';
    const result=db.query(q,opts);
    const noTerms=!q.trim()&&!params.kind&&!savedOnly;
    const hits=noTerms?result.matches.filter(m=>m.n.digest):result.matches;
    const old=noTerms&&!params.in&&!opts.archive?archived.files:result.archived;
    const title=savedOnly?'Saved':q.trim()?'Search results':'All sources';
    const subtitle=savedOnly?'Bookmarks are stored in this browser.':'';
    const choices=[['','All types'],['file','Source files'],['document','All documents'],['note','Study notes'],['lean','Lean files'],
      ['script','Scripts'],['guide','Guides'],['question','Questions'],['topic','Topics'],
      ['report','Reports'],['plan','Plans'],['data','Data files'],['figure','Figures'],
      ['record','Records'],['reference','References']];
    const suggestions=['"affine span"', 'kind:lean random_erasure_score', 'in:theory missing:lean', 'state:open'];
    const controls=`<div class="filter-row">
      ${selectBox('in','Direction or topic',subjects(true),params.in)}
      ${selectBox('kind','Source type',choices,params.kind)}
      ${!savedOnly && !result.forced ? `<label class="check"><input type="checkbox" data-field="archive" ${opts.archive?'checked':''}> Include archive</label>`:''}
      ${(params.kind||params.in||opts.archive&&!savedOnly)?`<a class="more-link" href="${href(view,{q})}">Clear filters</a>`:''}</div>`;
    let empty=savedOnly?'Bookmark any source, topic or question to keep it here.':'Try a shorter phrase or remove a filter.';
    const extra=`<div class="quick-queries">${suggestions.map(q=>`<a href="${escape(find(q))}">${escape(q)}</a>`).join('')}</div>`;
    main.innerHTML=lead(title,subtitle)+controls+`<div class="result-count" aria-live="polite">
      <span>${plural(hits.length,'result')}${q?' for <b>“'+escape(shorten(q,78))+'”</b>':''}</span>
      ${old && !savedOnly && !opts.archive && !result.forced ?`<a href="${escape(href('search',{...params,archive:1,page:''}))}">Include ${fmt(old)} archived ${old===1?'match':'matches'}</a>`:''}
      </div>
      ${hits.length?pages(hits,m=>resultRow(m,result.terms)):
        blank(savedOnly?'No saved items here':'No matching sources',empty,savedOnly?'':extra)}`;
    updateFilters();
  }

  function meter(id,metric,key,label){
    const r=rows[id],total=r.notes,value=r[metric];
    const opts={kind:'note',in:id==='@all'?'':id};
    if(!total)return '<td class="empty-cell">—</td>';
    const gap=total-value;
    return `<td><div class="meter-wrap">
      <a class="meter" aria-label="${escape(get(id).title)}, ${value} notes linked to ${label}" href="${escape(find('has:'+key,opts))}">
        <b>${value}<span> / ${total}</span></b><i><i style="width:${100*value/total}%"></i></i>
      </a>${gap ? `<a class="missing" href="${escape(find('missing:'+key,opts))}">${fmt(gap)} ${key==='both'?'incomplete':'missing'}</a>`:'<small>All linked</small>'}
    </div></td>`;
  }
  const counted=n=>rows[n.id].notes || Object.keys(rows[n.id].questions).length;
  function coverageRow(n,depth,expanded) {
    const id=n.id, title=id==='@all'?'All study notes':n.title;
    const hasSubs=topics(id).some(counted) && id!=='@all';
    const r=rows[id],opts={in:id==='@all'?'':id};
    const toggle=hasSubs?`<button class="icon-btn branch-expand" data-cov="${id}" aria-label="Toggle ${escape(title)}" aria-expanded="${expanded}">${icon(expanded?'down':'right',15)}</button>`:'';
    return `<tr class="${id==='@all'?'totals':depth?'child':'parent'}" ${depth?'data-child="'+n.parent+'"':''} ${depth&&!expanded?'hidden':''}>
      <th scope="row" ${depth?'style="--indent:'+Math.min(92,24+depth*22)+'px"':''}><div>${toggle}${depth || id==='@all'?'':dot(id)}
        <a href="${id==='@all'?find('',{kind:'note'}):read(n)}">${escape(title)}</a></div></th>
      <td><a class="count" href="${escape(find('',{...opts,kind:'note'}))}">${fmt(r.notes)}</a></td>
      ${meter(id,'leanLinked','lean','Lean')}${meter(id,'scriptLinked','script','scripts')}${meter(id,'both','both','both')}
      <td><a class="count" href="${escape(find('state:open',opts))}">${fmt(r.questions.open)}</a></td>
      </tr>`;
  }
  function coverageView(){
    const requested=get(params.id);
    const scope=requested?.kind==='topic'&&requested.branch!=='@archive'?requested:get('@all');
    const root=scope.id==='@all',r=rows[scope.id];
    const groups=root?top():[scope];
    const renderRows=(items,depth)=>items.filter(counted).map(n=>
      coverageRow(n,depth,!root)+renderRows(topics(n.id),depth+1)).join('');
    const cellRows=renderRows(groups,0);
    const scopeParams={in:root?'':scope.id};
    const countFiles=root?activeFiles:r.files;
    const unlinked=root?r.unreferenced.filter(path=>get(path).branch!=='@archive').length:r.unreferenced.length;
    const gaps=r.missing.lean.filter(p=>r.missing.script.includes(p));
    const diagnostic=(url,num,title,caption)=>`<a class="diagnostic" href="${escape(url)}"><b>${fmt(num)}</b>
      <span><strong>${escape(title)}</strong><small>${escape(caption)}</small></span>${icon('right',16)}</a>`;
    const questions=Object.values(r.questions).reduce((a,b)=>a+b,0);
    const diagnostics=[
      diagnostic(find('missing:lean',scopeParams),r.missing.lean.length,'No Lean link','Study notes without a direct Lean reference'),
      diagnostic(find('missing:script',scopeParams),r.missing.script.length,'No script link','Study notes without a direct script reference'),
      diagnostic(find('missing:either',scopeParams),gaps.length,'Neither linked','Study notes missing both types of reference'),
      diagnostic(find('kind:note has:symbol',scopeParams),r.symbolLinked,'Named Lean references','Notes naming at least one declaration in a cited module'),
      diagnostic(find('has:lean missing:symbol',scopeParams),r.leanLinked-r.symbolLinked,'Module references only','Notes with a Lean link and no resolved inline declaration'),
      diagnostic(find('is:unreferenced',scopeParams),unlinked,'Unreferenced code','Lean files and scripts with no incoming document link'),
      ...(r.needsTopic.length?[diagnostic(find('is:unfiled',scopeParams),r.needsTopic.length,'Choose a subtopic','Study notes assigned only to a direction')]:[]),
      ...(root?[diagnostic(find('is:unassigned'),rows['@inbox'].files,'Unassigned research','New files waiting for a direction')]:[]),
      diagnostic(href('questions',scopeParams),questions,'Question register','Open, proposed and answered items')
    ].join('');
    const issues=data.graph.issues;
    main.innerHTML=`${root?'':breadcrumbs([['Coverage','#/coverage'],[scope.title]])}
      ${lead(root?'Coverage':scope.title,'Evidence links across '+plural(r.notes,'study note')+'.',
      '<a class="btn small" href="coverage.json" download>'+icon('download',15)+' Coverage JSON</a>')}
      <div class="coverage-intro"><p>Counts show notes that cite Lean files, scripts or both. A linked file may cover only part of a result. Open a count to see the notes or select a gap to review it.</p></div>
      ${cellRows?`<div class="matrix-wrap"><table class="matrix">
        <thead><tr><th scope="col">Direction or topic</th><th scope="col">Notes</th>
          <th scope="col">Lean linked</th><th scope="col">Script linked</th><th scope="col">Both linked</th>
          <th scope="col">Open<br>questions</th></tr></thead>
        <tbody>${cellRows}${root?coverageRow(get('@all'),false,true):''}</tbody>
      </table></div>`:'<div class="coverage-intro">This direction has no study notes in the coverage denominator.</div>'}
      <p class="footer-note">${fmt(countFiles)} current sources in scope. Guides, plans, reports, code, data and archived records are outside the study-note denominator. ${root?'<a href="#/about">How the index works</a>':''}</p>
      <div class="subhead"><h2>Review queues</h2></div>
      <div class="diagnostics">${diagnostics}</div>
      ${root?`<div class="subhead"><h2>Source inventory</h2><a class="more-link" href="#/search">Browse sources ${icon('arrow',15)}</a></div>
        <div class="matrix-wrap"><table class="inventory"><thead><tr><th>Direction</th><th>Docs</th><th>Lean files</th><th>Scripts</th><th>Other</th><th>Total</th></tr></thead>
        <tbody>${topics('@all').map(t=>{
          const row=rows[t.id], k=row.byKind;
          const link=(type,x)=>`<td><a href="${listFor(t.id,type)}">${fmt(x)}</a></td>`;
          return `<tr><th scope="row"><a href="${read(t)}">${dot(t.id)}${escape(t.title)}</a></th>
            ${link('document',row.documents)}${link('lean',k.lean)}${link('script',k.script)}
            <td>${fmt(row.files-row.documents-(k.lean||0)-(k.script||0))}</td>${link('file',row.files)}</tr>`;
        }).join('')}</tbody></table></div>
        <p class="footer-note">${fmt(counts.files)} sources including the repository guide and session archive. ${fmt(issues.length)} unresolved references. <a href="index.json" download>Download graph</a></p>
        ${issues.map(i=>`<div class="issue"><a href="${get(i.source)?read(get(i.source)):'#/about'}">${escape(i.source)}</a> · ${escape(i.reason)} · <code>${escape(i.target)}</code></div>`).join('')}`:''}`;
    attachComparison(scope);
    const setVisibility=(id,show)=>{
      main.querySelectorAll('[data-child="'+id+'"]').forEach(tr=>{
        tr.hidden=!show;
        const child=tr.querySelector('[data-cov]');
        if(child)setVisibility(child.dataset.cov,show && child.getAttribute('aria-expanded')==='true');
      });
    };
    main.querySelectorAll('[data-cov]').forEach(b=>b.onclick=()=>{
      const show=b.getAttribute('aria-expanded')!=='true';
      setVisibility(b.dataset.cov,show);
      b.innerHTML=icon(show?'down':'right',15);b.setAttribute('aria-expanded',String(show));
    });
  }
  function questionsView(){
    const states={open:'Open',active:'In progress',proposed:'Proposed',answered:'Answered',deferred:'Deferred'};
    const matches=db.query('',{kind:'question',in:params.in}).matches;
    const options=subjects(true).filter(([id])=>!id || Object.keys(rows[id].questions).length);
    const groups=Object.entries(states).map(([state,title])=>[state,title,matches.filter(m=>m.n.state===state)]);
    const state=params.state;
    const tabs=[['','All',matches],...groups.filter(([,t,m])=>m.length)];
    main.innerHTML=lead('Questions','Follow a problem from its source to an answer.',selectBox('in','Question topic',options,params.in))+
      `<nav class="tabs" aria-label="Question status">${tabs.map(([k,title,m])=>
        `<a href="${href('questions',{...params,state:k})}" ${(state||'')===k?'aria-current="page"':''}>${title} <small>${m.length}</small></a>`).join('')}</nav>
        <p class="footer-note">Open questions come from the research notes. Proposed questions are suggested extensions. Status is maintained in <a href="questions.json">the question register</a>.</p>
        ${groups.filter(([k,,m])=>m.length&&(!state||state===k)).map(([,title,m])=>
        `<section><div class="subhead"><h2>${title}</h2></div>${m.map(x=>resultRow(x)).join('')}</section>`).join('')||
          blank('No questions in this selection','Choose another topic or status.','<a href="#/questions" class="btn">All questions</a>')}`;
    main.querySelector('[data-field]').onchange=e=>go(href('questions',{in:e.target.value}));
  }

  // Use the text of a relationship in the direction in which it is being read.
  function connections(n) {
    const linked=[];
    for(const [edges,incoming] of [[db.out(n.id),false],[db.into(n.id),true]]){
      const seen=new Set();
      for(const e of edges){
        const target=get(incoming?e.source:e.target);
        if(!target||seen.has(target.id))continue;
        const label=({link:['Links to','Linked from'],mention:['Mentions','Mentioned by'],
          import:['Imports','Imported by'],ledger:['Listed with','Listed with'],
          source:['Draws on','Question source for'],related:['Related','Related']})[e.type][+incoming];
        linked.push({target,label,incoming,e});
        seen.add(target.id);
      }
    }
    return linked.sort((a,b)=>db.compare(a.target,b.target));
  }
  function connectionHref(r) {
    const start=r.e.type==='import'?'L'+r.e.line:r.e.section;
    return read(r.target,r.incoming?start:r.e.anchor);
  }
  function relationsAside(n,rels) {
    const sections=[
      ['Questions',r=>r.target.kind==='question'],
      ['Lean files',r=>!r.incoming && r.target.kind==='lean'],
      ['Scripts & data',r=>!r.incoming && ['script','data','record'].includes(r.target.kind)],
      ['Related research',r=>r.e.type==='related'],
      ['Backlinks',r=>r.incoming && r.target.kind!=='question' && r.e.type!=='related']
    ];
    let out='';
    for(const [label,test] of sections){
      const items=rels.filter(test);
      if(!items.length)continue;
      out+=`<section><h3 class="eyebrow">${label} · ${items.length}</h3>
        ${items.slice(0,4).map(r=>mini(r.target,'',connectionHref(r))).join('')}</section>`;
    }
    if(rels.length)out+=`<a href="${href('links',{id:n.id})}" class="more-link">All connections ${icon('arrow',15)}</a>`;
    return out;
  }
  function relatedNav(n){
    if(n.kind!=='note')return '';
    const notes=db.all.filter(v=>v.kind==='note' && v.branch===n.branch &&
        (n.branch==='@geometry'||v.parent===n.parent)).sort(db.compare);
    const at=notes.findIndex(note=>note.id===n.id);
    const prev=notes[at-1], next=notes[at+1];
    const link=(t,direction)=>t ?
      `<a href="${read(t)}"><small>${direction}</small><strong>${escape(t.label||t.title)}</strong></a>`:'<span></span>';
    return `<div class="chapter-nav">${link(prev,'Previous')+link(next,'Next')}</div>`;
  }
  function contents(n){
    const headings=(n.headings||[]).filter(h=>h.level<4 && h.title!==n.title);
    if(!headings.length||n.catalogOnly)return '';
    return `<section class="toc"><h3 class="eyebrow">On this page</h3>
      ${headings.map(h=>`<a href="${read(n,h.id)}" data-at="${escape(h.id)}" class="toc-l${h.level}">${escape(h.title)}</a>`).join('')}</section>`;
  }
  function leanBody(n,page) {
    const decls=n.symbols||[];
    const references=new Map(decls.filter(s=>s.citedBy?.length).map(s=>[s.line,s]));
    const symbols=decls.map(s=>`<a id="sym-${s.line}" href="${page?.code?read(n,'L'+s.line):escape(rawPath(n.id))}">
      <small>${escape(s.kind)}</small><code>${escape(s.name.split('.').pop())}</code><small>L${s.line}</small></a>`).join('');
    let code='';
    if(page?.code){
      const lines=page.code.trimEnd().split('\n');
      code=`<div class="code-table" aria-label="Lean source" tabindex="0">${lines.map((line,i)=>{
        const num=i+1;
        const cls=/^\s*(theorem|lemma|def|abbrev|structure|inductive|instance|class)\s/.test(line)?'decl':
          /^\s*(--|\/-)/.test(line)?'comment':'';
        const named=references.get(num);
        const cited=named?`<a class="cited" title="Find notes citing ${escape(named.name)}" href="${find('cites:'+named.name)}">${plural(named.citedBy.length,'citation')}</a>`:'';
        return `<div id="L${num}" class="code-line ${cls}"><a href="${read(n,'L'+num)}" aria-label="Line ${num}">${num}</a><code>${escape(line||' ')}</code>${cited}</div>`;
      }).join('')}</div>`;
    }
    return `<p class="scope">${plural(n.theorems,'theorem')} and ${plural(decls.length-n.theorems,'other named declaration')} found in the source. Counts describe the text of this module.</p>
      ${symbols?`<details class="symbol-list" ${!params.at || !page?.code?'open':''}>
        <summary>${icon('right',15)} Declaration index <small>${decls.length}</small></summary>${symbols}</details>`:''}
      ${code || recordBody(n)}`;
  }
  function recordBody(n){
    const catalog=n.catalogOnly;
    const figure=n.kind==='figure' && /\.(svg|png|jpe?g|webp)$/i.test(n.id);
    const related=connections(n);
    return `${figure?`<img class="source-image" src="${escape(rawPath(n.id))}" alt="${escape(n.title)}">`:''}
      <div class="record-info">
        <div class="eyebrow">Indexed source</div>
        <p class="path-name">${escape(n.id)}</p>
        <p class="muted">${fmt(n.bytes)} bytes · ${escape(kindNames[n.kind])}
        ${n.branch==='@archive'?' · Historical record':''}</p>
        <a class="btn primary" target="_blank" rel="noreferrer noopener" href="${escape(rawPath(n.id))}">Open original file ${icon('exit',15)}</a>
      </div>
      ${catalog&&n.headings.length?`<div class="subhead"><h2>Section index</h2></div>
        <ol class="section-list">${n.headings.map(h=>`<li id="sec-${escape(h.id)}" class="toc-l${h.level}"><small>L${h.line}</small><span>${escape(h.title)}</span></li>`).join('')}</ol>`:''}
      ${!catalog&&related.length?`<div class="subhead"><h2>Connected sources</h2></div>
        ${related.slice(0,8).map(r=>mini(r.target,r.label)).join('')}`:''}`;
  }
  function questionBody(n) {
    const label=({open:'Listed in a research note',answered:'Answer recorded in the linked sources',
      proposed:'Suggested extension of the linked work',active:'Marked in progress',deferred:'Deferred in the question register'})[n.state];
    return `<div class="question-state">${questionBadge(n)} <small>${label}</small></div>
      <p class="question-summary">${escape(n.summary)}</p>
      <div class="subhead"><h2>Sources</h2></div>
      <div class="question-sources">${db.out(n.id).filter(e=>e.type==='source').map(e=>{
        const target=get(e.target);
        const section=target.headings?.find(h=>h.id===e.anchor);
        return mini(target,section?section.title:target.id,read(target,e.anchor));
      }).join('')}</div>
      <p class="footer-note"><a href="#/questions">All questions</a> · <a href="questions.json">Question register</a></p>`;
  }
  function linkSymbols(n,body) {
    if(!n.citations?.length)return;
    const citations=new Map(n.citations.map(c=>[c.text,c]));
    for (const code of body.querySelectorAll('code')) {
      if(code.closest('pre,a'))continue;
      const ref=citations.get(code.textContent);
      if(!ref)continue;
      const a=document.createElement('a');
      a.href=read(get(ref.target),'L'+ref.line);
      a.dataset.symbol=ref.name;
      a.title=ref.target+' · line '+ref.line;
      a.className='symbol-ref';
      code.replaceWith(a);a.append(code);
    }
  }
  function formatArticle(n,article) {
    const title=article.querySelector('h1');
    if(title && n.headings?.[0]?.level===1 && n.headings[0].title===n.title)title.remove();
    for(const heading of article.querySelectorAll('h2,h3,h4')) {
      const a=document.createElement('a');
      a.className='permalink';a.href=read(n,heading.id.slice(4));a.innerHTML=icon('link',15);
      a.setAttribute('aria-label','Link to section '+heading.textContent);
      heading.append(a);
    }
    for(const formula of article.querySelectorAll('.latex')) {
      if(!window.katex)continue;
      const rendered=document.createDocumentFragment();
      katex.render(formula.textContent,rendered,{displayMode:formula.classList.contains('block-math'),
        throwOnError:false,trust:false,strict:'ignore',output:'htmlAndMathml',maxExpand:1000});
      // A named operator in a subscript can emit a separate invisible
      // application operator. Keep both inside one MathML script argument.
      for(const m of rendered.querySelectorAll('msub,msup')){
        if(m.children.length!==3 || m.lastElementChild.textContent!=='\u2061')continue;
        const row=document.createElementNS(m.namespaceURI,'mrow');
        row.append(m.children[1],m.children[2]);
        m.append(row);
      }
      formula.replaceChildren(rendered);
    }
    article.querySelectorAll('table').forEach(t=>{
      const box=document.createElement('div');box.className='table-wrap';box.tabIndex=0;
      box.setAttribute('role','region');box.setAttribute('aria-label','Research table');
      t.replaceWith(box);box.append(t);
    });
    linkSymbols(n,article);
    if(params.q) {
      const {terms}=NeoSearch.parse(params.q);
      const walker=document.createTreeWalker(article,NodeFilter.SHOW_TEXT);
      const texts=[];
      while(walker.nextNode())if(!walker.currentNode.parentElement.closest('.latex,svg,mark'))texts.push(walker.currentNode);
      for(const t of texts){
        const html=highlight(t.textContent,terms);
        if(html.includes('<mark>')){
          const span=document.createElement('span');span.innerHTML=html;t.replaceWith(span);
        }
      }
    }
    const tocLinks=Array.from(main.querySelectorAll('.toc a'));
    if('IntersectionObserver' in window && tocLinks.length){
      readerSpy=new IntersectionObserver(entries=>{
        const seen=entries.filter(e=>e.isIntersecting);
        if(!seen.length)return;
        const at=seen[0].target.id.slice(4);
        for(const a of tocLinks)a.classList.toggle('selected',a.dataset.at===at);
      },{rootMargin:'-12% 0px -62% 0px'});
      article.querySelectorAll('h2,h3').forEach(h=>readerSpy.observe(h));
    }
  }
  function readerView() {
    const n=get(params.id);
    if(!n || n.kind==='topic'||n.kind==='root'){main.innerHTML=notFound();return;}
    const page=data.pages[n.id];
    const rels=connections(n);
    const subject=get(n.parent);
    const isQuestion=n.kind==='question';
    document.title=n.title+' · Neo Research';
    main.innerHTML=`<div class="reader-top">${breadcrumbs([...crumbPath(n),[kindNames[n.kind]]])}
      <div class="controls">
        <a href="${href('links',{id:n.id})}" class="btn small">${icon('map',16)} Connections ${rels.length}</a>
        ${sourceButton(n)}${saveButton(n)}${shareButton()}
      </div></div>
      <div class="reader-grid">
        <div class="reader-content">
          <div class="article-head"><h1 id="page-title">${escape(n.title)}</h1>
          ${n.digest?`<div class="result-meta"><code>${escape(n.id)}</code>${evidence(n)}</div>`:''}</div>
          ${n.scope?`<div class="scope"><b>Evidence from the results ledger</b> ${escape(n.scope)}</div>`:''}
          ${isQuestion?questionBody(n):n.kind==='lean'?leanBody(n,page):
             page?.html!=null?`<article class="prose" id="article">${page.html}</article>${relatedNav(n)}`:recordBody(n)}
        </div>
        <aside class="reader-side" aria-label="In this source">${contents(n)}
          ${relationsAside(n,rels)}
          ${subject?.kind==='topic'?`<section><h3 class="eyebrow">Topic</h3>${mini(subject,plural(rows[subject.id].files,'source'))}</section>`:''}
        </aside>
      </div>`;
    if($('article'))formatArticle(n,$('article'));
    if($('article') && main.querySelector('.toc')) {
      const menu=document.createElement('details');
      menu.className='mobile-contents';
      menu.innerHTML='<summary>On this page</summary>';
      menu.append(main.querySelector('.toc').cloneNode(true));
      $('article').before(menu);
    }
    const at=data.graph.anchors[n.id+'#'+params.at]||params.at;
    const cited=params.cite && Array.from(main.querySelectorAll('.symbol-ref')).find(a=>a.dataset.symbol===params.cite);
    const destination=cited || (at && ($('sec-'+at)||(n.kind==='lean' && /^L\d+$/.test(at) && ($(at)||$('sym-'+at.slice(1))))));
    if(destination){
      destination.classList.add('destination');
      const move=()=>{if(destination.isConnected)destination.scrollIntoView({block:'start'});};
      requestAnimationFrame(move);document.fonts.ready.then(move);
    }
  }

  function edgeDescription(e,from){
    const reverse=e.source!==from;
    const text=({link:['links to','linked from'],mention:['mentions','mentioned by'],
      import:['imports','imported by'],ledger:['listed together','listed together'],
      source:['draws on','question source for'],related:['editorial connection','editorial connection']})[e.type][+reverse];
    return text+(e.line?' · L'+e.line:'')+(e.via?' · '+e.via:'');
  }
  function tracePanel(n,goal) {
    const path=db.trace(n.id,goal.id,{guides:params.guides==='1',direct:params.direct==='1'});
    const nodes=path && [n,...path.map(edge=>get(edge.to))];
    const line=path ? `<ol class="link-route">${nodes.map((target,i)=>{
      const prev=path[i-1];
      const connection=prev?`<div class="route-edge">${icon('down',18)}
        <span>${escape(edgeDescription(prev.via,prev.from))}${prev.via.reason?' · '+escape(prev.via.reason):''}</span></div>`:'';
      return `<li>${connection}${mini(target,target.id)}</li>`;
    }).join('')}</ol>`:blank('No path with these options','Try including guides or allowing editorial connections.');
    return `<section class="trace">
      <div class="trace-top"><h2>${path?'Shortest connection · '+plural(path.length,'step'):'Find a connection'}</h2>
      <a href="${href('links',{id:n.id,trace:'1'})}" class="more-link">Change destination</a></div>
      <div class="controls">
        <label class="check"><input data-field="guides" type="checkbox" ${params.guides?'checked':''}> Include overview guides</label>
        <label class="check"><input data-field="direct" type="checkbox" ${params.direct?'checked':''}> Source links only</label>
        <a href="${href('links',{id:n.id})}" class="more-link">Close path</a>
      </div>
      ${line}
      <p class="footer-note">Paths can follow a link in either direction. A shared topic alone never creates a step.</p>
    </section>`;
  }
  function linksView() {
    const n=get(params.id);
    if(!n||n.kind==='root'||n.kind==='topic'){main.innerHTML=notFound();return;}
    const all=connections(n);
    const goal=get(params.to);
    const kinds=[...new Set(all.map(r=>r.target.kind))];
    const nodes=all.filter(r=>!params.kind||r.target.kind===params.kind);
    const outgoing=nodes.filter(r=>!r.incoming && r.e.type!=='related');
    const incoming=nodes.filter(r=>r.incoming && r.e.type!=='related');
    const related=nodes.filter(r=>r.e.type==='related');
    const column=(title,list,which)=>`<section class="link-column">
      <h2>${icon(which,18)} ${title} <small>${list.length}</small></h2>
      ${list.map(r=>{
        const target=r.target;
        const desc=edgeDescription(r.e,n.id);
        return `<div class="link-row">${mini(target,r.e.reason||desc,connectionHref(r))}
          <a class="icon-btn" aria-label="Explore connections of ${escape(target.title)}" title="Explore connections" href="${href('links',{id:target.id})}">${icon('map',15)}</a></div>`;
      }).join('')||'<p class="footer-note">No links in this selection.</p>'}</section>`;
    main.innerHTML=`${breadcrumbs([...crumbPath(n),['Connections']])}
      ${lead(n.title,plural(all.length,'connection'),'<a href="'+read(n)+'" class="btn small">'+icon('doc',16)+' Open source page</a>')}
      <div class="link-controls">
        ${selectBox('kind','Connection type',[['','All source types'],...kinds.map(k=>[k,kindNames[k]])],params.kind)}
        <span class="spacer"></span>
        <a href="${href('links',{id:n.id,trace:params.trace?'':'1'})}" class="btn small">${icon('map',16)} ${params.trace&&!goal?'Cancel':'Find a path'}</a>
        ${shareButton()}
      </div>
      ${goal?tracePanel(n,goal):params.trace?`<section class="trace"><label for="destination">Find a path to another source</label>
        <input type="search" id="destination" placeholder="Search for a destination…" autocomplete="off" spellcheck="false">
        <div id="candidates" aria-live="polite"></div></section>`:''}
      ${related.length?column('Editorial connections',related,'link'):''}
      <div class="link-columns">${column('Outgoing',outgoing,'arrow')}${column('Backlinks',incoming,'back')}</div>`;
    updateFilters();
    const box=$('destination');
    if(box){
      box.focus();
      box.oninput=()=>{
        if(!box.value.trim()){$('candidates').innerHTML='';return;}
        const result=db.query(box.value,{skip:n.id,archive:n.branch==='@archive'});
        const possible=result.matches.filter(m=>m.n.kind!=='topic').slice(0,8);
        $('candidates').innerHTML=possible.map(({n:target})=>mini(target,target.id,
          href('links',{id:n.id,to:target.id}))).join('')||'<p class="footer-note">No destination found.</p>';
      };
      box.onkeydown=e=>{
        if(e.key==='Enter')$('candidates').querySelector('a')?.click();
        if(e.key==='Escape')go(href('links',{id:n.id}));
      };
    }
  }

  function help(){
    const queries=[
      ['"affine span"','Match these words together'],
      ['erasure -mixed','Require one term and exclude another'],
      ['random_erasure_score','Jump to a Lean declaration'],
      ['in:geometry kind:note','Find study notes in a direction'],
      ['in:theory missing:lean','Review notes without a Lean link'],
      ['kind:note has:both','Notes citing Lean and scripts'],
      ['kind:script|data path:finite-spectrum','Combine file types and a partial path'],
      ['symbol:minimum_distance','Match a declared symbol'],
      ['cites:random_erasure_score','Find articles citing a named declaration'],
      ['tag:"measurement design"','Use a topic tag'],
      ['state:open','See problems listed in research notes'],
      ['from:geometry/38-erased-records.md','Follow outgoing relationships'],
      ['to:Neo/Geometry/ErasedRecords.lean','Find incoming relationships'],
      ['is:unreferenced','Find code without a document link'],
      ['is:archive kind:report','Review historical reports']
    ];
    $('help').innerHTML=`<div class="help-inner">
      <div class="trace-top"><h2 id="help-heading">Search the index</h2>
      <button class="icon-btn" id="dismiss" aria-label="Close search help">${icon('close')}</button></div>
      <p>Use <kbd>/</kbd> or <kbd>Ctrl K</kbd> to search. Combine terms and filters in any order. Select an example to try it.</p>
      <div class="examples">${queries.map(([q,d])=>`<a href="${escape(find(q))}"><code>${escape(q)}</code><span>${escape(d)}</span></a>`).join('')}</div>
      <p>The search covers article text, headings, topic tags, paths and Lean names. The archive is opt-in. <a href="#/about">See scope and update instructions</a>.</p>
      </div>`;
    $('dismiss').onclick=()=>$('help').close();
    $('help').onclick=e=>{if(e.target===$('help'))$('help').close();};
    $('help').showModal();
  }
  function aboutView(){
    const relTypes=[
      ['contains','One primary place in the topic tree for each source and question.'],
      ['link','A local link in a document.'],
      ['mention','A file path mentioned in source text.'],
      ['ledger','An evidence file listed next to a study in a results table.'],
      ['import','A Lean source imports a local module.'],
      ['related','An editorial connection with its reason in the catalog.'],
      ['source','A question points to its source material.']
    ];
    main.innerHTML=lead('About this index','Local research library · Revision '+data.graph.revision.slice(0,8))+
      `<article class="help-text"><p>This snapshot organizes ${fmt(counts.files)} sources using a single topic tree and typed links across branches. The <a href="#/map">map</a>, <a href="#/tree">tree</a>, <a href="#/search">search</a> and <a href="#/coverage">coverage table</a> use the same index.</p>
      <div class="controls"><a class="btn" href="index.json" download>${icon('download',16)} Graph JSON</a>
      <a class="btn" href="coverage.json" download>${icon('download',16)} Coverage JSON</a>
      <button class="btn" id="try-help">${icon('help',16)} Search help</button></div>
      <h2>Reading the map</h2>
      <p>Choose a label or a dot to inspect it. Zoom in to separate nearby files, then drag to pan. A direction groups sources by subject. Curves show relationships between sources. Dashed curves mark editorial connections. Proximity is a layout choice, with no statistical interpretation.</p>
      <p>Open <b>Connections</b> from a source to follow links and backlinks. <b>Find a path</b> shows the shortest chain of recorded links between two items. Overview guides can be included explicitly.</p>
      <h2>What is searchable?</h2>
      <p>The mathematical studies have full article search, rendered equations, local references and, when available, their Lean source. An inline code name links to a declaration when a single match is found among the cited modules. The citation count beside a Lean line opens the articles naming that result. Plain prose, imports and ambiguous short names do not count as named citations.</p>
      <p>Protocol studies and historical records use a catalog of file names, headings and references. Scripts, data and other artifacts link to the original files. Their contents are not indexed as prose. A source link opens the file relative to the repository. Saved items and theme preferences stay in your browser.</p>
      <p>Serverless browsing works from <code>wiki/index.html</code>. For HTTP access, serve the project root locally so source links resolve.</p>
      <h2>How coverage is counted</h2>
      <p>Only study notes enter the evidence percentages. One or more links, path references or explicit results-ledger references to a Lean file or script count once per note. These counts describe traceability. They do not establish proof completeness or execution status. A general verification script linked only by a guide does not automatically cover its chapters.</p>
      <p>Each question has a source and a manually recorded status. The sidebar count includes open questions only. Suggested extensions and answered examples have separate filters. This register is a curated starting point.</p>
      <div class="matrix-wrap"><table class="inventory"><thead><tr><th>Link type</th><th>Count</th><th>Meaning</th></tr></thead>
        <tbody>${relTypes.map(([kind,desc])=>`<tr><th>${kind}</th><td>${fmt(data.graph.edges.filter(e=>e.type===kind).length)}</td><td>${desc}</td></tr>`).join('')}</tbody></table></div>
      <h2>Extending the library</h2>
      <ol><li>Add a Markdown note with a heading and links to its sources. New material in known directories is discovered at build time. Use <a href="catalog.json">catalog.json</a> for topic rules, tags and editorial links.</li>
      <li>Add a question, its source references and its state in <a href="questions.json">questions.json</a>. Preserve its ID as the answer evolves.</li>
      <li>Preview changes, regenerate the index and confirm that it is current from the repository root.</li></ol>
      <pre>python3 wiki/build.py --diff
python3 wiki/build.py
python3 wiki/build.py --check --strict</pre>
      <p>Reload after rebuilding. The <a href="README.md">maintenance guide</a> covers installation, query syntax, exclusions, schema and tests.</p>
      </article>`;
    $('try-help').onclick=help;
  }

  function validSnapshot(x) {
    if(!x?.topics?.['@all'] || typeof x.revision!=='string' || !/^[a-f0-9]{16}$/.test(x.revision))return false;
    const strings=v=>Array.isArray(v) && v.every(s=>typeof s==='string');
    return Object.values(x.topics).every(row=>{
      if(!row || !Number.isSafeInteger(row.files) || row.files<row.notes ||
        !strings(row.noteIds) || row.noteIds.length!==row.notes ||
        !strings(row.missing?.lean) || !strings(row.missing?.script))return false;
      const ids=new Set(row.noteIds), missing=new Set([...row.missing.lean,...row.missing.script]);
      if(row.missing.symbol && (!strings(row.missing.symbol) || !row.missing.symbol.every(id=>ids.has(id)) ||
        row.notes-new Set(row.missing.symbol).size!==row.symbolLinked))return false;
      const states=row.questionStates;
      return ids.size===row.notes && Array.from(missing).every(id=>ids.has(id)) &&
        row.notes-missing.size===row.both &&
        ['lean','script'].every(k=>row.notes-new Set(row.missing[k]).size===row[k+'Linked']) &&
        (!states || (typeof states==='object' && Object.values(states).every(s=>typeof s==='string')));
    });
  }
  let baseline=storage.get('baseline',null);
  if(!validSnapshot(baseline))baseline=null;
  function attachComparison(scope){
    const here=scope.id;
    const tools=document.createElement('section');
    tools.className='baseline';
    main.querySelector('.coverage-intro').after(tools);
    const renderDiff=()=>{
      const now=rows[here];
      const previous=baseline?.topics?.[here];
      const old=previous||{files:0,notes:0,leanLinked:0,scriptLinked:0,both:0,noteIds:[],missing:{lean:[],script:[]}};
      const delta=(k)=>{
        const v=now[k]-old[k];
        return (v>0?'+':'')+fmt(v);
      };
      const diff=NeoSearch.compareCoverage(old,now);
      const captions={added:'New notes',removed:'Removed notes',gained_lean:'Gained a Lean link',
        gained_symbol:'Gained a named reference',lost_symbol:'Lost the last named reference',
        lost_lean:'Lost the last Lean link',gained_script:'Gained a script link',lost_script:'Lost the last script link'};
      const changes=Object.entries(diff).filter(([,names])=>names.length).map(([k,names])=>`<details>
        <summary>${captions[k]} · ${fmt(names.length)}</summary>
        ${names.map(id=>get(id)?mini(get(id),id):`<p><code>${escape(id)}</code></p>`).join('')}</details>`).join('');
      const states=previous && !previous.questionStates ? [] :
        NeoSearch.compareStates(old.questionStates||{},now.questionStates||{});
      const activity=states.length?`<details><summary>Question changes · ${fmt(states.length)}</summary>
        ${states.map(({id,before,after})=>get(id)?mini(get(id),before+' → '+after):
          `<p><code>${escape(id)}</code> · ${escape(before)} → removed</p>`).join('')}</details>`:'';
      const ref=data.graph.revision===baseline?.revision;
      const details=baseline?`<div class="compared" aria-live="polite">
        <strong>Since ${escape(baseline.revision.slice(0,8))}${!previous?' · New topic':''}</strong>
        <span>${delta('files')} sources</span><span>${delta('notes')} notes</span>
        <span>${delta('leanLinked')} Lean linked</span><span>${delta('scriptLinked')} script linked</span>
        <span>${delta('both')} both linked</span></div>${changes}${activity}`:'';
      tools.innerHTML=`<div class="compare-tools">
          <button class="btn small" id="store-baseline" ${ref?'disabled':''}>${icon('layers',15)}
            ${baseline ? ref?'Baseline saved':'Use current baseline':'Save baseline'}</button>
          <button class="btn small" id="import-baseline">Compare JSON</button>
          <input type="file" accept="application/json,.json" id="old-coverage" hidden>
          ${baseline?'<button class="text-btn" id="clear-baseline">Clear comparison</button>':'<small>Track changes across builds in this browser.</small>'}
          </div>${details}`;
      const update=x=>{
        baseline=x;
        const saved=storage.set('baseline',x);
        renderDiff();
        notify(saved?(x?'Baseline saved in this browser':'Comparison cleared'):'Comparison available for this session only');
      };
      $('store-baseline').onclick=()=>update({topics:rows,revision:data.graph.revision});
      $('import-baseline').onclick=()=>$('old-coverage').click();
      $('old-coverage').onchange=async event=>{
        const file=event.target.files[0];
        if(!file)return;
        try{
          if(file.size>8000000)throw new Error();
          const parsed=JSON.parse(await file.text());
          if(!validSnapshot(parsed))throw new Error();
          update(parsed);
        }catch{
          notify('Choose a coverage.json snapshot from this wiki.');
          event.target.value='';
        }
      };
      if($('clear-baseline'))$('clear-baseline').onclick=()=>update(null);
    };
    renderDiff();
  }

  // End of view definitions.
  render();
})();
