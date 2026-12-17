/* A deterministic clustered drawing. One mark per source, one edge per file pair.
   Membership controls location. Only indexed relationships create connecting lines. */
(function () {
  'use strict';
  const angle = Math.PI * (3 - Math.sqrt(5));
  const clamp = (x,lo,hi) => Math.min(hi, Math.max(lo,x));
  const round = x => Math.round(x*10)/10;
  function layout(groups, w, h, overview) {
    let coords;
    // Reserve space for the fit/zoom toolbar even when a branch fills the canvas.
    const top=w<490?28:11;
    const usable=Math.max(85,h-top-50);
    if (overview && groups.length===6) {
      // Keep the three larger collections apart and give PRISM its own cluster.
      coords = w<490
        ? [[.26,.16,.16],[.72,.49,.18],[.74,.12,.08],[.24,.49,.08],[.27,.82,.16],[.75,.81,.068]]
        : [[.24,.26,.22],[.74,.26,.23],[.12,.74,.10],[.33,.74,.09],[.81,.76,.19],[.53,.74,.068]];
    } else if (overview && groups.length===5) {
      // The two smaller programmes share ties with geometry. Give them room below it.
      coords = w<490
        ? [[.26,.20,.176],[.70,.485,.204],[.73,.125,.081],[.245,.561,.076],[.42,.813,.17]]
        : [[.255,.30,.239],[.718,.292,.258],[.166,.686,.111],[.447,.803,.091],[.757,.785,.201]];
    } else if (groups.length === 1) coords = [[.51,.51,.39]];
    else {
      const cols = w<490 ? 2 : (groups.length <= 4 ? 2 : 3);
      const rows = Math.ceil(groups.length / cols);
      coords = groups.map((g,i)=>{
        const c = Math.floor(i/cols), m = Math.min(cols,groups.length-c*cols);
        return [(i%cols+.5)/m, (c+.5)/rows, Math.min(.415/rows, .42*w/usable/cols)];
      });
    }
    groups.forEach((g,i)=>{
      const [x,y,r] = coords[i];
      g.x = x*w; g.y=top+y*usable; g.r=Math.min(usable*r,Math.max(34,w*.24));
    });
  }

  function place(g, local) {
    const nodes = [];
    const scatter=(items, x,y,r, phase, inner)=>{
      for(let j=0;j<items.length;j++) {
        const theta = phase + j * angle;
        const d = r * Math.sqrt(inner*inner + (1-inner*inner)*(j+.6)/(items.length+.3));
        const bump = 1 + Math.sin(theta*3+phase)*.077 + Math.cos(theta*5-phase)*.072;
        const n=items[j];
        const size = n.kind==='note'||n.kind==='guide' ? 3.7 : n.kind==='lean' ? 3.05 : 2.28;
        nodes.push({n,g,x:round(x+Math.cos(theta)*d*bump),y:round(y+Math.sin(theta)*d*bump),
          r:(size + ((j*17)%5)*.16) * (g.files.length<20 ? 1.24 : 1)});
      }
    };
    const buckets = new Map();
    for (const n of g.files) {
      const key=local?n.kind:n.parent;
      if(!buckets.has(key)) buckets.set(key,[]);
      buckets.get(key).push(n);
    }
    const parts=Array.from(buckets.values());
    // Allocate angle by the square root of the number of sources in a topic.
    if(parts.length<3 || g.files.length<28 || g.r<62) {
      scatter(g.files,g.x,g.y,g.r,.45,.29);
    } else {
      const weight=parts.reduce((s,v)=>s+Math.sqrt(v.length),0);
      let a=-2.25;
      for(const part of parts) {
        const width=2*Math.PI*Math.sqrt(part.length)/weight;
        const mid=a+width/2;
        const radius=g.r*clamp(width*.405,.18,.56);
        const d=g.r*(.91+.065*Math.cos(mid*3))-radius*.62;
        scatter(part,g.x+d*Math.cos(mid),g.y+d*Math.sin(mid),radius,mid,.04);
        a+=width;
      }
    }
    return nodes;
  }

  function mount(host, {db, data, groups, selected, choose, icon, escape, root, tone}) {
    const field=host.querySelector('.map-canvas');
    const tip=host.querySelector('.map-tip');
    let zoom=1, dx=0,dy=0, width=0,height=0, drag=null, lastWidth=0, lastHeight=0;
    let world, labels=[], points=[], paths=[], activeNode=null, locked=false;
    const overview = !root || root==='@all';
    const regions=groups.map((g, i)=>({
      id:g.id, title:g.title, files: db.all.filter(n=>n.digest && db.within(n,g.id)).sort(db.compare),
      color:tone(g.id,overview ? undefined : i)
    }));
    function project(){
      dx=clamp(dx,width*(1-zoom),0);dy=clamp(dy,height*(1-zoom),0);
      world.setAttribute('transform','translate('+dx+' '+dy+') scale('+zoom+')');
      // At fit zoom keep each label outside previously placed labels and the controls.
      const obstacles=zoom===1 ? Array.from(host.querySelectorAll('.map-expand,.zoom,.map-legend'),e=>({
        x:e.offsetLeft,y:e.offsetTop,w:e.offsetWidth,h:e.offsetHeight
      })) : [];
      for(const {button,g} of labels) {
        let x=g.x*zoom+dx;
        const offset=g.files.length<20?Math.min(g.r*.83,overview?43:20):0;
        let y=(g.y+offset)*zoom+dy;
        if(zoom===1){
          const w=button.offsetWidth,h=button.offsetHeight;
          x=clamp(x,w/2+6,width-6-w/2);
          y=clamp(y,h/2+8,height-8-h/2);
          const conflicts=obstacles.filter(box=>x+w/2+6>box.x && x-w/2-6<box.x+box.w);
          const clear=mid=>mid-h/2>=8 && mid+h/2<=height-8 &&
            conflicts.every(box=>mid+h/2+6<=box.y || mid-h/2-6>=box.y+box.h);
          if(!clear(y)){
            const options=conflicts.flatMap(b=>[b.y-h/2-6,b.y+b.h+h/2+6]).filter(clear);
            y=options.sort((a,b)=>Math.abs(a-y)-Math.abs(b-y))[0]??y;
          }
          obstacles.push({x:x-w/2,y:y-h/2,w,h});
        }
        button.style.left=x+'px';
        button.style.top=y+'px';
        button.setAttribute('aria-pressed',String(g.id===selected));
      }
      field.classList.toggle('can-move', zoom>1);
      host.querySelector('[data-zoom="plus"]').disabled = zoom>=4;
      host.querySelector('[data-zoom="minus"]').disabled = zoom<=1;
      host.querySelector('[data-zoom="fit"]').textContent = Math.round(zoom*100)+'%';
    }
    function paint(){
      width=field.clientWidth;height=field.clientHeight;
      if(!width || !height || (width===lastWidth && height===lastHeight))return;
      lastWidth=width;lastHeight=height;
      layout(regions,width,height,overview);
      points=regions.flatMap(g=>place(g,!overview));
      const byId=new Map(points.map((p,i)=>[p.n.id,{...p,i}]));
      const seen = new Set();
      paths=[];
      const svg=['<svg width="100%" height="100%" aria-hidden="true"><g>'];
      for (const e of data.graph.edges) {
        if(e.type==='contains')continue;
        const a=byId.get(e.source), b=byId.get(e.target);
        if(!a||!b)continue;
        const edgeId=Math.min(a.i,b.i)+':'+Math.max(a.i,b.i);
        if(seen.has(edgeId))continue;
        seen.add(edgeId);
        const cross=a.g!==b.g;
        const flip=(a.i*31+b.i*11)%2 ? 1 : -1;
        const curve=flip*(cross?.075:.105);
        const cx=(a.x+b.x)/2+(b.y-a.y)*curve, cy=(a.y+b.y)/2+(a.x-b.x)*curve;
        const style = e.type==='related' ? 'bridge' : cross ? 'between' : 'local';
        const color = cross ? 'var(--edge)' : a.g.color;
        svg.push('<path class="wire '+style+'" d="M'+a.x+' '+a.y+' Q'+round(cx)+' '+round(cy)+' '+b.x+' '+b.y+'" stroke="'+color+'" />');
        paths.push([a.i,b.i]);
      }
      points.forEach((p,i)=>{
        const level=p.n.kind==='data'||p.n.kind==='record'?.52:p.n.kind==='script'?.68:.94;
        svg.push('<circle data-dot="'+i+'" cx="'+p.x+'" cy="'+p.y+'" r="'+round(p.r)+'" fill="'+p.g.color+'" fill-opacity="'+level+'"/>');
      });
      svg.push('</g></svg>');
      field.innerHTML=svg.join('');
      world=field.querySelector('g');
      labels=regions.map(g=>{
        const button=document.createElement('button');
        button.className='map-label';
        button.type='button';
        button.style.setProperty('--tone',g.color);
        button.innerHTML='<i></i><span>'+escape(g.title)+'</span>';
        button.setAttribute('aria-label',g.title+', '+g.files.length+' sources');
        button.onclick=()=>select(g.id);
        button.onfocus=()=>{
          if(zoom>1 && button.matches(':focus-visible')){dx=width/2-g.x*zoom;dy=height/2-g.y*zoom;project();}
        };
        field.append(button);
        return {button,g};
      });
      activeNode=null;
      tip.hidden=true;
      project();
    }
    function select(id) {
      selected=id; project(); choose(id);
    }
    function scale(mult,x=width/2,y=height/2) {
      const next=clamp(zoom*mult,1,4);
      dx=x-(x-dx)*next/zoom;dy=y-(y-dy)*next/zoom;zoom=next;project();highlight(null);
    }
    function highlight(i) {
      if(activeNode===i)return;
      activeNode=i;
      const touched=new Set([i]);
      const wires=world.querySelectorAll('path');
      paths.forEach(([a,b],k)=>{
        const hit=a===i||b===i;
        if(hit){touched.add(a);touched.add(b);}
        wires[k].classList.toggle('hit',hit);
      });
      world.querySelectorAll('circle').forEach((c,k)=>c.classList.toggle('hit',touched.has(k)));
      world.classList.toggle('focused', i!==null);
      if(i===null){tip.hidden=true;return;}
      const p=points[i];
      tip.textContent=p.n.title;
      tip.hidden=false;
      tip.style.left=clamp(p.x*zoom+dx-tip.offsetWidth/2,7,width-7-tip.offsetWidth)+'px';
      const y=p.y*zoom+dy;
      tip.style.top=(y>tip.offsetHeight+18 ? y-12-tip.offsetHeight : y+16)+'px';
    }
    field.addEventListener('pointermove',event=>{
      if(drag && zoom>1) {
        if(Math.abs(event.clientX-drag.x)+Math.abs(event.clientY-drag.y)>4) locked=true;
        if(locked) {
          if(!field.hasPointerCapture(event.pointerId))field.setPointerCapture(event.pointerId);
          dx=drag.dx+event.clientX-drag.x;dy=drag.dy+event.clientY-drag.y;project();
        }
        return;
      }
      const k=event.target.getAttribute('data-dot');
      highlight(k===null ? null : Number(k));
    });
    field.addEventListener('pointerdown',e=>{
      locked=false;
      if (e.button===0 && zoom>1 && !e.target.closest('button'))drag={dx,dy,x:e.clientX,y:e.clientY};
    });
    for (const event of ['pointerup','pointercancel','lostpointercapture']) {
      field.addEventListener(event,()=>{drag=null;});
    }
    field.addEventListener('pointerleave',()=>highlight(null));
    field.addEventListener('click',event=>{
      if(locked)return;
      const k=event.target.getAttribute('data-dot');
      if(k!==null) {highlight(null);select(points[Number(k)].n.id);}
    });
    field.addEventListener('wheel',e=>{
      if(!e.ctrlKey && !e.metaKey)return;
      e.preventDefault();
      const rect=field.getBoundingClientRect();
      scale(Math.exp(-e.deltaY*.01),e.clientX-rect.left,e.clientY-rect.top);
    },{passive:false});
    host.querySelectorAll('[data-zoom]').forEach(b=>b.onclick=()=>{
      const a=b.dataset.zoom;scale(a==='fit'? 1/zoom : a==='plus'?1.4:1/1.4);
    });
    const expand=host.querySelector('[data-expand]');
    expand.onclick=()=>{
      const wide=host.classList.toggle('expanded');
      expand.innerHTML=icon(wide?'minimize':'expand');
      expand.setAttribute('aria-label',wide?'Restore map':'Enlarge map');
      expand.setAttribute('aria-pressed',String(wide));
    };
    const resize=new ResizeObserver(paint);
    resize.observe(field);paint();
    document.fonts.ready.then(()=>{if(field.isConnected && world)project();});
    return {destroy:()=>resize.disconnect(), select};
  }

  window.NeoMap={mount};
})();
