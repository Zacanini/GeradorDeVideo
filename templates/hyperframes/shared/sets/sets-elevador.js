/* Cabine de elevador (física da queda): descida, queda livre com flutuação, pulo contra o teto e parada brusca.
   Modelo ilustrativo e normalizado (não é medição). Tempo absoluto: cada quadro é função pura de t, sem estado
   acumulado, para que qualquer instante possa ser renderizado sozinho. Palito desenhado aqui dentro da cabine
   (o apresentador do roteiro fica fora de quadro neste cenário; ver `spots.frente` no catálogo). */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const INK = '#0b121b';
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const smooth = (x) => { const u = clamp(x); return u * u * (3 - 2 * u); };
  const lerp = (a, b, u) => a + (b - a) * u;
  const ev = (k, n) => { const e = k.events.find((e) => e.do === n); return e ? e.t : null; };

  // Geometria do mundo 1920x1080 (o vertical mostra x 660..1260): cabine estreita para sobrar poço visível.
  const CX = 960, CL = 720, CR = 1200, WALL = 20, ROOF = 215, CEIL = 250, FLOOR = 760, BASE = 795;
  const SC = 2.0;                 // escala do Palito (1 unidade local = 2 px do mundo)
  const V1 = 230, VMAX = 1250, ACC = 420;   // px/s do mundo: cruzeiro, teto visual e aceleração da queda
  const T_LEAD = 0.2, T_FLY = 0.55;         // pulo: preparo e voo até o teto (contato = pular + 750 ms)
  const T_SLAM = 0.14;                      // tempo visual da parada (relativo ao corpo solto)

  // ── rig do Palito: traço claro com contorno escuro e cabeça redonda, mesma linguagem do apresentador ─────────
  function ik(o, tgt, l1, l2, side) {
    let dx = tgt[0] - o[0], dy = tgt[1] - o[1], d = Math.hypot(dx, dy);
    const dmax = l1 + l2 - 0.01;
    if (d > dmax) { dx *= dmax / d; dy *= dmax / d; d = dmax; }
    d = Math.max(d, 0.01);
    const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)), ux = dx / d, uy = dy / d;
    return { j: [o[0] + ux * a - uy * h * side, o[1] + uy * a + ux * h * side], e: [o[0] + dx, o[1] + dy] };
  }
  const mid2 = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const soft = (a, j, b, q = 0.75) => { const m = mid2(a, b); return [lerp(j[0], 2 * j[0] - m[0], q), lerp(j[1], 2 * j[1] - m[1], q)]; };
  const pt = (a) => a[0].toFixed(1) + ',' + a[1].toFixed(1);
  const mixP = (a, b, u) => ({
    fl: [lerp(a.fl[0], b.fl[0], u), lerp(a.fl[1], b.fl[1], u)], fr: [lerp(a.fr[0], b.fr[0], u), lerp(a.fr[1], b.fr[1], u)],
    hl: [lerp(a.hl[0], b.hl[0], u), lerp(a.hl[1], b.hl[1], u)], hr: [lerp(a.hr[0], b.hr[0], u), lerp(a.hr[1], b.hr[1], u)],
    lean: lerp(a.lean, b.lean, u),
  });
  // Poses (unidades locais, quadril na origem, y para baixo; pés/mãos são alvos de IK de dois ossos).
  const STAND = (h) => ({ fl: [-14, h], fr: [14, h], hl: [-31, 3], hr: [31, 3], lean: 0 });
  const FLOAT = { fl: [-34, 40], fr: [30, 48], hl: [-56, -66], hr: [54, -58], lean: 0 };
  const TUCK = { fl: [-30, 28], fr: [30, 28], hl: [-26, -12], hr: [26, -12], lean: 0 };
  const STRETCH = { fl: [-5, 54], fr: [5, 54], hl: [-14, 14], hr: [14, 14], lean: 0 };
  const HIT = { fl: [-16, 44], fr: [16, 44], hl: [-22, -62], hr: [22, -62], lean: 0 };
  const FLAT = { fl: [-46, 22], fr: [46, 22], hl: [-52, 6], hr: [52, 6], lean: 0 };
  const STAND_H = 51, FLAT_H = 22, FLOAT_Y = 560, CEIL_Y = CEIL + 83.4 * SC;

  R["elevador-cabine"] = (k) => {
    const P = k.P, T = { d: ev(k, 'descer'), s: ev(k, 'soltar'), v: ev(k, 'vetor'), j: ev(k, 'pular'), p: ev(k, 'parada') };
    const KMH = Number.isFinite(+P.velocidade) && +P.velocidade > 0 ? +P.velocidade : 87;
    const IMPACTO = String(P.rotulo_impacto || 'IMPACTO').slice(0, 12);
    k.sky(['#0d1620', '#16222e'], '#16222e', 900);
    k.svg(k.back, `<rect x="-400" y="-700" width="2720" height="2600" fill="#16222e"/>`);

    // ── velocidade e distância do poço: funções puras de t ──
    const v0 = (t) => (T.d == null ? V1 : V1 * smooth((t - T.d) / 1.0));
    const speed = (t) => {
      if (T.p != null && t >= T.p) return 0;
      if (T.s != null && t >= T.s) return Math.min(VMAX, v0(T.s) + ACC * (t - T.s));
      return v0(t);
    };
    const dist = (t) => {
      const end = T.p != null ? Math.min(t, T.p) : t; let s = 0; const h = 1 / 60;
      for (let u = k.t0; u < end; u += h) { const w = Math.min(h, end - u); s += speed(u + w / 2) * w; }
      return s;
    };
    const DIST_S = T.s != null ? dist(T.s) : 0, DIST_P = T.p != null ? dist(T.p) : 0;
    const cabinDY = (t) => {   // rebote da cabine nas molas depois da parada (para cima = negativo)
      if (T.p == null || t < T.p) return 0;
      const u = t - T.p; return -16 * Math.exp(-5 * u) * Math.abs(Math.sin(9 * u));
    };

    // ── poço: faixas de pavimento, trilhos com parafusos, riscos de velocidade ──
    const M = 1980, bands = [];
    for (let i = 0; i < 6; i++) bands.push(k.svg(k.back, `<g><rect x="-400" y="0" width="2720" height="34" fill="#243546"/><rect x="-400" y="34" width="2720" height="6" fill="#0f1822"/>` +
      `<rect x="500" y="40" width="150" height="190" fill="#1d2d3c" stroke="#33495e" stroke-width="5"/><rect x="1270" y="40" width="150" height="190" fill="#1d2d3c" stroke="#33495e" stroke-width="5"/></g>`));
    const rails = k.svg(k.mid, `<g><rect x="689" y="-700" width="14" height="2600" fill="#6c7f90" stroke="${INK}" stroke-width="4"/><rect x="1217" y="-700" width="14" height="2600" fill="#6c7f90" stroke="${INK}" stroke-width="4"/></g>`);
    const bolts = Array.from({ length: 22 }, () => k.svg(k.mid, `<g><rect x="684" y="0" width="24" height="9" rx="3" fill="#cfd8df" stroke="${INK}" stroke-width="2"/><rect x="1212" y="0" width="24" height="9" rx="3" fill="#cfd8df" stroke="${INK}" stroke-width="2"/></g>`));
    const rnd = k.rng(7), streakX = [668, 682, 1238, 1252, 330, 470, 560, 1370, 1470, 1590, 250, 1680];
    const streaks = streakX.map((x) => ({ x, ph: rnd() * 1800, e: k.svg(k.mid, `<path d="M${x},0 v1" stroke="#a9bfd0" stroke-width="4" stroke-linecap="round" opacity="0"/>`) }));

    // ── cabo: preso na cabine até soltar; depois o cabo solto recua e sobra um toco desfiado ──
    const cableUp = k.svg(k.mid, `<g><path class="o" d="M${CX},${ROOF - 20} V-700" stroke="${INK}" stroke-width="20" fill="none"/><path class="i" d="M${CX},${ROOF - 20} V-700" stroke="#c4ccd3" stroke-width="12" fill="none"/>` +
      `<path class="d" d="M${CX},${ROOF - 20} V-700" stroke="#6d7983" stroke-width="12" stroke-dasharray="5 21" fill="none"/></g>`);
    const fray = (dir) => `<g class="fr"><path d="M0,0 c-9,${-12 * dir} -17,${-14 * dir} -24,${-36 * dir} M0,0 c1,${-16 * dir} 3,${-26 * dir} -2,${-42 * dir} M0,0 c9,${-12 * dir} 19,${-14 * dir} 26,${-30 * dir}" stroke="${INK}" stroke-width="7" fill="none" stroke-linecap="round"/>` +
      `<path d="M0,0 c-9,${-12 * dir} -17,${-14 * dir} -24,${-36 * dir} M0,0 c1,${-16 * dir} 3,${-26 * dir} -2,${-42 * dir} M0,0 c9,${-12 * dir} 19,${-14 * dir} 26,${-30 * dir}" stroke="#c4ccd3" stroke-width="3.5" fill="none" stroke-linecap="round"/></g>`;
    const frayUp = k.svg(k.mid, `<g opacity="0">${fray(-1)}</g>`);      // ponta do cabo solto (fios para baixo)
    const stub = k.svg(k.mid, `<g opacity="0"><path d="M${CX},${ROOF - 20} V${ROOF - 82}" stroke="${INK}" stroke-width="20" fill="none"/><path d="M${CX},${ROOF - 20} V${ROOF - 82}" stroke="#c4ccd3" stroke-width="12" fill="none"/></g>`);
    const frayStub = k.svg(k.mid, `<g opacity="0">${fray(1)}</g>`);   // toco preso à cabine (fios para cima)
    const sparks = k.svg(k.mid, `<g opacity="0">${D.rays(0, 0, 18, 70, 12, '#ffd84a', 7)}</g>`);

    // ── fundo do poço: laje, molas e a distância que falta até a parada ──
    const pit = T.p != null ? k.svg(k.mid, `<g><rect x="-400" y="0" width="2720" height="700" fill="#2a3642" stroke="${INK}" stroke-width="6"/><rect x="-400" y="0" width="2720" height="12" fill="#52677a"/></g>`) : null;
    const springs = T.p != null ? [860, 1060].map((x) => ({ x, e: k.svg(k.mid, `<path d="" stroke="#e8b341" stroke-width="9" fill="none" stroke-linejoin="round" stroke-linecap="round"/>`) })) : [];

    // ── cabine (recorte lateral): fundo, itens, Palito e estrutura ──
    const cab = k.svg(k.mid, '<g></g>');
    k.svg(cab, `<rect x="${CL + WALL}" y="${CEIL}" width="${CR - CL - 2 * WALL}" height="${FLOOR - CEIL}" fill="#34495c"/>` +
      Array.from({ length: 3 }, (_, i) => `<path d="M${CL + WALL + 110 * (i + 1)},${CEIL} V${FLOOR}" stroke="#2a3c4c" stroke-width="5"/>`).join('') +
      `<path d="M${CL + WALL},530 H${CR - WALL}" stroke="#d3dde4" stroke-width="12" stroke-linecap="round"/><path d="M${CL + WALL + 30},530 V560 M${CR - WALL - 30},530 V560" stroke="#d3dde4" stroke-width="9"/>` +
      `<rect x="${CX - 110}" y="${CEIL}" width="220" height="14" fill="#fff3b0" stroke="${INK}" stroke-width="3"/>` +
      `<rect x="${CL + WALL + 38}" y="${CEIL + 26}" width="104" height="48" rx="6" fill="#06090d" stroke="#5d7384" stroke-width="3"/>`);
    const led = k.svg(cab, D.text(CL + WALL + 90, CEIL + 62, 38, '10', { fill: '#ff6a3d', font: 'Arial, sans-serif', extra: 'font-weight="700"' }));

    const ITEMS = [
      { rest: [800, FLOOR - 24], flt: [815, 560], spin: 38, rot: -8, svg: `<circle r="24" fill="#e0402f" stroke="${INK}" stroke-width="4"/><path d="M0,-22 q4,-12 12,-14" stroke="${INK}" stroke-width="4" fill="none"/><path d="M-9,-8 q-5,5 -2,12" stroke="#fff" stroke-width="4" opacity="0.5" fill="none"/>` },
      { rest: [872, FLOOR - 24], flt: [800, 660], spin: -52, rot: 10, svg: `<path d="M-20,-22 h40 v40 a6,6 0 0 1 -6,6 h-28 a6,6 0 0 1 -6,-6z" fill="#f4efe0" stroke="${INK}" stroke-width="4"/><path d="M20,-12 h10 a10,10 0 0 1 0,20 h-10" fill="none" stroke="${INK}" stroke-width="4"/><rect x="-18" y="-20" width="36" height="9" fill="#6b4226"/>` },
      { rest: [1112, FLOOR - 34], flt: [1100, 705], spin: 22, rot: 4, svg: `<rect x="-55" y="-34" width="110" height="68" rx="8" fill="#8a5a33" stroke="${INK}" stroke-width="4"/><path d="M-20,-34 v-12 h40 v12" fill="none" stroke="${INK}" stroke-width="5"/><rect x="-8" y="-6" width="16" height="14" rx="3" fill="#e8c35a" stroke="${INK}" stroke-width="3"/>` },
    ];
    [[1030, 1130, 410], [1062, 1100, 335], [1094, 1150, 500]].forEach(([rx, fx, fy], i) => ITEMS.push({
      rest: [rx, FLOOR - 15], flt: [fx, fy], spin: 90 + 40 * i, rot: 0,
      svg: `<circle r="14" fill="#f2c230" stroke="${INK}" stroke-width="3.5"/><circle r="7" fill="none" stroke="#b8861b" stroke-width="2.5"/>` }));
    ITEMS.forEach((it) => { it.e = k.svg(cab, `<g>${it.svg}</g>`); });
    const itemRaw = (it, i, t) => {
      const p = T.s == null ? 0 : smooth((t - T.s - 0.2 - 0.1 * i) / 0.8), tt = T.s == null ? 0 : Math.max(0, t - T.s);
      return { x: lerp(it.rest[0], it.flt[0], p) + p * 9 * Math.sin(tt * 0.9 + i), y: lerp(it.rest[1], it.flt[1], p) + p * 8 * Math.sin(tt * 0.7 + 2 * i),
               a: it.rot * (1 - p) + p * it.spin * tt * 0.5 };
    };
    const itemAt = (it, i, t) => {
      if (T.p == null || t < T.p) return itemRaw(it, i, t);
      const b = itemRaw(it, i, T.p), dur = 0.16 + 0.025 * i, u = clamp((t - T.p) / dur), e = u * u, w = t - T.p - dur;
      let y = lerp(b.y, it.rest[1], e);
      if (w > 0) y -= 34 * Math.exp(-3 * w) * Math.abs(Math.sin(8 * w + 0.01));
      return { x: lerp(b.x, it.rest[0] + (i - 2) * 6, e), y, a: lerp(b.a, it.rot * 2, e) };
    };

    // Palito: contorno escuro + traço branco + cabeça com rosto
    const sq = k.svg(cab, '<g></g>'), body = k.el('g', {}, sq);
    const darkLine = k.el('path', { fill: 'none', stroke: 'rgba(8,10,18,0.9)', 'stroke-width': 7.5, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, body);
    const whiteLine = k.el('path', { fill: 'none', stroke: '#fff', 'stroke-width': 3.6, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, body);
    const head = k.el('g', {}, body);
    k.el('ellipse', { rx: 21.4, ry: 21.4, fill: 'rgba(8,10,18,0.9)' }, head);
    const face = k.el('ellipse', { rx: 18, ry: 18, fill: '#fff' }, head);
    const eyeDots = [-5.5, 5.5].map((x) => k.el('circle', { cx: x, cy: -3, r: 1.9, fill: '#111' }, head));
    const eyePaths = [-5.5, 5.5].map((x) => k.el('path', { d: '', fill: 'none', stroke: '#111', 'stroke-width': 1.7, 'stroke-linecap': 'round', transform: `translate(${x},-3)` }, head));
    const mouth = k.el('path', { d: '', fill: 'none', stroke: '#111', 'stroke-width': 1.6, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, head);
    const stars = Array.from({ length: 3 }, () => k.svg(cab, `<path d="M0,-16 L5,-5 L17,-4 L8,4 L11,16 L0,9 L-11,16 L-8,4 L-17,-4 L-5,-5Z" fill="#ffd84a" stroke="${INK}" stroke-width="3" opacity="0"/>`));

    // estado do Palito antes da parada (corpo flutuando, pulo, batida no teto)
    const standY = (t) => FLOOR - (STAND_H + 0.8 * Math.sin(t * 2)) * SC;
    const floatBase = (t) => {
      if (T.s == null) return { x: CX, y: standY(t), rot: 0, pose: STAND(STAND_H + 0.8 * Math.sin(t * 2)), fl: 0 };
      const tt = t - T.s, fl = smooth((t - T.s - 0.25) / 0.7);
      const pose = mixP(STAND(STAND_H + 0.8 * Math.sin(t * 2)), FLOAT, fl);
      pose.hl[1] += 6 * fl * Math.sin(tt * 1.3); pose.hr[1] += 6 * fl * Math.sin(tt * 1.3 + 2); pose.fl[0] -= 3 * fl * Math.sin(tt * 1.1); pose.fr[0] += 3 * fl * Math.sin(tt * 0.9);
      return { x: CX + fl * 26 * Math.sin(tt * 0.55), y: lerp(standY(t), FLOAT_Y + 12 * Math.sin(tt * 0.9), fl), rot: fl * 0.2 * Math.sin(tt * 0.5 + 1), pose, fl };
    };
    const pre = (t) => {
      const b = floatBase(t);
      const r = { x: b.x, y: b.y, rot: b.rot, pose: b.pose, eyes: 'dot', mouth: 'smile', hs: 1, hit: 0 };
      if (T.s != null && t >= T.s + 0.2) { r.eyes = 'wide'; r.mouth = 'o'; }
      if (T.j != null && t >= T.j) {
        const b0 = floatBase(T.j), ta = T.j + T_LEAD, tc = T.j + T_LEAD + T_FLY;
        r.x = b0.x; r.eyes = 'dot'; r.mouth = 'tense';
        if (t < ta) { const u = smooth((t - T.j) / T_LEAD); r.pose = mixP(b0.pose, TUCK, u); r.y = b0.y; r.rot = b0.rot * (1 - u); }
        else if (t < tc) { const u = (t - ta) / T_FLY; r.pose = mixP(TUCK, STRETCH, smooth(u * 3)); r.y = lerp(b0.y, CEIL_Y, u); r.rot = 0; }
        else {
          const w = t - tc;
          r.pose = mixP(HIT, FLOAT, smooth((w - 0.5) / 0.9)); r.y = Math.min(FLOAT_Y + 40, CEIL_Y + 70 * w); r.rot = 0.14 * Math.sin(w * 2.4) * smooth(w);
          r.eyes = 'shut'; r.mouth = 'ouch'; r.hs = 1 - 0.32 * Math.exp(-w * 9); r.hit = w;
        }
      }
      return r;
    };
    const palito = (t) => {
      if (T.p == null || t < T.p) return pre(t);
      const b = pre(T.p), u = clamp((t - T.p) / T_SLAM), e = u * u, w = t - T.p - T_SLAM;
      const r = { x: b.x, y: lerp(b.y, FLOOR - FLAT_H * SC, e), rot: lerp(b.rot, 0, e), pose: mixP(b.pose, FLAT, smooth(u)), eyes: b.eyes, mouth: b.mouth, hs: b.hs, sx: 1, sy: 1, dizzy: -1 };
      if (u >= 1) {
        const g = 1 - Math.exp(-9 * w) * Math.cos(18 * w);
        r.sx = 1 + 0.36 * g; r.sy = 1 - 0.44 * g; r.eyes = 'x'; r.mouth = 'flat'; r.hs = 0.9; r.dizzy = w;
      }
      return r;
    };
    const drawPalito = (S) => {
      const P0 = S.pose, ln = P0.lean, up = [-Math.sin(ln), -Math.cos(ln)];
      const neck = [up[0] * 40, up[1] * 40], sh = [up[0] * 36, up[1] * 36], hip = [0, 0];
      const L = ik(hip, P0.fl, 28, 27, 1), Rg = ik(hip, P0.fr, 28, 27, -1), A = ik(sh, P0.hl, 22, 21, 1), B = ik(sh, P0.hr, 22, 21, -1);
      const hc = [neck[0] + up[0] * 22, neck[1] + up[1] * 22];
      const spine = [(hip[0] + neck[0]) / 2 + 3 * ln, (hip[1] + neck[1]) / 2];
      const d = `M${pt(L.e)}Q${pt(soft(L.e, L.j, hip, 0.3))} ${pt(hip)}Q${pt(soft(hip, Rg.j, Rg.e, 0.3))} ${pt(Rg.e)}M${pt(hip)}Q${pt(spine)} ${pt(neck)}` +
        `M${pt(A.e)}Q${pt(soft(A.e, A.j, sh))} ${pt(sh)}Q${pt(soft(sh, B.j, B.e))} ${pt(B.e)}`;
      darkLine.setAttribute('d', d); whiteLine.setAttribute('d', d);
      head.setAttribute('transform', `translate(${pt(hc)}) rotate(${ln * 57.3}) translate(0,${(1 - S.hs) * 18}) scale(1,${S.hs})`);
      eyeDots.forEach((e) => { e.setAttribute('opacity', S.eyes === 'dot' || S.eyes === 'wide' ? 1 : 0); e.setAttribute('r', S.eyes === 'wide' ? 2.8 : 1.9); });
      const eyeD = { shut: ['M-3.2,0 q3.2,-3.4 6.4,0', 'M-3.2,0 q3.2,-3.4 6.4,0'], x: ['M-3,-3 l6,6 M3,-3 l-6,6', 'M-3,-3 l6,6 M3,-3 l-6,6'] };
      eyePaths.forEach((e, i) => e.setAttribute('d', (eyeD[S.eyes] || ['', ''])[i]));
      const mouthD = { smile: 'M-5,7 Q0,11 5,7', tense: 'M-5,8 L5,8', ouch: 'M-6,10 l3,-3.4 3,3.4 3,-3.4 3,3.4', flat: 'M-5,10 Q0,6 5,10' };
      if (S.mouth === 'o') { mouth.setAttribute('d', 'M-3.4,6 a3.4,4.6 0 1,0 6.8,0 a3.4,4.6 0 1,0 -6.8,0Z'); mouth.setAttribute('fill', '#111'); }
      else { mouth.setAttribute('d', mouthD[S.mouth] || ''); mouth.setAttribute('fill', 'none'); }
      body.setAttribute('transform', `translate(${S.x.toFixed(1)},${S.y.toFixed(1)}) rotate(${(S.rot * 57.3).toFixed(2)}) scale(${SC})`);
      sq.setAttribute('transform', `translate(${S.x.toFixed(1)},${FLOOR}) scale(${S.sx || 1},${S.sy || 1}) translate(${-S.x.toFixed(1)},${-FLOOR})`);
      // cabeça no mundo (para as estrelas de tontura): rotação, escala do corpo e achatamento
      const c = Math.cos(S.rot), sn = Math.sin(S.rot), wx = S.x + (hc[0] * c - hc[1] * sn) * SC, wy = S.y + (hc[0] * sn + hc[1] * c) * SC;
      return [S.x + (wx - S.x) * (S.sx || 1), FLOOR + (wy - FLOOR) * (S.sy || 1)];
    };

    // ── setas de velocidade (cabine e Palito: mesmo comprimento = caem juntos), etiquetas e marcadores ──
    const vArrow = () => {
      const o = k.el('path', { fill: 'none', stroke: INK, 'stroke-width': 17, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, cab);
      const i = k.el('path', { fill: 'none', stroke: '#ff5a4d', 'stroke-width': 9, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, cab);
      const lb = k.svg(cab, D.text(0, 0, 50, 'v', { fill: '#ffb4ab', font: 'Georgia, serif', extra: `font-style="italic" stroke="${INK}" stroke-width="9" paint-order="stroke" stroke-linejoin="round"` }));
      return { set(x, y, L) {
        const dd = L < 24 ? '' : `M${x},${y} V${y + L} M${x - 15},${y + L - 24} L${x},${y + L} L${x + 15},${y + L - 24}`;
        o.setAttribute('d', dd); i.setAttribute('d', dd); lb.setAttribute('x', x + 32); lb.setAttribute('y', y + L / 2 + 16); lb.setAttribute('opacity', L < 24 ? 0 : 1);
      } };
    };
    const arrCab = vArrow(), arrBody = vArrow();
    const burst = k.svg(cab, `<g opacity="0">${D.rays(0, 0, 40, 190, 16, '#ffe36b', 9)}<circle r="60" fill="none" stroke="#fff3b0" stroke-width="12"/></g>`);
    const ring = burst.querySelector('circle');
    const toc = k.svg(cab, `<g opacity="0">${D.rays(0, 0, 52, 96, 9, '#ffe36b', 7)}</g>`);
    const impSize = Math.min(84, 400 / (IMPACTO.length * 0.62));
    const impLabel = k.svg(cab, D.text(CX, 470, impSize, IMPACTO, { fill: '#ffd84a', font: 'Arial, sans-serif', extra: `stroke="${INK}" stroke-width="${impSize * 0.2}" paint-order="stroke" stroke-linejoin="round"` }));
    const tocLabel = k.svg(cab, D.text(CX + 112, 338, 56, 'TOC!', { fill: '#ffd84a', font: 'Arial, sans-serif', extra: `stroke="${INK}" stroke-width="13" paint-order="stroke" stroke-linejoin="round"` }));

    // estrutura da cabine por cima do conteúdo
    k.svg(cab, `<rect x="${CL}" y="${ROOF}" width="${CR - CL}" height="${CEIL - ROOF}" fill="#9aa8b4" stroke="${INK}" stroke-width="6"/>` +
      `<rect x="${CL}" y="${CEIL}" width="${WALL}" height="${BASE - CEIL}" fill="#8696a4" stroke="${INK}" stroke-width="6"/><rect x="${CR - WALL}" y="${CEIL}" width="${WALL}" height="${BASE - CEIL}" fill="#8696a4" stroke="${INK}" stroke-width="6"/>` +
      `<rect x="${CL}" y="${FLOOR}" width="${CR - CL}" height="${BASE - FLOOR}" fill="#6f7e8b" stroke="${INK}" stroke-width="6"/>` +
      `<path d="M${CL + 8},${FLOOR + 17} H${CR - 8}" stroke="#f3c13c" stroke-width="8" stroke-dasharray="26 18"/>` +
      `<rect x="${CX - 24}" y="${ROOF - 20}" width="48" height="22" rx="5" fill="#59656f" stroke="${INK}" stroke-width="5"/>`);

    // ── legendas fixas (fora da câmera): estado atual e velocidade ──
    const caps = [P.rotulo_descer || 'CABINE DESCENDO', P.rotulo_queda || 'QUEDA LIVRE', P.rotulo_pulo || 'PULO CEDO DEMAIS', P.rotulo_parada || 'PARADA BRUSCA'];
    const lab = (txt, size, y) => k.svg(k.overlay, D.text(CX, y, size, txt, { fill: '#ffffff', font: 'Arial, sans-serif', extra: `stroke="${INK}" stroke-width="${size * 0.24}" paint-order="stroke" stroke-linejoin="round" letter-spacing="1"` }));
    const capEls = caps.map((c) => lab(c, 44, 70));
    const badge = k.svg(k.overlay, `<rect x="${CX - 190}" y="100" width="380" height="82" rx="20" fill="#06090d" fill-opacity="0.88" stroke="#ffd84a" stroke-width="5" opacity="0"/>`);
    const kmh = lab('0 km/h', 62, 163); kmh.setAttribute('fill', '#ffd84a');

    if (T.s != null) k.shake(T.s, 8, 0.45);
    if (T.p != null) { k.shake(T.p, 26, 0.9); k.flash(T.p, '#ffffff', 0.3, 0.7); }

    k.frame((t) => {
      const s = dist(t), v = speed(t), cdy = cabinDY(t);
      const vib = T.s != null && t >= T.s || (T.p != null && t >= T.p) ? 0 : 2.2 * (v / V1) * Math.sin(t * 41);
      cab.setAttribute('transform', `translate(0,${(cdy + vib).toFixed(2)})`);
      // poço rolando para cima enquanto a cabine desce
      bands.forEach((b, i) => b.setAttribute('transform', `translate(0,${(((i * 330 - s) % M + M) % M - 450).toFixed(1)})`));
      bolts.forEach((b, i) => b.setAttribute('transform', `translate(0,${(((i * 100 - s) % 2200 + 2200) % 2200 - 500).toFixed(1)})`));
      const mag = clamp(v / VMAX);
      streaks.forEach((q) => { const len = 40 + v * 0.22, y = ((q.ph - s * 1.3) % 2100 + 2100) % 2100 - 450;
        q.e.setAttribute('d', `M${q.x},${y.toFixed(1)} v${len.toFixed(1)}`); q.e.setAttribute('opacity', (mag * 0.6).toFixed(2)); });
      // cabo
      const broke = T.s != null && t >= T.s, tt = broke ? t - T.s : 0;
      if (!broke) { cableUp.setAttribute('transform', `translate(0,${(cdy + vib).toFixed(2)})`); cableUp.setAttribute('opacity', 1); stub.setAttribute('opacity', 0); frayUp.setAttribute('opacity', 0); frayStub.setAttribute('opacity', 0); sparks.setAttribute('opacity', 0); }
      else {
        const yEnd = ROOF - 82 - (s - DIST_S) - 380 * smooth(tt / 0.5);
        cableUp.setAttribute('transform', `translate(0,${(yEnd - (ROOF - 20)).toFixed(1)})`);
        cableUp.setAttribute('opacity', 1);
        frayUp.setAttribute('opacity', 1); frayUp.setAttribute('transform', `translate(${CX},${yEnd.toFixed(1)}) rotate(${(8 * Math.sin(tt * 9) * Math.exp(-tt)).toFixed(1)})`);
        stub.setAttribute('opacity', 1);
        frayStub.setAttribute('opacity', 1); frayStub.setAttribute('transform', `translate(0,${(cdy + vib).toFixed(2)}) translate(${CX},${ROOF - 82}) rotate(${(14 * Math.sin(tt * 11) * Math.exp(-0.8 * tt)).toFixed(1)})`);
        stub.setAttribute('transform', `translate(0,${(cdy + vib).toFixed(2)})`);
        const sp = clamp(tt / 0.4); sparks.setAttribute('opacity', sp < 1 ? (1 - sp).toFixed(2) : 0);
        sparks.setAttribute('transform', `translate(${CX},${ROOF - 82}) scale(${(0.5 + sp).toFixed(2)})`);
      }
      // laje e molas do fundo do poço
      if (pit) {
        const rem = Math.max(0, DIST_P - s), ypit = BASE + 40 + rem;
        pit.setAttribute('transform', `translate(0,${ypit.toFixed(1)})`);
        springs.forEach((sp) => { const top = Math.max(ypit - 60, BASE + cdy), h = ypit - top, n = 6, a = 15;
          let d = `M${sp.x},${ypit}`; for (let i = 0; i < n; i++) d += ` L${sp.x + (i % 2 ? a : -a)},${(ypit - h * (i + 0.5) / n).toFixed(1)}`;
          sp.e.setAttribute('d', d + ` L${sp.x},${top.toFixed(1)}`); });
      }
      // LED do andar: um andar a cada 330 px de poço
      led.textContent = String(Math.max(1, 10 - Math.floor(s / 330)));
      // itens e Palito
      ITEMS.forEach((it, i) => { const q = itemAt(it, i, t); it.e.setAttribute('transform', `translate(${q.x.toFixed(1)},${q.y.toFixed(1)}) rotate(${q.a.toFixed(1)})`); });
      const S = palito(t), hw = drawPalito(S);
      stars.forEach((e, i) => {
        const on = S.dizzy >= 0 && S.dizzy < 2.6, a = 5 * S.dizzy + i * 2.094, f = on ? clamp(Math.min(1, (2.6 - S.dizzy) / 0.4)) : 0;
        e.setAttribute('opacity', f.toFixed(2)); e.setAttribute('transform', `translate(${(hw[0] + 70 * Math.cos(a)).toFixed(1)},${(hw[1] - 34 + 22 * Math.sin(a)).toFixed(1)}) scale(${(0.8 + 0.25 * Math.sin(a)).toFixed(2)})`);
      });
      // setas v (só depois de `vetor`)
      const showV = T.v != null && t >= T.v, fv = showV ? smooth((t - T.v) / 0.4) : 0, L = v <= 0 ? 0 : (30 + 200 * mag) * fv;
      arrCab.set(765, 330, L); arrBody.set(S.x + 125, S.y - 150, L);
      // marcadores de contato
      const tc = T.j != null ? T.j + T_LEAD + T_FLY : null, wc = tc != null ? t - tc : -1;
      const tocOn = wc >= 0 && wc < 1.3 && (T.p == null || t < T.p);
      toc.setAttribute('opacity', tocOn ? clamp(1 - wc / 0.5).toFixed(2) : 0);
      toc.setAttribute('transform', `translate(${hw[0].toFixed(1)},${hw[1].toFixed(1)}) scale(${(0.6 + Math.min(1, wc / 0.25) * 0.5).toFixed(2)})`);
      tocLabel.setAttribute('opacity', tocOn ? clamp(Math.min(wc / 0.08, (1.3 - wc) / 0.3)).toFixed(2) : 0);
      tocLabel.setAttribute('transform', `translate(${(S.x - CX).toFixed(1)},0)`);
      const wp = T.p != null ? t - T.p : -1;
      burst.setAttribute('opacity', wp >= 0 && wp < 0.9 ? clamp(1 - wp / 0.9).toFixed(2) : 0);
      burst.setAttribute('transform', `translate(${CX},${FLOOR}) scale(${(0.5 + clamp(wp / 0.5)).toFixed(2)})`);
      ring.setAttribute('stroke-width', (12 * (1 - clamp(wp / 0.9))).toFixed(1));
      impLabel.setAttribute('opacity', wp >= T_SLAM ? clamp(Math.min((wp - T_SLAM) / 0.1, (3.6 - wp) / 0.5)).toFixed(2) : 0);
      // legendas: estado atual
      const idx = T.p != null && t >= T.p ? 3 : T.j != null && t >= T.j ? 2 : T.s != null && t >= T.s ? 1 : (T.d == null || t >= T.d) ? 0 : -1;
      capEls.forEach((e, i) => e.setAttribute('opacity', i === idx ? 1 : 0));
      // leitura por teste/revisão: estado e medidas do quadro atual
      cab.setAttribute('data-elevador', ['descendo', 'queda', 'pulo', 'parada'][idx] || 'parado');
      cab.setAttribute('data-speed', v.toFixed(1)); cab.setAttribute('data-gap', (T.p == null ? -1 : Math.max(0, DIST_P - s)).toFixed(1));
      cab.setAttribute('data-palito-y', S.y.toFixed(1)); cab.setAttribute('data-palito-sy', (S.sy || 1).toFixed(3));
      cab.setAttribute('data-head-top', (hw[1] - 21.4 * SC * S.hs * (S.sy || 1)).toFixed(1));
      cab.setAttribute('data-item-y', ITEMS.map((it, i) => itemAt(it, i, t).y.toFixed(0)).join(','));
      const bOn = showV ? 1 : 0;
      badge.setAttribute('opacity', bOn); kmh.setAttribute('opacity', bOn);
      kmh.textContent = (T.p != null && t >= T.p) ? '0 km/h' : (mag >= 0.995 ? '≈ ' : '') + Math.round(KMH * mag) + ' km/h';
    });
  };
})();
