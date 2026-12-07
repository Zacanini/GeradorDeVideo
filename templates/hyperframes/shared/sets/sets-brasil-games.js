/* Modelos didáticos do lote Brasil/GTA. Não representam capturas de gameplay.
   Tempo absoluto, sem estado acumulado: cada quadro pode ser solicitado isoladamente. */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const clamp = x => Math.max(0, Math.min(1, x));
  const ev = (k, name) => (k.events.find(e => e.do === name) || {}).t;
  const prog = (t, start, dur = 1.2) => start == null ? 0 : clamp((t - start) / dur);
  const label = (k, x, y, text, color = '#ffffff', size = 40) => k.svg(k.mid,
    D.text(x, y, size, text, { fill: color, font: 'Arial, sans-serif', extra: 'stroke="#102237" stroke-width="8" paint-order="stroke" stroke-linejoin="round"' }));
  const board = (k, title, ground = '#263a4c') => {
    k.sky(['#101d30', '#253e59'], ground, 870);
    k.svg(k.back, '<rect x="630" y="130" width="700" height="680" rx="32" fill="#152b40" stroke="#5cc8dc" stroke-width="5"/>');
    label(k, 980, 210, title, '#8be6ed', 38);
  };
  const car = (k, color = '#f9cc54', police = false) => k.svg(k.mid,
    `<g><path d="M-100,0 L-82,-38 L-40,-42 L-10,-78 L58,-78 L90,-38 L118,-28 L124,16 L-100,16Z" fill="${color}" stroke="#102237" stroke-width="5"/>
    <path d="M-22,-68 L16,-68 L16,-40 L-48,-40Z M27,-68 L50,-68 L76,-40 L27,-40Z" fill="#8bd8eb" stroke="#102237" stroke-width="3"/>
    <circle cx="-56" cy="18" r="24" fill="#172536" stroke="#b8ccd7" stroke-width="8"/><circle cx="81" cy="18" r="24" fill="#172536" stroke="#b8ccd7" stroke-width="8"/>
    ${police ? '<rect x="1" y="-91" width="23" height="13" fill="#ef6262"/><rect x="24" y="-91" width="23" height="13" fill="#60acff"/>' : ''}</g>`);

  R["confluencia-rio"] = k => {
    const mode=k.P.mode||'sedimentos';
    k.sky(['#8dcca8','#cce4b0'], '#37684e', 860);
    k.svg(k.back, '<path d="M630,150 Q780,280 980,440 L980,820 L680,820 L680,490 Q740,380 560,290Z" fill="#293e45" stroke="#173c37" stroke-width="6"/><path d="M1330,150 Q1180,310 980,440 L980,820 L1280,820 L1280,490 Q1210,380 1390,290Z" fill="#cda86a" stroke="#775c35" stroke-width="6"/>');
    label(k, 765, 270, 'NEGRO');label(k, 1170, 270, 'SOLIMÕES');
    const seam=k.svg(k.mid,'<path d="M980,440 C920,550 1040,650 980,810" fill="none" stroke="#e6e1b0" stroke-width="7" stroke-dasharray="12 12"/>');
    const dots=Array.from({length:22},(_,i)=>k.svg(k.mid,`<circle r="${5+i%3}" fill="#ebca8e" stroke="#735e3b" stroke-width="2"/>`));
    const flow=[-1,1].map(side=>k.svg(k.mid,`<path d="M${980+side*135},490 v150 m-20,-24 20,24 20,-24" fill="none" stroke="${side<0?'#bce9e9':'#fff0b6'}" stroke-width="12"/>`));
    const properties=[['Temperatura','temperatura'],['Densidade','densidade'],['Velocidade','fluxo']].map(([name,action],i)=>({action,e:k.svg(k.mid,`<g opacity="0"><rect x="650" y="${370+i*115}" width="660" height="94" rx="18" fill="#173a49" stroke="#d9e8cb" stroke-width="3"/>${D.text(980,433+i*115,44,name,{fill:'#fff',font:'Arial, sans-serif'})}</g>`)}));
    const swirl=k.svg(k.mid,'<path d="M900,600 C1120,480 1140,780 950,740 C830,710 900,580 1010,650" fill="none" stroke="#b8d9c2" stroke-width="10" stroke-dasharray="20 14" opacity="0"/>');
    k.frame(t=>{
      const a=prog(t,ev(k,'misturar'),4);seam.setAttribute('opacity',String(1-a*.85));
      dots.forEach((d,i)=>{const f=((t-k.t0)*.14+i/22)%1; const y=350+f*440;
        const x=1050+Math.sin(i*1.9)*65+Math.sin(f*15+i)*110*a;
        d.setAttribute('cx',x);d.setAttribute('cy',y);d.setAttribute('opacity',String(ev(k,'sedimentos')==null||t>=ev(k,'sedimentos')?1:.15));});
      flow.forEach((e,i)=>{e.setAttribute('opacity',String(mode==='propriedades'?0:prog(t,ev(k,'fluxo'))));e.setAttribute('transform',`translate(0,${((t-k.t0)*(i?25:16))%38})`);});
      properties.forEach(p=>p.e.setAttribute('opacity',String(mode==='propriedades'?prog(t,ev(k,p.action),.3):0)));
      swirl.setAttribute('opacity',String(mode==='mistura'?a:0));
    });
    label(k,980,330,mode==='propriedades'?'Propriedades diferentes':mode==='mistura'?'Turbulência troca água':'Partículas em suspensão', '#ffffff',38);
  };

  R["dunas-lagoas"] = k => {
    k.sky(['#60b5d3','#dfedcd'],'#e4cf8b',850);
    const dunes=k.svg(k.back,'<g><circle cx="1210" cy="190" r="60" fill="#fff1a2"/><path d="M510,530 Q710,280 950,500 Q1180,250 1430,520 L1500,1000 L480,1000Z" fill="#f5e9c5" stroke="#b5a375" stroke-width="5"/></g>');
    const lagoon=k.svg(k.mid,'<ellipse cx="980" cy="670" rx="230" ry="80" fill="#43c6cd" stroke="#287b91" stroke-width="7"/>');
    const rain=Array.from({length:25},(_,i)=>k.svg(k.mid,'<path d="M0,0 l-7,24" stroke="#2783b5" stroke-width="5"/>'));
    const grains=Array.from({length:18},()=>k.svg(k.mid,'<path d="M0,0 l28,-5" stroke="#a48e50" stroke-width="3"/>'));
    const vapor=Array.from({length:5},()=>k.svg(k.mid,'<path d="M0,0 q-14,-25 0,-50 t0,-50" fill="none" stroke="#4d9fa5" stroke-width="5" opacity="0"/>'));
    k.svg(k.front,'<path d="M480,940 Q760,750 1040,890 Q1220,790 1460,930 L1500,1300 L400,1300Z" fill="#e6ce91" stroke="#ad9966" stroke-width="5"/>');
    k.frame(t=>{const wet=ev(k,'encher')==null?.65:prog(t,ev(k,'encher'),2);const dry=prog(t,ev(k,'secar'),3);
      lagoon.setAttribute('rx',String(20+210*wet*(1-dry*.9)));lagoon.setAttribute('ry',String(10+70*wet*(1-dry*.9)));
      vapor.forEach((n,i)=>{n.setAttribute('transform',`translate(${840+i*65},${630-((t-k.t0)*20+i*18)%90})`);n.setAttribute('opacity',String(dry*.65));});
      dunes.setAttribute('transform',`translate(${60*prog(t,ev(k,'mover'),3)},0)`);
      rain.forEach((n,i)=>{const f=((t-k.t0)*.7+i*.17)%1;n.setAttribute('transform',`translate(${690+i%7*90},${190+f*340})`);n.setAttribute('opacity',String(ev(k,'chover')!=null&&t>=ev(k,'chover')&&!dry?.75:0));});
      grains.forEach((n,i)=>{const f=((t-k.t0)*.24+i*.11)%1;n.setAttribute('transform',`translate(${620+f*720},${520+i%6*32})`);n.setAttribute('opacity',String(ev(k,'vento')!=null&&t>=ev(k,'vento')?.8:0));});});
    label(k,980,230,'Chuva • vento • areia', '#ffffff',36);
  };

  R["urbanismo-piloto"] = k => {
    board(k,'Dois eixos, uma cidade','#53624c');
    const context=k.has('quadras')||k.has('monumental');
    const axis=k.svg(k.mid,'<path d="M980,310 L980,730 M730,520 L1230,520" fill="none" stroke="#f7e9ba" stroke-width="12" stroke-dasharray="940" stroke-dashoffset="940"/>');
    const curve=k.svg(k.mid,'<path d="M760,330 Q1160,520 760,720" fill="none" stroke="#56d0e2" stroke-width="14" stroke-dasharray="600" stroke-dashoffset="600"/>');
    const blocks=Array.from({length:12},(_,i)=>k.svg(k.mid,`<rect x="${790+(i%2)*110}" y="${330+Math.floor(i/2)*65}" width="70" height="36" rx="5" fill="#8cc99e" stroke="#132e27" stroke-width="3" opacity="0"/>`));
    const buildings=k.svg(k.mid,'<g opacity="0"><rect x="1000" y="440" width="80" height="36" fill="#f4cf6b"/><rect x="1110" y="440" width="70" height="36" fill="#f4cf6b"/><path d="M1180,520 h60 v-80 h-30 v80" fill="#f4cf6b" stroke="#fff3c2" stroke-width="4"/></g>');
    k.frame(t=>{axis.setAttribute('stroke-dashoffset',String(940*(1-(context&&!k.has('eixos')?1:prog(t,ev(k,'eixos'))))));curve.setAttribute('stroke-dashoffset',String(600*(1-(context&&!k.has('curvar')?1:prog(t,ev(k,'curvar'))))));blocks.forEach((n,i)=>n.setAttribute('opacity',String(prog(t,ev(k,'quadras'),.9+i*.12))));buildings.setAttribute('opacity',String(prog(t,ev(k,'monumental'))));});
    label(k,980,255,'Diagrama do traçado', '#ffffff',30);
  };

  R["oficina-jogo"] = k => {
    board(k,'Física em camadas');
    k.svg(k.back,'<path d="M680,690 H1280 M700,745 H1250" stroke="#778a9d" stroke-width="7"/><path d="M700,720 H1250" stroke="#f1cf65" stroke-width="4" stroke-dasharray="30 25"/>');
    const vehicle=car(k); const arrow=k.svg(k.mid,'<g opacity="0"><path d="M980,430 v-75 m-20,25 20,-25 20,25 M980,650 v70 m-20,-25 20,25 20,-25 M780,550 H690 m24,-20 -24,20 24,20 M1190,550 H1280 m-24,-20 24,20 -24,20" stroke="#ff8d70" stroke-width="9" fill="none"/></g>');
    const suspension=k.svg(k.mid,'<path d="M840,575 l14,-15 14,30 14,-30 14,30 14,-15 M1090,575 l14,-15 14,30 14,-30 14,30 14,-15" stroke="#65dfc6" stroke-width="6" fill="none" opacity="0"/>');
    const tireLabel=label(k,980,330,'Modelo ilustrativo','#ffffff',32);
    const puncture=label(k,980,780,'Pneu danificado → muda a resposta','#ffd477',34);
    k.frame(t=>{const move=prog(t,ev(k,'rodar'),3),hit=prog(t,ev(k,'impacto'),.5),flat=prog(t,ev(k,'pneus'));
      vehicle.setAttribute('transform',`translate(${960+move*25-hit*40},${585+Math.sin((t-k.t0)*5)*3+Math.sin(hit*Math.PI)*22+flat*10}) scale(1.5) rotate(${flat*3})`);
      arrow.setAttribute('opacity',String(prog(t,ev(k,'forcas'))));suspension.setAttribute('opacity',String(prog(t,ev(k,'suspensao'))));
      suspension.setAttribute('transform',`translate(0,${-10*Math.sin((t-k.t0)*4)*prog(t,ev(k,'suspensao'))})`);puncture.setAttribute('opacity',String(flat));tireLabel.setAttribute('opacity','1');});
    label(k,980,255,'O desenho explica o mecanismo','#d2e1ee',30);
  };

  R["aviao-jogo"] = k => {
    board(k,k.P.mode==='clima'?'O ambiente altera a resposta':'Forças e comandos no avião');
    const plane=k.svg(k.mid,'<g><path d="M720,540 L1180,510 L1250,540 L1170,565 L730,580Z" fill="#f1ede1" stroke="#102237" stroke-width="5"/><path d="M940,530 L850,380 L920,380 L1060,550 M1030,560 L925,690 L860,690 L940,560" fill="#a0c8d8" stroke="#102237" stroke-width="5"/><path d="M1150,515 L1160,450 L1190,450 L1220,525" fill="#a0c8d8" stroke="#102237" stroke-width="5"/></g>');
    const lift=k.svg(k.mid,'<g opacity="0"><path d="M990,490 V340 m-24,24 24,-24 24,24" stroke="#7ee4c7" stroke-width="10" fill="none"/></g>');
    const thrust=k.svg(k.mid,'<g opacity="0"><path d="M840,540 H690 m24,-24 -24,24 24,24" stroke="#f6cc63" stroke-width="10" fill="none"/></g>');
    const rotor=k.svg(k.mid,'<path d="M715,485 V610" stroke="#9bd9f0" stroke-width="12" stroke-linecap="round" opacity="0"/>');
    const control=k.svg(k.mid,'<path d="M1165,455 L1188,455 L1212,518 L1185,515Z" fill="#e88777" opacity="0"/>');
    const weather=k.svg(k.mid,'<g opacity="0"><path d="M720,350 q80,-45 160,0 t160,0 t160,0 M720,400 q80,-45 160,0 t160,0 t160,0" fill="none" stroke="#9dd8ee" stroke-width="9" stroke-dasharray="28 14"/></g>');
    const damage=k.svg(k.mid,'<path d="M885,405 l25,18 -30,14 26,18" fill="none" stroke="#ef725d" stroke-width="12" opacity="0"/>');
    label(k,980,255,'Modelo ilustrativo','#ffffff',30);
    k.frame(t=>{const a=prog(t,ev(k,'sustentar')),b=prog(t,ev(k,'propulsao')),c=prog(t,ev(k,'controle')),w=prog(t,ev(k,'vento'));
      plane.setAttribute('transform',`translate(0,${Math.sin((t-k.t0)*1.4)*4}) rotate(${w*Math.sin((t-k.t0)*4)*5} 980 540)`);
      weather.setAttribute('opacity',String(w));weather.setAttribute('transform',`translate(${Math.sin(t*2)*12},0)`);damage.setAttribute('opacity',String(prog(t,ev(k,'danos'))));
      lift.setAttribute('opacity',String(a));thrust.setAttribute('opacity',String(b));rotor.setAttribute('opacity',String(b));rotor.setAttribute('transform',`rotate(${Math.sin((t-k.t0)*18)*65} 715 545)`);control.setAttribute('opacity',String(c));});
  };

  R["perseguicao-jogo"] = k => {
    const mode=k.P.mode||'bloqueio';
    const titles={bloqueio:'Fechar a próxima saída',cerco:'Reduzir as rotas de fuga',pneus:'Atacar a mobilidade',unidades:'Aumentar a pressão',pedestre:'Perseguição a pé'};
    board(k,titles[mode]||titles.bloqueio);
    label(k,980,270,'Esquema explicativo', '#ffffff',38);
    k.svg(k.back,'<path d="M720,330 V720 M920,330 V720 M1160,330 V720 M680,400 H1290 M680,620 H1290" stroke="#576878" stroke-width="70"/><path d="M720,330 V720 M920,330 V720 M1160,330 V720 M680,400 H1290 M680,620 H1290" stroke="#efda9d" stroke-width="3" stroke-dasharray="18 18"/>');
    const route=k.svg(k.mid,'<path d="M720,680 V400 H1160 V590" fill="none" stroke="#55dfca" stroke-width="10" stroke-dasharray="950" stroke-dashoffset="950"/>');
    const icon=(color,police=false)=>mode==='pedestre'?`<g><circle cy="-40" r="14" fill="${color}" stroke="#102237" stroke-width="4"/><path d="M0,-24 V12 M0,-10 l-17,12 M0,-10 l17,12 M0,12 l-13,20 M0,12 l13,20" fill="none" stroke="${color}" stroke-width="9" stroke-linecap="round"/></g>`:`<g><rect x="-17" y="-28" width="34" height="56" rx="8" fill="${color}" stroke="#142337" stroke-width="4"/>${police?'<path d="M-15,-4 H0" stroke="#ed6969" stroke-width="9"/><path d="M0,-4 H15" stroke="#56aaff" stroke-width="9"/>':''}</g>`;
    const driver=k.svg(k.mid,icon('#f8ca53'));
    const cops=[0,1,2].map(()=>k.svg(k.mid,icon('#e4edf2',true)));
    const block=k.svg(k.mid,'<path d="M1090,620 H1240" stroke="#ff775a" stroke-width="24" stroke-dasharray="18 12" opacity="0"/>');
    const wheel=k.svg(k.mid,'<g opacity="0"><rect x="1000" y="540" width="270" height="230" rx="20" fill="#102337" stroke="#8bd5e6" stroke-width="4"/><ellipse cx="1135" cy="640" rx="75" ry="75" fill="#233b4d" stroke="#f6cc63" stroke-width="12"/><circle cx="1135" cy="640" r="20" fill="#a9c1ce"/></g>');
    const tire=wheel.querySelector('ellipse');
    const status=label(k,980,780,'Jogador · rota verde · polícia','#fff',34);
    const point=a=>a<.30?[720,680-280*a/.30]:a<.76?[720+440*(a-.30)/.46,400]:[1160,400+190*(a-.76)/.24];
    k.frame(t=>{
      const chase=prog(t,ev(k,'perseguir'),4.4),blocked=prog(t,ev(k,'bloquear'),.5),surround=prog(t,ev(k,'cercar'),1.1),flat=prog(t,ev(k,'pneus'),1.3),giveup=prog(t,ev(k,'despistar'),1.1),more=prog(t,ev(k,'intensificar'),1.5);
      const a=Math.min(chase,blocked||flat?.9:1),p=point(a);driver.setAttribute('transform',`translate(${p})`);
      cops.forEach((cop,i)=>{let q=point(Math.max(0,(giveup?Math.min(chase,.48):chase)-.14-i*.14));
        if(mode==='cerco'&&i===1)q=[1280-120*surround,620];
        if(mode==='cerco'&&i===2)q=[1160,720-80*surround];
        cop.setAttribute('transform',`translate(${q[0]-25},${q[1]+25})`);
        cop.setAttribute('opacity',String(i===0?1:mode==='cerco'?surround:more));});
      route.setAttribute('stroke-dashoffset',String(950*(1-a)));block.setAttribute('opacity',String(blocked));
      wheel.setAttribute('opacity',String(flat));tire.setAttribute('ry',String(75-42*flat));
      status.textContent=giveup?'O agente para; a fuga continua':flat?'Pneu destacado · mobilidade reduzida':more?'Mais unidades entram na perseguição':'Jogador · rota verde · polícia';
    });
  };

  R["rotinas-jogo"] = k => {
    const mode=k.P.mode||'rua';
    k.sky(['#8bd5e6','#e7e7cf'],'#748280',880);
    k.svg(k.back,'<rect x="630" y="240" width="200" height="390" fill="#d1a789" stroke="#293f42" stroke-width="6"/><rect x="1070" y="180" width="240" height="450" fill="#91adb2" stroke="#293f42" stroke-width="6"/><path d="M640,660 H1310" stroke="#dbe2dc" stroke-width="65"/><path d="M650,770 H1300" stroke="#f7d368" stroke-width="5" stroke-dasharray="40 28"/>');
    const people=Array.from({length:4},(_,i)=>k.svg(k.mid,`<g><circle cy="-100" r="18" fill="${['#f4c591','#d9a16d','#f5d6bd','#b87d57'][i]}" stroke="#25343e" stroke-width="4"/><path d="M0,-80 v45 M0,-65 l-24,25 M0,-65 l24,25 M0,-35 l-20,35 M0,-35 l20,35" fill="none" stroke="${['#357ca9','#b24960','#7566b1','#3b8660'][i]}" stroke-width="10" stroke-linecap="round"/></g>`));
    const door=k.svg(k.mid,'<g><rect x="1120" y="440" width="95" height="180" fill="#4e6972" stroke="#1f3c4b" stroke-width="7"/><circle cx="1138" cy="535" r="8" fill="#f6cc63"/></g>');
    const arm=k.svg(k.mid,'<path d="M1090,550 L1138,535" fill="none" stroke="#f4c591" stroke-width="12" stroke-linecap="round" opacity="0"/>');
    const step=label(k,980,340,'1 · Aproximar','#ffe6a3',46);
    k.frame(t=>{const d=t-k.t0,walk=prog(t,ev(k,'caminhar'),1.8),reach=prog(t,ev(k,'alcancar'),.5),open=prog(t,ev(k,'porta'),1.4);
      people.forEach((n,i)=>{
        const x=mode==='porta'?800+280*walk+140*open:745+i*142+Math.sin(d*.8+i)*28*walk;
        n.setAttribute('transform',`translate(${x},${650+(mode==='porta'?0:i%2*35)}) rotate(${Math.sin(d*4+i)*3*walk*(1-open)})`);
        n.setAttribute('opacity',String(mode==='porta'?(i===0?1-open*.75:0):1));});
      door.querySelector('rect').setAttribute('width',String(95-65*open));
      arm.setAttribute('opacity',String(mode==='porta'?reach*(1-open):0));
      step.textContent=prog(t,ev(k,'resumir'))?'1 + 2 + 3: uma ação contínua':open?'3 · Atravessar':reach?'2 · Alcançar a maçaneta':'1 · Aproximar';
      step.setAttribute('opacity',mode==='porta'?'1':'0');
    });
    label(k,980,200,mode==='porta'?'Uma ação, várias etapas':'Gestos constroem uma cidade', '#ffffff',37);
    label(k,980,260,'Reconstituição didática','#ffffff',34);
  };

  R["clima-jogo"] = k => {
    board(k,'O clima ficou parado?');
    const sun=k.svg(k.mid,'<g><circle cx="980" cy="380" r="65" fill="#f5d565"/><path d="M980,280 V250 M980,480 V510 M880,380 H850 M1080,380 H1110" stroke="#f5d565" stroke-width="12"/></g>');
    const cloud=k.svg(k.mid,'<g opacity="0"><path d="M780,450 a60,60 0 0 1 30,-110 a90,90 0 0 1 165,-25 a80,80 0 0 1 130,120Z" fill="#b0c7d8" stroke="#526a87" stroke-width="6"/></g>');
    const drops=Array.from({length:12},(_,i)=>k.svg(k.mid,'<path d="M0,0 l-10,34" stroke="#62c8ef" stroke-width="6"/>'));
    const freeze=label(k,980,690,'TEMPO PARADO','#ffd577',42);const fixed=label(k,980,745,'ATUALIZAÇÃO','#7be3c5',40);
    k.frame(t=>{const a=prog(t,ev(k,'atualizar'));sun.setAttribute('opacity',String(1-a*.7));cloud.setAttribute('opacity',String(a));freeze.setAttribute('opacity',String(1-a));fixed.setAttribute('opacity',String(a));drops.forEach((n,i)=>{const f=((t-k.t0)*.6+i*.17)%1;n.setAttribute('transform',`translate(${800+i%6*65},${455+f*160})`);n.setAttribute('opacity',String(a));});});
    label(k,980,270,'Reconstituição do problema','#ffffff',29);
  };

  R["regioes-jogo"] = k => {
    board(k,'Um guia de Leonida');
    const rows=[['VICE CITY','#f894b8'],['LEONIDA KEYS','#68d7df'],['GRASSRIVERS','#83b58b'],['PORT GELLHORN','#c8b39a'],['AMBROSIA','#d7ad70'],['MOUNT KALAGA','#a4b9d5']];
    const nodes=rows.map(([name,color],i)=>{const y=315+i*70;const g=k.svg(k.mid,`<g opacity="0"><circle cx="735" cy="${y}" r="17" fill="${color}"/><path d="M765,${y} H1200" stroke="${color}" stroke-width="3"/>${D.text(980,y-10,32,name,{fill:'#fff',font:'Arial, sans-serif',extra:'stroke="#14283f" stroke-width="5" paint-order="stroke"'})}</g>`);return g;});
    k.frame(t=>{const start=ev(k,'visitar'),highlight=prog(t,ev(k,'destacar'),3);nodes.forEach((n,i)=>{n.setAttribute('opacity',String(start==null?.75:.75+.25*prog(t,start+i*.45,.6)));n.setAttribute('transform',`translate(${highlight?Math.sin(highlight*Math.PI)*10*(i%2?1:-1):0},0)`);});});
    label(k,980,265,'Guia esquemático • sem escala','#ffffff',27);
  };
})();
