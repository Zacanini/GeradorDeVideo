/* Receitas de motion v1. Sem dependências extras; estados são funções do tempo absoluto.
   Implementação original do estúdio; decisões/fontes em direcao-audiovisual/references/fontes.md. */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const C = { ink: '#152c3b', paper: '#f4edda', blue: '#287caa', amber: '#bc763b', light: '#f9ce64' };
  const clamp = x => Math.max(0, Math.min(1, x));
  const smooth = x => { const u=clamp(x); return u*u*(3-2*u); };
  const lerp = (a,b,u) => a+(b-a)*u;
  const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const ev = (k,n) => { const e=k.events.find(e=>e.do===n); return e ? e.t : null; };
  const progress = (k,t,n,d=1) => { const a=ev(k,n); return a===null ? 0 : smooth((t-a)/d); };
  const node = (k,tag,attrs,parent=k.mid) => { const e=document.createElementNS('http://www.w3.org/2000/svg',tag);
    Object.entries(attrs).forEach(([a,b])=>e.setAttribute(a,String(b)));parent.appendChild(e);return e; };
  function text(k,x,y,s,size=34,color=C.ink,parent=k.mid) {
    return k.svg(parent,D.text(x,y,size,esc(s),{fill:color,font:'Arial, sans-serif',extra:'font-weight="700"'}));
  }
  function lines(k,x,y,s,width=650,size=34,parent=k.mid) {
    const words=String(s).split(/\s+/), out=[]; let line='';
    words.forEach(w=>{ if((line+' '+w).length*size*.58>width && line){out.push(line);line=w;}else line+=(line?' ':'')+w; });
    if(line)out.push(line);return out.map((s,i)=>text(k,x,y+i*size*1.22,s,size,C.ink,parent));
  }
  function base(k,title,kind='MODELO ILUSTRATIVO') {
    k.sky(['#e7eee9','#e7eee9'],'#b8c9bd',850);
    k.svg(k.back,'<path d="M-200,850 H2200" fill="none" stroke="#728c83" stroke-width="5"/>');
    const heading=lines(k,960,95,k.P.titulo||title,760,40,k.overlay);
    const plate=node(k,'rect',{x:0,y:0,width:1920,height:95+(heading.length-1)*48.8+85,fill:'#e7eee9'},k.overlay);
    k.overlay.prepend(plate);
    text(k,960,95+(heading.length-1)*48.8+55,kind,22,'#4e655f',k.overlay);
  }
  function gear(k,cx,cy,r,color,teeth=12) {
    const g=node(k,'g',{});let p='';
    for(let i=0;i<teeth*4;i++){const a=i*Math.PI*2/(teeth*4),q=r*(i%4<2?1.12:.86);p+=(i?'L':'M')+Math.cos(a)*q+','+Math.sin(a)*q;}
    node(k,'path',{d:p+'Z',fill:color,stroke:C.ink,'stroke-width':5},g);
    node(k,'circle',{r:r*.27,fill:C.paper,stroke:C.ink,'stroke-width':5},g);
    return {g,render:a=>g.setAttribute('transform',`translate(${cx},${cy}) rotate(${a})`)};
  }

  R["motion-acervo"] = k => {
    base(k,'Observe a evidência','ACERVO REAL');
    const id='media-clip-'+k.s.id;
    const defs=node(k,'defs',{}), clip=node(k,'clipPath',{id},defs);
    node(k,'rect',{x:600,y:240,width:720,height:480,rx:16},clip);
    const frame=node(k,'g',{'clip-path':`url(#${id})`});
    const world=node(k,'g',{},frame);
    const aspect=k.s.set.media_aspect||720/480,iw=Math.min(720,480*aspect),ih=iw/aspect,ix=960-iw/2,iy=480-ih/2;
    node(k,'image',{href:k.s.set.media||'',x:ix,y:iy,width:iw,height:ih,preserveAspectRatio:'xMidYMid meet'},world);
    const roi=k.P.roi||[.25,.25,.5,.5], [x,y,w,h]=roi;
    const box=node(k,'rect',{x:ix+x*iw,y:iy+y*ih,width:w*iw,height:h*ih,
      fill:'none',stroke:'#ffe68a','stroke-width':6,'stroke-dasharray':'12 7',opacity:0},world);
    // A mídia usa a mesma transformação do retângulo. Sem anotação solta na tela.
    const label=lines(k,1040,780,k.P.rotulo||'Detalhe em evidência',560,30,k.overlay);
    const credit=lines(k,1040,780+(label.length-1)*36.6+44,k.s.set.credit||'',560,18,k.overlay);
    k.frame(t=>{
      const select=progress(k,t,'selecionar',.45), zoom=progress(k,t,'aproximar',1.1);
      const z=lerp(1,Math.max(1,Math.min(2.1,.75/Math.max(w,h))),zoom), cx=ix+(x+w/2)*iw,cy=iy+(y+h/2)*ih;
      world.setAttribute('transform',`translate(${960-lerp(960,cx,zoom)*z},${480-lerp(480,cy,zoom)*z}) scale(${z})`);
      box.setAttribute('opacity',select);label.forEach(e=>e.setAttribute('opacity',select));
      // Crédito permanece fora da transformação da foto.
      credit.forEach(e=>e.setAttribute('opacity','1'));
    });
  };

  R["motion-fluxo"] = k => {
    base(k,'A interface permite troca');
    k.svg(k.back,'<path d="M650,220 Q760,280 960,370 L960,790 H650 V420 Q720,340 600,290Z" fill="#b7dae1" stroke="#3b6b7d" stroke-width="5"/>'+
      '<path d="M1270,220 Q1160,280 960,370 L960,790 H1270 V420 Q1200,340 1320,290Z" fill="#e1c393" stroke="#8c693d" stroke-width="5"/>');
    text(k,760,260,k.P.nome_a||'Corrente A',28);text(k,1160,260,k.P.nome_b||'Corrente B',28);
    const seam=node(k,'path',{d:'M960,375 V785',fill:'none',stroke:'#496f70','stroke-width':3,'stroke-dasharray':'10 9'});
    const seed=k.rng(k.P.seed||11), n=k.P.particulas||32;
    const particles=Array.from({length:n},(_,i)=>{
      const side=i%2?1:-1,phase=seed(),dx=40+seed()*115;
      const e=node(k,'circle',{r:i===0?12:7,fill:side<0?'#eafaff':C.amber,stroke:side<0?C.blue:'#724421',
        'stroke-width':side<0?4:2,'data-origin':side<0?'a':'b','data-marker':i});
      return {e,side,phase,dx};
    });
    const vortex=node(k,'path',{d:'M850,530 C850,400 1100,400 1100,560 C1100,690 850,690 850,530',
      fill:'none',stroke:'#527c79','stroke-width':4,'stroke-dasharray':'12 10',opacity:0});
    k.frame(t=>{
      const mix=progress(k,t,'trocar',3.2), a=ev(k,'avancar'),dt=a===null?0:Math.max(0,t-a);
      particles.forEach(({e,side,phase,dx},i)=>{
        const u=(phase+dt*.095)%1,y=340+u*430;
        const cross=smooth((u-.18)/.55), x=960+side*dx*(1-2*mix*cross);
        e.setAttribute('cx',x);e.setAttribute('cy',y);e.setAttribute('data-x',x.toFixed(3));
      });
      vortex.setAttribute('opacity',mix*.8);seam.setAttribute('opacity',1-mix*.45);
    });
    text(k,1060,825,'Troca local • sem mistura instantânea',22,C.ink,k.overlay);
  };

  R["motion-comparacao"] = k => {
    base(k,'Uma condição muda por vez');
    const vertical=k.fmt==='vertical', cfg=vertical?[[960,330],[960,640]]:[[560,470],[1350,470]];
    const panels=cfg.map(([x,y],i)=>{
      const g=node(k,'g',{transform:`translate(${x},${y})`});
      const clipId='motion-panel-'+k.s.id+'-'+i,defs=node(k,'defs',{},g);
      const clip=node(k,'clipPath',{id:clipId},defs);
      node(k,'rect',{x:-270,y:-185,width:540,height:330},clip);
      g.setAttribute('clip-path',`url(#${clipId})`);
      node(k,'path',{d:'M-260,100 H260 M-180,88 v24 M0,88 v24 M180,88 v24',stroke:'#80948d','stroke-width':5,fill:'none'},g);
      const obstacle=node(k,'path',{d:'M-35,100 Q0,34 35,100',fill:'#9fa999'},g);
      const body=node(k,'g',{},g);
      node(k,'path',{d:'M-145,20 V-45 L-80,-85 H75 L140,-45 V20Z',fill:i?C.blue:'#c98a43',stroke:C.ink,'stroke-width':5},body);
      const springs=[-95,95].map(dx=>node(k,'path',{d:'',stroke:C.ink,'stroke-width':4,fill:'none'},g));
      const wheels=[-95,95].map(dx=>node(k,'circle',{cx:dx,cy:72,r:28,fill:'#223b48',stroke:'#e2e7db','stroke-width':7},g));
      text(k,x,y-120,i?(k.P.rotulo_b||'Mais amortecimento'):(k.P.rotulo_a||'Menos amortecimento'),27);
      return {body,springs,wheels,obstacle,g};
    });
    k.frame(t=>{
      const a=ev(k,'testar'),dt=a===null?-1:t-a;
      const obstacleX=dt<0?300:300-dt*460;
      panels.forEach((p,i)=>{
        const damping=i?(k.P.amortecimento_b||3):(k.P.amortecimento_a||.7);
        // Mesma geometria e relógio em A/B: a única variável é o decaimento.
        const body=[-95,95].reduce((sum,x)=>{
          const contact=(300-x-35)/460,u=dt-contact;
          return sum+(u>0?-24*Math.exp(-damping*u)*Math.sin(u*9):0);
        },0);
        p.body.setAttribute('transform',`translate(0,${body})`);
        p.obstacle.setAttribute('transform',`translate(${obstacleX},0)`);
        p.wheels.forEach((w,j)=>{
          const dx=(j?95:-95)-obstacleX,u=(dx+35)/70;
          const lift=dt>=0&&u>=0&&u<=1?132*u*(1-u):0;
          w.setAttribute('cy',72-lift);w.setAttribute('data-lift',lift.toFixed(4));
          p.springs[j].setAttribute('d',`M${j?95:-95},${body+12} v8 l-8,8 16,8 -16,8 8,${Math.max(3,28-lift-body)}`);
        });
        p.body.setAttribute('data-displacement',body.toFixed(4));
      });
    });
  };

  R["motion-escala"] = k => {
    base(k,'Do conjunto ao contato');
    k.svg(k.back,'<rect x="630" y="220" width="660" height="520" rx="40" fill="#d0dcd0" stroke="#829687" stroke-width="7"/>');
    const a=gear(k,850,480,150,C.light,12),b=gear(k,1112.5,480,112.5,C.blue,9);
    const mark=node(k,'circle',{cx:998,cy:480,r:28,fill:'none',stroke:'#c25232','stroke-width':6,opacity:0});
    text(k,1060,785,k.P.detalhe||'Dentes em contato',28,C.ink,k.overlay);
    k.frame(t=>{const begin=ev(k,'girar'),dt=begin===null?0:Math.max(0,t-begin);
      a.render(dt*24-3.75);b.render(-dt*24*150/112.5-5);mark.setAttribute('opacity',progress(k,t,'destacar',.4));});
  };

  R["motion-experimento"] = k => {
    base(k,'Uma ação produz uma consequência');
    k.svg(k.back,'<path d="M670,690 H1260 V735 H670Z" fill="#927b56" stroke="#514732" stroke-width="6"/>'+
      '<path d="M700,735 V990 M1230,735 V990" stroke="#514732" stroke-width="20"/>');
    const jar=node(k,'g',{});
    node(k,'path',{d:'M1015,495 V685 H1185 V495',fill:'#e8f5ef',stroke:C.ink,'stroke-width':6},jar);
    const water=node(k,'rect',{x:1020,y:680,width:160,height:0,fill:'#55adc8'},jar);
    const bottle=node(k,'g',{},k.front);
    node(k,'path',{d:'M-18,-55 V-25 L-37,0 V68 H37 V0 L18,-25 V-55Z',fill:'#8fc7d4',stroke:C.ink,'stroke-width':5},bottle);
    const cap=node(k,'rect',{x:-23,y:-65,width:46,height:14,rx:4,fill:'#c58546'},bottle);
    const stream=node(k,'path',{d:'',stroke:'#238eb6','stroke-width':9,'stroke-linecap':'round',fill:'none',opacity:0},k.front);
    const display=(t,hand)=>{
      const pick=progress(k,t,'pegar',.45),transport=progress(k,t,'transportar',1.3);
      const pour=progress(k,t,'verter',.65),done=progress(k,t,'concluir',.7);
      // Primeiro afasta do rosto na horizontal; só então eleva sobre o receptor.
      const target=[lerp(905,1050,transport),lerp(595,495,smooth((transport-.65)/.35))]; k.focus(target[0],target[1]);
      const h=hand||target,gx=lerp(905,h[0],pick),gy=lerp(595,h[1],pick),angle=-110*pour*(1-done);
      bottle.setAttribute('transform',`translate(${gx},${gy}) rotate(${angle}) translate(0,25)`);
      bottle.setAttribute('data-carried',pick.toFixed(3));
      cap.setAttribute('opacity',1-pour);
      const stop=ev(k,'concluir'),elapsed=ev(k,'verter')===null?0:Math.max(0,Math.min(t,stop===null?t:stop)-ev(k,'verter'));
      const amount=smooth(elapsed/1.8)*(k.P.quantidade||.65)*140;
      water.setAttribute('y',680-amount);water.setAttribute('height',amount);
      const a=angle*Math.PI/180,mx=gx+30*Math.sin(a),my=gy-30*Math.cos(a);
      stream.setAttribute('d',`M${mx},${my} Q1100,${my+25} 1100,${680-amount}`);
      stream.setAttribute('opacity',pour*(1-done));
      bottle.setAttribute('data-grip',`${gx.toFixed(3)},${gy.toFixed(3)}`);
      bottle.setAttribute('data-mouth',`${mx.toFixed(3)},${my.toFixed(3)}`);
    };
    k.frame(t=>display(t,null));k.afterGuide(t=>display(t,k.hand()));
    text(k,1140,830,'Nível recebido',26,C.ink,k.overlay);
  };

  R["motion-transicao"] = k => {
    base(k,'Uma forma conecta as duas vistas');
    const riverA=node(k,'path',{d:'',fill:'none',stroke:C.blue,'stroke-width':80,'stroke-linecap':'round'});
    const riverB=node(k,'path',{d:'',fill:'none',stroke:C.amber,'stroke-width':80,'stroke-linecap':'round'});
    const mark=node(k,'circle',{cx:960,cy:510,r:25,fill:C.paper,stroke:C.ink,'stroke-width':5});
    const origin=lines(k,960,805,k.P.origem||'Visão do percurso',680,30);
    const dest=lines(k,960,805,k.P.destino||'Modelo da confluência',680,30);
    k.frame(t=>{
      const u=progress(k,t,'transformar',1.6);
      const curve=(side)=>`M${960+side*280},${lerp(250,270,u)} Q${960+side*lerp(300,170,u)},${lerp(520,410,u)} 960,510 L960,745`;
      riverA.setAttribute('d',curve(-1));riverB.setAttribute('d',curve(1));
      mark.setAttribute('r',lerp(25,38,u));origin.forEach(e=>e.setAttribute('opacity',clamp(1-2*u)));dest.forEach(e=>e.setAttribute('opacity',clamp(2*u-1)));
      mark.setAttribute('data-progress',u.toFixed(4));
    });
  };
})();
