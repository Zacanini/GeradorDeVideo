/*
  guide.js (v2) — o apresentador: boneco palito de traço fino e cabeça redonda, animado por código.

  Sem estado: tudo é função de t (qualquer quadro pode ser renderizado sozinho, em paralelo).

  const g = Guide(svgLayer, {
    home: {x, y, s},        // posição dos PÉS na página e escala (s=1 -> ~135 px de altura)
    beats: [...],           // ações no tempo (abaixo)
    mouth: (t) => 0..1,     // abertura da boca (envelope do áudio) -> boca, cabeça e gestos
    mouthW: (t) => 0..1,    // largura da boca (agudo = esticada, grave = redonda)
    mood: (t) => {name, prev, since},  // clima da cena -> sobrancelhas, canto da boca, energia dos gestos
    fxLayer: elemento HTML  // onde surgem objetos (adereços, objetos que voam, símbolos ? ! ♪ ✨)
  });
  Atalho: Guide(layer, {home, beats, ...Guide.speech(window.__VIDEO__)}) liga mouth, mouthW e mood aos dados.
  g.render(t, ov?)          // ov = {x, y, s, face, act} controla de fora (ex.: correndo numa rota)

  beat = { t, act, hold, target(t)->[x,y], prop: "📍", show: "37", to: [x,y] | fn, until, place: {x,y,s}, face, fx }
    act: idle | talk | point | wave | think | shrug | surprise | cheer | present (palma para cima, objeto na mão) |
         hold2 (dois objetos, um em cada mão) | count | dance | crouch | kick | run   (caminhar é automático ao mudar place)
    prop: emoji/texto que aparece NA mão (fica enquanto durar a ação); show: objeto que sai da mão e voa até `to`.

  Rig: pés plantados no chão com IK de 2 ossos (joelhos dobram de verdade quando o quadril desce, balança ou pula);
  braços em FK com cotovelo relativo; mistura por grupo (corpo 0,28 s; braços 0,4 s com leve passada do ponto;
  cabeça 0,2 s); respiração, troca de apoio, piscadas, cabeça acompanha a fala; gestos de fala abertos que mudam
  a cada frase de gesto; caminhada com passos que não deslizam quando `place` muda.
  v3: corpo como uma peça só: traço curvo (coluna, braços e pernas em curva que passa pela junta); antebraço e
  cabeça seguem o movimento com atraso (ação sobreposta); tronco compensa o braço levantado. Sem tremor parado:
  a fala mexe o corpo pela energia suavizada, nunca quadro a quadro. Rosto: boca com formato (abertura, largura
  e canto), sobrancelhas que sobem na ênfase e seguem o clima, olhos que apertam no sorriso.
*/
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const ease = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
  const out3 = (u) => 1 - Math.pow(1 - u, 3);
  const outBack = (u) => { const c1 = 1.3, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2); };
  const back = (u) => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2); };
  const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const sm = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };

  // medidas (unidades locais; pés em y = 0)
  const THIGH = 28, SHIN = 27, TORSO = 40, UPPER = 22, FORE = 21, R = 18, HIP0 = -53;
  const BODY = ["lean", "hipX", "crouch", "jump", "lfx", "lfy", "rfx", "rfy", "knee"];
  const ARMS = ["lsh", "lel", "rsh", "rel"];
  const HEAD = ["tilt", "look", "mopen", "brow"];

  function relaxed(t) {  // base viva: respiração, troca de apoio, braços soltos balançando de leve
    const sway = Math.sin(t * 0.55) * 0.8 + Math.sin(t * 0.23 + 1) * 0.4;
    return { lean: 0.02 * Math.sin(t * 0.8), hipX: 3 * sway, crouch: 0.04 + 0.02 * Math.sin(t * 2.1), jump: 0, knee: 0,
             lfx: -11, lfy: 0, rfx: 11, rfy: 0,
             lsh: -0.16 - 0.015 * Math.sin(t * 0.9), lel: 0.22, rsh: 0.16 + 0.015 * Math.sin(t * 0.9 + 0.6), rel: -0.22,
             tilt: 0.05 * Math.sin(t * 0.7), look: 0, mopen: -1, brow: 0 };
  }
  // gestos de fala: frases de gesto abertas, trocadas a cada ~0,95 s (sementes fixas -> determinístico)
  const GESTS = [
    { lsh: -0.55, lel: -0.95, rsh: 0.55, rel: 0.95 },    // as duas mãos abertas, palmas para cima
    { lsh: -0.2, lel: 0.3, rsh: 0.5, rel: 1.55 },        // mão direita levantada explicando
    { lsh: -0.5, lel: -1.5, rsh: 0.2, rel: -0.3 },       // mão esquerda levantada
    { lsh: -0.35, lel: 1.1, rsh: 0.35, rel: -1.1 },      // mãos juntas à frente (pouco)
    { lsh: -0.8, lel: -0.6, rsh: 0.8, rel: 0.6 },        // braços abertos largos
    { lsh: -0.18, lel: 0.25, rsh: 0.9, rel: 0.7 },       // mão direita para o lado
  ];
  function talkPose(t, c) {
    const b = relaxed(t), slot = Math.floor(t / 0.95), u = (t / 0.95) - slot;
    const g0 = GESTS[Math.floor(hash(slot) * GESTS.length)], g1 = GESTS[Math.floor(hash(slot + 1) * GESTS.length)];
    const w = sm(0.5, 1.0, u), en = c.energy(t);
    // quanto gesticular é decidido por frase de gesto (fica parado enquanto segura o gesto)
    const a0 = clamp(c.phrase(slot * 0.95 + 0.47) * 1.7 * en, 0, 1), a1 = clamp(c.phrase(slot * 0.95 + 1.42) * 1.7 * en, 0, 1);
    const amt = lerp(a0, a1, w);
    ARMS.forEach((k) => { b[k] = lerp(b[k], lerp(g0[k], g1[k], w), amt); });
    const acc = c.accent(t);                         // ênfase da frase: mãos e corpo acompanham, sem tremer
    b.lsh -= 0.1 * acc * amt; b.rsh += 0.1 * acc * amt;
    b.tilt += 0.05 * Math.sin(t * 1.6) * amt; b.crouch += 0.03 * acc;
    return b;
  }

  const ACTS = {
    idle: (t) => relaxed(t),
    talk: (t, u, c) => talkPose(t, c),
    point: (t, u, c) => {
      const b = relaxed(t), A = c.angle, side = Math.sign(Math.sin(A)) || 1;
      const ant = u < 0.12 ? -0.25 * side * (u / 0.12) : 0;            // antecipação: recolhe antes de esticar
      if (side > 0) { b.rsh = A - b.lean + ant; b.rel = -0.08; b.rfx = 16; b.lsh = -0.25; b.lel = 0.5; }
      else { b.lsh = A - b.lean + ant; b.lel = 0.08; b.lfx = -16; b.rsh = 0.25; b.rel = -0.5; }
      b.lean = 0.07 * side; b.hipX = 3 * side; b.tilt = 0.12 * side; b.look = side;
      return b;
    },
    wave: (t, u) => { const b = relaxed(t); b.rsh = 1.75; b.rel = 0.9 + 0.45 * Math.sin(u * 11); b.lsh = -0.2; b.lel = 0.3;
                      b.tilt = 0.1 * Math.sin(u * 5.5); b.hipX += 2 * Math.sin(u * 5.5); return b; },
    think: (t, u) => { const b = relaxed(t); b.rsh = 0.9; b.rel = 2.74; b.lsh = 0.15; b.lel = 1.75; b.tilt = 0.2; b.look = 1; b.brow = 1;
                       b.mopen = 0.05; b.lfx = -13; b.rfx = 4; b.hipX = -3; return b; },
    shrug: (t, u) => { const b = relaxed(t); const k = sm(0, 0.2, u); b.lsh = -0.7 * k - 0.16; b.lel = -1.7 * k; b.rsh = 0.7 * k + 0.16; b.rel = 1.7 * k;
                       b.jump = 4 * Math.sin(Math.min(u, 0.6) * 5.2); b.tilt = 0.16 * Math.sin(u * 3); b.brow = 1; return b; },
    surprise: (t, u) => { const b = relaxed(t); b.lsh = -2.3; b.lel = 0.35; b.rsh = 2.3; b.rel = -0.35; b.lean = -0.09;
                          b.jump = u < 0.45 ? 16 * Math.sin(u / 0.45 * Math.PI) : 0; b.mopen = 0.95; b.brow = 1.5;
                          b.lfx = -15; b.rfx = 15; return b; },
    cheer: (t, u) => {
      const b = relaxed(t), cyc = u * 2.2, ph = cyc - Math.floor(cyc), hop = u < 1.4 ? Math.max(0, Math.sin(ph * Math.PI)) : 0;
      const pre = u < 1.4 ? sm(0.75, 1, ph) * 0.35 : 0;                // agacha antes de cada pulo
      b.lsh = -2.2; b.lel = -0.3 + 0.2 * Math.sin(u * 9); b.rsh = 2.2; b.rel = 0.3 - 0.2 * Math.sin(u * 9);
      b.jump = 30 * hop; b.crouch = 0.05 + pre; b.lfy = -10 * hop; b.rfy = -10 * hop; b.lfx = -14; b.rfx = 14; b.mopen = 0.8;
      return b;
    },
    present: (t, u) => { const b = relaxed(t); b.rsh = 0.95; b.rel = 0.75; b.lsh = -0.2; b.lel = 0.3; b.lean = 0.03; b.look = 1;
                         b.rfx = 14; b.tilt = 0.08; return b; },
    hold2: (t, u) => { const b = relaxed(t); b.lsh = -1.15; b.lel = -0.35 + 0.1 * Math.sin(u * 4); b.rsh = 1.15; b.rel = 0.35 - 0.1 * Math.sin(u * 4 + 1);
                       b.lfy = u % 1.6 < 0.5 ? -6 * Math.sin((u % 1.6) / 0.5 * Math.PI) : 0; return b; },
    count: (t, u) => { const b = relaxed(t); b.rsh = 2.05; b.rel = 0.45 + 0.15 * Math.sin(u * 8); b.lsh = -0.2; b.lel = 0.3; b.tilt = 0.06; return b; },
    dance: (t, u) => {
      const b = relaxed(t), p = u * 6.5;
      b.hipX = 7 * Math.sin(p); b.lean = 0.1 * Math.sin(p); b.crouch = 0.12 + 0.08 * Math.sin(p * 2);
      b.lsh = -1.5 + 0.7 * Math.sin(p); b.lel = -0.6; b.rsh = 1.5 + 0.7 * Math.sin(p); b.rel = 0.6;
      b.lfy = Math.max(0, Math.sin(p)) * -9; b.rfy = Math.max(0, -Math.sin(p)) * -9; b.tilt = 0.15 * Math.sin(p); b.mopen = 0.4;
      return b;
    },
    crouch: (t, u) => { const b = relaxed(t); b.crouch = 0.42; b.lean = 0.12; b.lfx = -16; b.rfx = 16; b.rsh = 0.8; b.rel = 1.4; b.lsh = -0.5; b.lel = 0.9;
                        b.tilt = 0.1; return b; },
    kick: (t, u) => { const b = relaxed(t); const k = Math.sin(Math.min(u, 0.6) / 0.6 * Math.PI); b.rfx = 11 + 22 * k; b.rfy = -26 * k; b.lean = -0.1 * k;
                      b.lsh = -1.9; b.lel = -0.3; b.rsh = 1.2; b.rel = 0.6; b.mopen = 0.6; return b; },
    run: (t) => {
      const p = t * 13, b = relaxed(t);
      b.lfx = 14 * Math.sin(p); b.rfx = -14 * Math.sin(p); b.lfy = -9 * Math.max(0, Math.cos(p)); b.rfy = -9 * Math.max(0, -Math.cos(p));
      b.lsh = -0.7 * Math.sin(p); b.lel = 1.2; b.rsh = 0.7 * Math.sin(p); b.rel = 1.2; b.lean = 0.2; b.crouch = 0.12;
      b.jump = 3 * Math.abs(Math.sin(p)); b.mopen = 0.25; b.look = 1; b.knee = 1;
      return b;
    },
  };
  ACTS.explain = ACTS.talk; ACTS.show = ACTS.present;
  ACTS.reach = ACTS.point; // a pose prepara o corpo; a mão direita usa IK no contato abaixo.
  const SYMBOL = { think: "?  ?  ?", surprise: "!", cheer: "✨", dance: "♪", shrug: "?" };

  function mix(a, b, wBody, wArms, wHead) {
    const o = {};
    BODY.forEach((k) => { o[k] = lerp(a[k], b[k], wBody); });
    ARMS.forEach((k) => { o[k] = lerp(a[k], b[k], wArms); });
    HEAD.forEach((k) => { o[k] = k === "mopen" ? (wHead < 0.5 ? a[k] : b[k]) : lerp(a[k], b[k], wHead); });
    return o;
  }

  // clima -> rosto e energia (misturado em 0,6 s quando muda)
  const MOOD = {
    neutral: { smile: 0.25, brow: 0, browIn: 0, energy: 1, tilt: 0, down: 0, asym: 0 },
    happy: { smile: 0.8, brow: 0.35, browIn: 0, energy: 1.1, tilt: 0.03, down: 0, asym: 0 },
    excited: { smile: 1, brow: 0.7, browIn: 0, energy: 1.3, tilt: 0, down: 0, asym: 0 },
    playful: { smile: 0.95, brow: 0.55, browIn: 0, energy: 1.25, tilt: 0.07, down: 0, asym: 0.6 },
    curious: { smile: 0.15, brow: 0.5, browIn: 0, energy: 0.95, tilt: 0.08, down: 0, asym: 1 },
    tense: { smile: -0.25, brow: -0.2, browIn: -1, energy: 0.85, tilt: 0, down: 0, asym: 0 },
    serious: { smile: -0.1, brow: -0.15, browIn: -0.6, energy: 0.8, tilt: 0, down: 0.3, asym: 0 },
    sad: { smile: -0.55, brow: 0.1, browIn: 1, energy: 0.6, tilt: -0.05, down: 1, asym: 0 },
  };
  const FACE_KEYS = ["smile", "brow", "browIn", "energy", "tilt", "down", "asym"];
  // a ação também muda o rosto (soma ao clima)
  const ACT_FACE = {
    surprise: { brow: 1.4, smile: -0.2, eye: 0.5 }, cheer: { smile: 1, squint: 1, brow: 0.5 }, think: { asym: 1.2, smile: -0.15 },
    shrug: { brow: 0.9, smile: -0.2, asym: 0.4 }, wave: { smile: 0.7, squint: 0.4 }, present: { smile: 0.5, brow: 0.3 },
    count: { smile: 0.4, brow: 0.3 }, dance: { smile: 1, squint: 0.7 }, hold2: { smile: 0.5 }, kick: { smile: 0.3, brow: -0.3 },
    point: { brow: 0.25 },
  };

  function leg(hip, foot, out) {  // IK de 2 ossos; joelho dobra para fora (vista de frente)
    const dx = foot[0] - hip[0], dy = foot[1] - hip[1], d = Math.min(Math.hypot(dx, dy), THIGH + SHIN - 0.01);
    const a = Math.acos(clamp((THIGH * THIGH + d * d - SHIN * SHIN) / (2 * THIGH * d), -1, 1));
    const base = Math.atan2(dy, dx) + out * a;
    return [hip[0] + THIGH * Math.cos(base), hip[1] + THIGH * Math.sin(base)];
  }

  // ── acessórios das personas (Universo Palito; nomes iguais a studio/channels.py ACCESSORIES) ──────────────
  // cabeça: desenhados em coordenadas da cabeça (centro 0,0; raio R), giram com ela. Corpo/mão: atualizados por quadro.
  const INK = 'stroke="#111" stroke-width="1.6" stroke-linejoin="round"';
  const ACC_HEAD = {
    "oculos-protecao": (c) => `<path d="M-17.2,-9.5 Q0,-16.5 17.2,-9.5" fill="none" stroke="${c}" stroke-width="3.2" stroke-linecap="round"/>` +
      `<rect x="-11.5" y="-19.5" width="10" height="7.6" rx="3.4" fill="#cfeaff" ${INK}/><rect x="1.5" y="-19.5" width="10" height="7.6" rx="3.4" fill="#cfeaff" ${INK}/>` +
      `<path d="M-1.5,-15.8 L1.5,-15.8" ${INK}/><path d="M-9.5,-17.6 L-7,-17.6" stroke="#fff" stroke-width="1.3" stroke-linecap="round"/>`,
    "chapeu-explorador": (c) => `<ellipse cx="0" cy="-12.5" rx="27" ry="4.6" fill="#c9a45f" ${INK}/>` +
      `<path d="M-16.5,-12 Q-16,-32 0,-32.5 Q16,-32 16.5,-12 Z" fill="#dcbc80" ${INK}/>` +
      `<path d="M-16.3,-15.5 Q0,-13 16.3,-15.5 L16.4,-19.5 Q0,-17 -16.4,-19.5 Z" fill="${c}" ${INK}/>`,
    "headset": (c) => `<path d="M-21,3 A21,21 0 0 1 21,3" fill="none" stroke="#2a2a30" stroke-width="3.6" stroke-linecap="round"/>` +
      `<rect x="-25" y="-5" width="8" height="15" rx="3.5" fill="${c}" ${INK}/><rect x="17" y="-5" width="8" height="15" rx="3.5" fill="${c}" ${INK}/>` +
      `<path d="M-20,9 Q-15,18 -6,16.5" fill="none" stroke="#2a2a30" stroke-width="2" stroke-linecap="round"/><circle cx="-5" cy="16.3" r="2.4" fill="#2a2a30"/>`,
    "oculos-vr": (c) => `<path d="M-17.5,-13 L17.5,-13" stroke="#2a2a30" stroke-width="2.4"/>` +
      `<rect x="-13" y="-19.5" width="26" height="10" rx="3.5" fill="${c}" ${INK}/><path d="M-9,-16.5 L-3,-16.5" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>`,
    "bone-detetive": (c) => `<path d="M16,-11 L28,-8.5 L16,-6.5 Z" fill="#8a6a4a" ${INK}/><path d="M-16,-11 L-26,-9 L-16,-6.5 Z" fill="#8a6a4a" ${INK}/>` +
      `<path d="M-17,-8 Q-16.5,-29 0,-29.5 Q16.5,-29 17,-8 Z" fill="#a8875f" ${INK}/>` +
      `<path d="M-9,-27 L-12,-9 M0,-29.5 L0,-8 M9,-27 L12,-9 M-16.5,-17 Q0,-21 16.5,-17" stroke="${c}" stroke-width="1.3" fill="none" opacity="0.85"/>` +
      `<circle cx="0" cy="-30" r="2.6" fill="${c}" ${INK}/>`,
  };
  const ACC_BODY = ["jaleco", "relogio-bolso", "cachecol", "livro", "lupa"];

  window.Guide = function (layer, o) {
    const g = document.createElementNS(NS, "g");
    layer.appendChild(g);
    g.innerHTML = '<ellipse class="shadow" fill="rgba(0,0,0,0.35)"/><path class="k"/><path class="w"/>' +
      '<circle class="hk"/><circle class="hw"/><path class="brow" fill="none"/>' +
      '<ellipse class="eye" fill="#111"/><ellipse class="eye" fill="#111"/><path class="mouth"/>';
    const P = { k: g.querySelector("path.k"), w: g.querySelector("path.w"), hk: g.querySelector(".hk"), hw: g.querySelector(".hw"),
                eyes: g.querySelectorAll(".eye"), mouth: g.querySelector(".mouth"), brow: g.querySelector(".brow"), sh: g.querySelector(".shadow") };
    P.k.setAttribute("style", "stroke:rgba(8,10,18,0.85);stroke-width:7.5;stroke-linecap:round;stroke-linejoin:round;fill:none");
    P.w.setAttribute("style", "stroke:#fff;stroke-width:3.6;stroke-linecap:round;stroke-linejoin:round;fill:none");
    P.brow.setAttribute("style", "stroke:#111;stroke-width:1.7;stroke-linecap:round");
    P.mouth.setAttribute("style", "stroke:#111;stroke-width:1.5;stroke-linejoin:round;stroke-linecap:round");
    P.hk.setAttribute("fill", "rgba(8,10,18,0.85)"); P.hw.setAttribute("fill", "#fff");
    const fxl = o.fxLayer || o.showLayer || document.body;
    // persona do canal: acessórios (atrás do corpo: jaleco; na frente: cabeça, cachecol, relógio, mão)
    const PER = o.persona || null, ACC = new Set(PER ? PER.acessorios || [] : []), COL = (PER && PER.cor) || "#2f6fd0";
    const mkG = (before) => { const e = document.createElementNS(NS, "g"); before ? g.insertBefore(e, before) : g.appendChild(e); return e; };
    const accBack = ACC.size ? mkG(P.k) : null, accFront = ACC.size ? mkG(null) : null, accHead = ACC.size ? mkG(null) : null;
    const A = {};
    if (ACC.size) {
      accHead.innerHTML = [...ACC].filter((n) => ACC_HEAD[n]).map((n) => ACC_HEAD[n](COL)).join("");
      const CW = 'fill="#f7f9fc" stroke="#111" stroke-width="2" stroke-linejoin="round"';
      if (ACC.has("jaleco")) accBack.innerHTML = '<path class="coatL" ' + CW + '/><path class="coatR" ' + CW + '/>';
      accFront.innerHTML = (ACC.has("jaleco") ? '<path class="sleeveK" fill="none" stroke="#111" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>' +
          '<path class="sleeveW" fill="none" stroke="#f7f9fc" stroke-width="6.6" stroke-linecap="round" stroke-linejoin="round"/>' +
          '<path class="collar" ' + CW + '/><path class="pocket" fill="#f7f9fc" stroke="' + COL + '" stroke-width="1.8"/>' : "") + (ACC.has("cachecol") ? '<path class="scarf" fill="none" stroke="' + COL + '" stroke-width="6.5" stroke-linecap="round"/><path class="scarf2" fill="none" stroke="' + COL + '" stroke-width="5" stroke-linecap="round"/>' : "") +
        (ACC.has("relogio-bolso") ? '<path class="chain" fill="none" stroke="#c99a2e" stroke-width="1.4" stroke-dasharray="1.6 1.6"/><circle class="watch" r="4.4" fill="#e9bd4c" ' + INK + '/>' : "") +
        (ACC.has("livro") ? '<g class="book"><rect x="-7" y="-9" width="14" height="18" rx="1.5" fill="' + COL + '" ' + INK + '/><path d="M-4.5,-9 L-4.5,9" stroke="#fff" stroke-width="1.2" opacity="0.7"/></g>' : "") +
        (ACC.has("lupa") ? '<path class="lupah" stroke="#5a3a22" stroke-width="3.2" stroke-linecap="round"/><circle class="lupa" r="7.2" fill="rgba(210,236,255,0.55)" stroke="#111" stroke-width="2.6"/>' : "");
      ["coatL", "coatR", "sleeveK", "sleeveW", "collar", "pocket", "scarf", "scarf2", "chain", "watch", "book", "lupah", "lupa"].forEach((k) => { A[k] = g.querySelector("." + k); });
    }
    const f1a = (v) => v.toFixed(1);
    function drawAcc(head, ha, neck, sh, hip, lel, lha, rel, rha) {
      if (!ACC.size) return;
      accHead.setAttribute("transform", "translate(" + f1a(head[0]) + "," + f1a(head[1]) + ") rotate(" + (ha * 57.2958).toFixed(2) + ")");
      const bx = hip[0], by = hip[1] + 20, dx = bx - sh[0], dy = by - sh[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
      const pt = (x, y) => f1a(x) + "," + f1a(y);
      if (A.coatL) {
        const Bx = hip[0], By = hip[1] + 16, ex = Bx - sh[0], ey = By - sh[1], EL = Math.hypot(ex, ey) || 1, mx = -ey / EL, my = ex / EL;
        const P2 = (k, side, along) => pt(sh[0] + ex * along + side * mx * k, sh[1] + ey * along + side * my * k);
        const panel = (sd) => "M" + P2(2, sd, 0) + "L" + P2(12, sd, 0.02) + "L" + P2(16.5, sd, 1) + "L" + P2(3, sd, 1) + "Z";
        A.coatL.setAttribute("d", panel(1)); A.coatR.setAttribute("d", panel(-1));
        A.collar.setAttribute("d", "M" + P2(1.5, 1, -0.02) + "L" + P2(8, 1, 0.03) + "L" + P2(2.5, 1, 0.3) + "Z" +
                                   "M" + P2(1.5, -1, -0.02) + "L" + P2(8, -1, 0.03) + "L" + P2(2.5, -1, 0.3) + "Z");
        const q = (k, along) => [sh[0] + ex * along - mx * k, sh[1] + ey * along - my * k];
        const c0 = q(9.5, 0.66);
        A.pocket.setAttribute("d", "M" + pt(c0[0] - 3, c0[1]) + "L" + pt(c0[0] + 3, c0[1]) + "L" + pt(c0[0] + 3, c0[1] + 4) + "L" + pt(c0[0] - 3, c0[1] + 4) + "Z");
        const sleeve = (el, ha2) => "M" + pt(sh[0], sh[1] + 1) + "L" + pt(el[0], el[1]) + "L" + pt(el[0] + (ha2[0] - el[0]) * 0.45, el[1] + (ha2[1] - el[1]) * 0.45);
        const d2 = sleeve(lel, lha) + sleeve(rel, rha);
        A.sleeveK.setAttribute("d", d2); A.sleeveW.setAttribute("d", d2);
      }
      if (A.scarf) {
        A.scarf.setAttribute("d", "M" + pt(neck[0] - 7, neck[1] + 2.5) + "Q" + pt(neck[0], neck[1] + 6) + " " + pt(neck[0] + 7, neck[1] + 2.5));
        A.scarf2.setAttribute("d", "M" + pt(neck[0] + 4, neck[1] + 4) + "Q" + pt(neck[0] + 9 + 2 * Math.sin(ha * 3), neck[1] + 13) + " " + pt(neck[0] + 6 + dx * 0.25, neck[1] + 22));
      }
      if (A.watch) {
        const wx = sh[0] + dx * 0.78 + nx * 8, wy = sh[1] + dy * 0.78 + ny * 8;
        A.chain.setAttribute("d", "M" + pt(sh[0] + dx * 0.55, sh[1] + dy * 0.55) + "Q" + pt(wx - 2, wy - 1) + " " + pt(wx, wy - 4));
        A.watch.setAttribute("cx", f1a(wx)); A.watch.setAttribute("cy", f1a(wy));
      }
      const fx = lha[0] - lel[0], fy = lha[1] - lel[1], fl = Math.hypot(fx, fy) || 1, ux = fx / fl, uy = fy / fl;
      if (A.book) A.book.setAttribute("transform", "translate(" + pt(lha[0] + ux * 5, lha[1] + uy * 5) + ") rotate(" + (Math.atan2(uy, ux) * 57.2958 - 90).toFixed(1) + ")");
      if (A.lupa) {
        A.lupah.setAttribute("d", "M" + pt(lha[0] - ux * 2, lha[1] - uy * 2) + "L" + pt(lha[0] + ux * 7, lha[1] + uy * 7));
        A.lupa.setAttribute("cx", f1a(lha[0] + ux * 14)); A.lupa.setAttribute("cy", f1a(lha[1] + uy * 14));
      }
    }

    const beats = [];
    // gesto x clima da fala: em cena triste, séria ou tensa ele não comemora, não dança nem acena (só no 1º segundo)
    const SOMBER = { sad: 1, serious: 1, tense: 1 }, CALM = { cheer: "think", dance: "think", jump: "present", wave: "present" };
    const somber = (t) => { const md = o.mood ? o.mood(t) : null; return !!(md && SOMBER[md.name]); };
    o.beats = (o.beats || []).map((b) => (CALM[b.act] && b.t > 1 && somber(b.t + 0.2) ? { ...b, act: CALM[b.act] } : b));
    (o.beats || []).slice().sort((a, b) => a.t - b.t).forEach((b, i, all) => {
      beats.push(b);
      const nxt = all[i + 1];
      if (b.hold && (!nxt || nxt.t > b.t + b.hold)) beats.push({ t: b.t + b.hold, act: o.rest || "talk" });
    });
    beats.sort((a, b) => a.t - b.t);
    const places = beats.filter((b) => b.place);
    const mk = (cls, txt) => { const e = document.createElement("div"); e.className = cls; e.textContent = txt;
                               e.style.cssText = "position:absolute;left:0;top:0;opacity:0;white-space:nowrap;line-height:1;pointer-events:none"; fxl.appendChild(e); return e; };
    const props = [];
    beats.filter((b) => b.prop).forEach((b) => {
      const items = b.act === "hold2" ? String(b.prop).split(/\s+/).slice(0, 2) : [b.prop];
      items.forEach((txt, n) => props.push({ b, e: mk("gprop", txt), side: items.length === 2 && n === 0 ? 0 : 1 }));
    });
    const shows = beats.filter((b) => b.show).map((b) => {
      const e = mk("gshow", b.show);
      if (o.showBox) {
        const box = o.showBox;
        Object.assign(e.style, { width: box.w + "px", whiteSpace: "normal", textAlign: "center",
          padding: "12px 18px", boxSizing: "border-box", lineHeight: "1.12", fontSize: box.font + "px" });
        let size = box.font;
        while (size > 44 && e.scrollHeight > Math.min(box.h, size * 2.24 + 24)) e.style.fontSize = (--size) + "px";
      }
      return { b, e };
    });
    const syms = beats.filter((b) => SYMBOL[b.act] && b.fx !== false).map((b) => ({ b, e: mk("gsym", b.fx || SYMBOL[b.act]) }));
    const talk = (t) => (o.mouth ? o.mouth(t) : 0);
    const avg = (t, half, n) => { let a = 0; for (let i = 0; i < n; i++) a += talk(t - half + (2 * half * i) / (n - 1)); return a / n; };
    const talkS = (t) => avg(t, 0.12, 7);                       // energia sem o tremido de quadro a quadro
    const phrase = (t) => avg(t, 0.45, 10);                     // quanto está falando nesta frase de gesto
    const accent = (t) => clamp((talkS(t) - avg(t - 0.3, 0.2, 5)) * 2.2, 0, 1);   // subida da energia = ênfase
    const moodAt = (t) => {
      const md = o.mood ? o.mood(t) : null, cur = MOOD[(md && md.name) || "neutral"] || MOOD.neutral;
      if (!md || md.prev == null) return cur;
      const pv = MOOD[md.prev] || MOOD.neutral, u = sm(0, 0.6, t - md.since), r = {};
      FACE_KEYS.forEach((k) => { r[k] = lerp(pv[k], cur[k], u); });
      return r;
    };
    const energy = (t) => moodAt(t).energy * ((PER && PER.energia) || 1);
    const C = { talk, talkS, phrase, accent, energy };

    function placeAt(t) {
      let cur = o.home;
      for (const b of places) {
        if (t < b.t) break;
        const dist = Math.hypot(b.place.x - cur.x, 2.2 * (b.place.y - cur.y));   // ir ao fundo também é andar
        const dur = b.dur || clamp(dist / Math.max(0.1, (cur.s + b.place.s) / 2) / 55, 0.9, 3.2);   // passo natural
        const u = ease(clamp((t - b.t) / dur, 0, 1));
        cur = { x: lerp(cur.x, b.place.x, u), y: lerp(cur.y, b.place.y, u), s: lerp(cur.s, b.place.s, u) };
      }
      return cur;
    }
    function poseOf(b, t, pl) {
      let angle = 1.2;
      if (b && b.target) {
        const tg = b.target(t), sh = [pl.x, pl.y + (HIP0 - TORSO + 4) * pl.s];
        if (tg) angle = clamp(Math.atan2(tg[0] - sh[0], tg[1] - sh[1]), -3.05, 3.05);
        if (Math.abs(angle) < 0.35) angle = 0.35 * (Math.sign(angle) || 1);
      }
      const f = ACTS[(b && b.act) || "idle"] || ACTS.idle;
      return f(t, b ? Math.max(0, t - b.t) : t, { ...C, angle, face: b && b.face });
    }

    let hand = [[0, 0], [0, 0]], place = o.home;
    function poseFull(t) {
      let k = -1;
      while (k + 1 < beats.length && beats[k + 1].t <= t) k++;
      const cur = beats[k], prev = beats[k - 1], pl = placeAt(t);
      let p = poseOf(cur, t, pl), wH = 1;
      if (cur) {
        const d = t - cur.t;
        const wB = ease(clamp(d / 0.28, 0, 1)), wA = outBack(clamp(d / 0.4, 0, 1));
        wH = ease(clamp(d / 0.2, 0, 1));
        if (wA < 1 || wB < 1) p = mix(poseOf(prev, t, pl), p, wB, wA, wH);
      }
      // caminhada: se o lugar está mudando, os pés andam (fase pela distância percorrida: sem deslizar)
      const pa = placeAt(t - 0.05), pb = placeAt(t + 0.05), vx0 = (pb.x - pa.x) / 0.1 / pl.s, vy0 = 2.2 * (pb.y - pa.y) / 0.1 / pl.s;
      const sp = Math.hypot(vx0, vy0), vx = Math.abs(vx0) > 8 ? vx0 : sp * (vy0 < 0 ? 1 : -1) * 0.0001;   // de frente/de costas
      if (sp > 25 && !(cur && cur.act === "run")) {   // correndo, as pernas já seguem o ciclo da corrida
        const ph = (pl.x + 2.2 * pl.y) / pl.s / 9, w = clamp((sp - 25) / 40, 0, 1);
        p.lfx = lerp(p.lfx, -3 + 15 * Math.sin(ph), w); p.rfx = lerp(p.rfx, 3 - 15 * Math.sin(ph), w);
        p.lfy = lerp(p.lfy, -9 * Math.max(0, Math.cos(ph)), w); p.rfy = lerp(p.rfy, -9 * Math.max(0, -Math.cos(ph)), w);
        p.knee = Math.sign(vx) * w; p.lean = lerp(p.lean, 0.08 * Math.sign(vx), w);
        p.lsh = lerp(p.lsh, -0.45 * Math.sin(ph), w); p.rsh = lerp(p.rsh, 0.45 * Math.sin(ph), w);
        p.jump += 2.5 * Math.abs(Math.sin(ph)) * w; if (Math.abs(vx0) > 8) p.look = Math.sign(vx0);
      }
      return { p, cur, prev, wH, pl };
    }
    const faceOf = (b) => (b && ACT_FACE[b.act]) || {};

    function render(t, ov) {
      let p, cur, fx, previous;
      if (ov) {
        cur = { t: 0, act: ov.act || "idle", face: ov.face };
        place = { x: ov.x, y: ov.y, s: ov.s };
        p = poseOf(cur, t, place); fx = faceOf(cur);
      } else {
        const A = poseFull(t), L = poseFull(t - 0.07), Hd = poseFull(t - 0.05);
        p = A.p; cur = A.cur; previous = A.prev; place = A.pl;
        p.lel = L.p.lel; p.rel = L.p.rel;                     // antebraço chega depois (arrasto natural)
        p.tilt = Hd.p.tilt; p.look = Hd.p.look;               // cabeça segue o corpo com atraso
        const f0 = faceOf(A.prev), f1 = faceOf(A.cur); fx = {};
        ["smile", "brow", "asym", "squint", "eye"].forEach((k) => { fx[k] = lerp(f0[k] || 0, f1[k] || 0, A.wH); });
      }
      if (somber(t)) { fx.smile = Math.min(fx.smile || 0, 0); fx.squint = 0; }   // gesto não traz sorriso em cena pesada
      // o corpo é uma peça só: braço que sobe puxa o peito e inclina o tronco; o quadril compensa
      const la = Math.max(0, -p.lsh - 0.5), ra = Math.max(0, p.rsh - 0.5);
      p.lean += 0.03 * (ra - la); p.hipX -= 1.6 * (ra - la); p.crouch -= 0.015 * (la + ra); p.tilt += 0.03 * (ra - la);
      const md = moodAt(t), acc = ov ? 0 : accent(t);
      p.tilt += md.tilt;
      const face = cur && cur.face ? cur.face : 1;
      const tm = talk(t), m = p.mopen >= 0 ? Math.max(p.mopen, tm * 0.7) : tm;
      const mw = o.mouthW ? o.mouthW(t) : 0.5;

      const hip = [p.hipX, HIP0 + p.crouch * 28 - p.jump];
      const lf = [p.lfx, p.lfy - p.jump * 0.35], rf = [p.rfx, p.rfy - p.jump * 0.35];
      // joelhos: para fora parado; para a frente (sentido do passo) andando/correndo
      const kd = p.knee || 0, lk = leg(hip, lf, lerp(1, -Math.sign(kd) || 1, Math.abs(kd))), rk = leg(hip, rf, lerp(-1, -Math.sign(kd) || -1, Math.abs(kd)));
      const neck = [hip[0] + TORSO * Math.sin(p.lean) - 0.45 * p.hipX, hip[1] - TORSO * Math.cos(p.lean)];
      const sh = [neck[0] - 4 * Math.sin(p.lean), neck[1] + 4 * Math.cos(p.lean)];
      const arm = (s, e) => { const ua = p.lean + s, el = [sh[0] + UPPER * Math.sin(ua), sh[1] + UPPER * Math.cos(ua)];
                              const fa = ua + e; return [el, [el[0] + FORE * Math.sin(fa), el[1] + FORE * Math.cos(fa)]]; };
      const [lel, lha] = arm(p.lsh, p.lel), [rel, rha] = arm(p.rsh, p.rel);
      if (!ov && cur && cur.act === 'reach' && cur.target) {
        const tg=cur.target(t);
        if(tg){
          const tx=(tg[0]-place.x)/(place.s*face), ty=(tg[1]-place.y)/place.s;
          const dx=tx-sh[0],dy=ty-sh[1],d0=Math.hypot(dx,dy)||1;
          const d=clamp(d0,Math.abs(UPPER-FORE)+.01,UPPER+FORE-.01),ux=dx/d0,uy=dy/d0;
          const a=(UPPER*UPPER-FORE*FORE+d*d)/(2*d),h=Math.sqrt(Math.max(0,UPPER*UPPER-a*a));
          const elbow=[sh[0]+ux*a-uy*h,sh[1]+uy*a+ux*h],handGoal=[sh[0]+ux*d,sh[1]+uy*d];
          // Fases consecutivas mantêm o contato; reiniciar o blend faria a mão saltar.
          const w=previous && previous.act==='reach' ? 1 : sm(0,.35,t-cur.t);
          for(let j=0;j<2;j++){rel[j]=lerp(rel[j],elbow[j],w);rha[j]=lerp(rha[j],handGoal[j],w);}
        }
      }
      const ha = p.lean * 0.6 + p.tilt + 0.04 * talkS(t);
      const head = [neck[0] + 22 * Math.sin(ha), neck[1] - 22 * Math.cos(ha) + 1.6 * acc + 1.5 * md.down];
      const f2 = (a) => a[0].toFixed(1) + "," + a[1].toFixed(1);
      // curva que passa perto da junta (braço e perna sem "dobra de régua"; o corpo vira uma linha só)
      const soft = (a, j, b, k = 0.75) => [lerp(j[0], 2 * j[0] - (a[0] + b[0]) / 2, k), lerp(j[1], 2 * j[1] - (a[1] + b[1]) / 2, k)];
      const spine = [(hip[0] + neck[0]) / 2 + 0.35 * p.hipX + 10 * p.lean, (hip[1] + neck[1]) / 2];
      const d = "M" + f2(lf) + "Q" + f2(soft(lf, lk, hip, 0.3)) + " " + f2(hip) + "Q" + f2(soft(hip, rk, rf, 0.3)) + " " + f2(rf)
              + "M" + f2(hip) + "Q" + f2(spine) + " " + f2(neck)
              + "M" + f2(lha) + "Q" + f2(soft(lha, lel, sh)) + " " + f2(sh) + "Q" + f2(soft(sh, rel, rha)) + " " + f2(rha);
      P.k.setAttribute("d", d); P.w.setAttribute("d", d);
      P.hk.setAttribute("cx", head[0]); P.hk.setAttribute("cy", head[1]); P.hk.setAttribute("r", R + 3.4);
      P.hw.setAttribute("cx", head[0]); P.hw.setAttribute("cy", head[1]); P.hw.setAttribute("r", R);
      drawAcc(head, ha, neck, sh, hip, lel, lha, rel, rha);
      // rosto: olhar, piscada, sobrancelhas (clima + ação + ênfase da fala) e boca com formato
      const lx = 4.5 * p.look, ly = 1.4 * md.down, mdi = o.mood ? o.mood(t) : null;
      const blink = (t % 3.7) < 0.11 || ((t + 1.3) % 5.9) < 0.09 || (mdi && t - mdi.since >= 0 && t - mdi.since < 0.1);
      const squint = clamp(fx.squint || 0, 0, 1), eyeR = 1.7 + 0.5 * (fx.eye || 0);
      P.eyes.forEach((e, n) => { e.setAttribute("cx", head[0] + lx + (n ? 5.5 : -5.5)); e.setAttribute("cy", head[1] - 3 + ly);
                                  e.setAttribute("rx", eyeR); e.setAttribute("ry", blink ? 0.35 : eyeR * (1 - 0.55 * squint)); });
      const raise = md.brow + (fx.brow || 0) + (p.brow > 0.2 ? 0.8 * p.brow : 0) + 0.7 * acc;
      const asym = md.asym + (fx.asym || 0), bIn = md.browIn;   // bIn > 0: pontas de dentro sobem (triste); < 0: descem
      const brow = (sx) => {
        const yb = head[1] - 8.5 + ly - 1.8 * raise - (sx > 0 ? 1.6 * asym : 0);
        const xo = head[0] + lx + sx * 8.5, xi = head[0] + lx + sx * 2.8, xm = head[0] + lx + sx * 5.6;
        return "M" + xo.toFixed(1) + "," + (yb + 0.8).toFixed(1) + "Q" + xm.toFixed(1) + "," + (yb - 0.9).toFixed(1) +
               " " + xi.toFixed(1) + "," + (yb - 1.6 * bIn).toFixed(1);
      };
      P.brow.setAttribute("d", brow(-1) + brow(1));
      // boca: fechada = linha que sorri ou entristece; aberta = abertura com largura pelo som (i/e estica, o/u arredonda)
      const smile = clamp(md.smile + (fx.smile || 0), -1, 1.3);
      const mx = head[0] + lx, my = head[1] + 7 + ly * 0.6, cy = my - 1.2 * smile;
      const hw = clamp(3.4 + 2.4 * mw * (0.3 + m) + 1.3 * Math.max(0, smile) - 1.3 * m * (1 - mw), 2.6, 8);
      const f1 = (v) => v.toFixed(1);
      if (m < 0.06) {
        P.mouth.setAttribute("d", "M" + f1(mx - hw) + "," + f1(cy) + "Q" + f1(mx) + "," + f1(cy + 2.6 * smile) + " " + f1(mx + hw) + "," + f1(cy));
        P.mouth.setAttribute("fill", "none");
      } else {
        const top = cy - 1.6 * m + 1.1 * Math.max(0, smile), bot = cy + 9 * m + 1.4 * Math.max(0, smile) * m;
        P.mouth.setAttribute("d", "M" + f1(mx - hw) + "," + f1(cy) + "Q" + f1(mx) + "," + f1(top) + " " + f1(mx + hw) + "," + f1(cy) +
                                  "Q" + f1(mx) + "," + f1(bot) + " " + f1(mx - hw) + "," + f1(cy) + "Z");
        P.mouth.setAttribute("fill", "#111");
      }
      const air = clamp(p.jump / 30, 0, 1);
      P.sh.setAttribute("cx", hip[0] * 0.5); P.sh.setAttribute("cy", 2); P.sh.setAttribute("rx", 26 * (1 - 0.4 * air)); P.sh.setAttribute("ry", 4.5 * (1 - 0.4 * air));
      if (o.bounds) {
        const r=g.getBBox(), x1=place.x+Math.min(r.x*place.s*face,(r.x+r.width)*place.s*face), x2=place.x+Math.max(r.x*place.s*face,(r.x+r.width)*place.s*face);
        place={...place,x:place.x+Math.max(0,o.bounds.left-x1)-Math.max(0,x2-o.bounds.right)};
      }
      g.setAttribute("transform", "translate(" + place.x.toFixed(1) + "," + place.y.toFixed(1) + ") scale(" + (place.s * face) + "," + place.s + ")");
      const pg = (a) => [place.x + a[0] * place.s * face, place.y + a[1] * place.s];
      hand = [pg(lha), pg(rha)];
      const headP = pg(head);

      // adereço na mão (direita; em hold2 um em cada mão)
      props.forEach(({ b, e, side }) => {
        const end = b.until || (b.t + (b.hold || 1.5));
        const u = clamp((t - b.t - 0.12) / 0.3, 0, 1), out = clamp((t - (end - 0.2)) / 0.2, 0, 1);
        if (t < b.t + 0.12 || t > end) { e.style.opacity = 0; return; }
        const h = hand[side], fs = 30 * place.s;
        e.style.fontSize = fs + "px";
        e.style.opacity = 1 - out;
        e.style.transform = "translate(" + (h[0] - fs * 0.5) + "px," + (h[1] - fs * 1.05) + "px) scale(" + Math.max(0, back(u) * (1 - out)) + ")";
      });
      shows.forEach(({ b, e }) => {
        const t0 = b.t + 0.2, fly = 0.7, until = b.until || b.t + 2.4;
        if (t < t0 || t > until) { e.style.opacity = 0; return; }
        if (o.showBox) {
          const box = o.showBox, u = clamp((t - t0) / 0.2, 0, 1);
          e.style.opacity = u * (1 - clamp((t - (until - 0.2)) / 0.2, 0, 1));
          e.style.transform = "translate(" + box.x + "px," + (box.y + 16 * (1 - u)) + "px) translate(-50%,-50%)";
          return;
        }
        const u = clamp((t - t0) / fly, 0, 1), eu = out3(u), h = hand[1];
        const to = typeof b.to === "function" ? b.to(t) : (b.to || [540, 640]);
        const ctl = [lerp(h[0], to[0], 0.3), Math.min(h[1], to[1]) - 260];
        const x = (1 - eu) * (1 - eu) * h[0] + 2 * (1 - eu) * eu * ctl[0] + eu * eu * to[0];
        const y = (1 - eu) * (1 - eu) * h[1] + 2 * (1 - eu) * eu * ctl[1] + eu * eu * to[1];
        e.style.opacity = Math.min(1, u * 4) * (1 - clamp((t - (until - 0.3)) / 0.3, 0, 1));
        e.style.transform = "translate(" + x + "px," + y + "px) translate(-50%,-50%) scale(" + (0.25 + 0.75 * back(u)) + ") rotate(" + (1 - eu) * -25 + "deg)";
      });
      syms.forEach(({ b, e }) => {
        const u = clamp((t - b.t - 0.1) / 1.2, 0, 1);
        if (t < b.t + 0.1 || u >= 1) { e.style.opacity = 0; return; }
        const fs = 26 * place.s;
        e.style.fontSize = fs + "px";
        e.style.opacity = Math.sin(u * Math.PI);
        e.style.transform = "translate(" + (headP[0] - e.offsetWidth / 2 + 10 * Math.sin(u * 6)) + "px," + (headP[1] - (R + 16) * place.s - 40 * u * place.s) + "px) scale(" + (0.6 + 0.4 * back(Math.min(1, u * 3))) + ")";
      });
    }
    // sons do boneco, tirados do mesmo movimento que desenha: passos quando o pé toca o chão, e um som por ação
    // (beat.sound: "" = automático, "none" = mudo, ou o nome de um som). pan pela posição x na tela.
    const ACT_SOUND = { surprise: [["boing", 0.02]], think: [["bubble", 0.1]], shrug: [["bubble", 0.05]],
                        cheer: [["sparkle", 0.1], ["land", 1 / 2.2], ["land", 2 / 2.2], ["land", 3 / 2.2]], kick: [["fly", 0.15]] };
    function sounds(D, T0 = 0) {   // instantes em [T0, T0 + D) (T0 = início do segmento, no wide)
      const W = o.width || 1080, ev = [], pan = (x) => clamp((x / W - 0.5) * 1.2, -0.6, 0.6);
      const add = (t, kind) => { if (t >= T0 && t < T0 + D) ev.push({ t: +t.toFixed(3), kind, pan: +pan(placeAt(t).x).toFixed(2) }); };
      let prev = null;
      for (let t = T0; t < T0 + D; t += 1 / 60) {
        let k = -1; while (k + 1 < beats.length && beats[k + 1].t <= t) k++;
        const b = beats[k], pl = placeAt(t), pa = placeAt(t - 0.05), pb = placeAt(t + 0.05);
        const vx = (pb.x - pa.x) / 0.1 / pl.s;
        let ph = null, kind = "step";
        if (b && b.act === "run") { ph = t * 13; kind = "run_step"; }
        else if (Math.abs(vx) > 28) ph = pl.x / pl.s / 9;
        if (ph === null) { prev = null; continue; }
        const s = Math.cos(ph) > 0;
        if (prev !== null && s !== prev) add(t, kind);          // um pé acabou de pousar
        prev = s;
      }
      beats.forEach((b) => {
        if (b.sound === "none") return;
        const list = [];
        if (b.show) list.push(["appear", 0.2], ["fly", 0.55]);
        else if (b.prop) list.push(["poof", 0.12]);
        (ACT_SOUND[b.act] || []).forEach((x) => list.push(x));
        if (b.sound) list.splice(0, list.length ? 1 : 0, [b.sound, list.length ? list[0][1] : 0.1]);
        list.forEach(([kind, dt]) => { if (!(kind === "land" && b.hold && dt > b.hold)) add(b.t + dt, kind); });
      });
      return ev.sort((a, b) => a.t - b.t);
    }
    return { render, hand: () => hand, place: () => place, sounds };
  };

  /* Diretor automático dos formatos do zero (vertical e wide): ações por tipo de cena; `scene.beats` (Scene.guide)
     substitui o automático daquela cena. O template guarda nas cenas os elementos para onde apontar/voar:
     s.numEl (stat), s.itemEls (bullets), s.colEls (compare), s.cardEl (imagem card), s.sceneEl (a cena).
     opts: {home, fmt(v, d), start (é o começo do vídeo?), pointAt: {up, left, right}: [x, y], placeScale,
            offset (s): render por segmento (wide); cenas e cues em tempo local, beats/last_word em tempo absoluto,
            e o boneco anda no tempo ABSOLUTO (respiração e gestos contínuos entre segmentos)} */
  window.Guide.direct = function (V, opts) {
    const H = opts.home, beats = [], ask = (txt) => /\?/.test(txt || "");
    const center = (el) => () => { const r = el.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
    const B = (t, act, extra) => beats.push({ t: Math.max(0, t), act, hold: 1.3, ...extra });
    const P = opts.pointAt, O = opts.offset || 0;
    V.scenes.forEach((s, k) => {
      const t0 = s.start + O, cue = (i) => (s.cues && s.cues[i] != null ? s.cues[i] + O : t0 + 0.5 + i * 0.9);
      if (k === 0 && opts.start && s.kind !== "set") B(0.25, "wave", { hold: 1.2 });
      if (s.kind === "set" && s.set && s.set.page) {   // cenário: o boneco ATUA dentro dele
        const S = s.set, pg = (n) => S.page[n] || S.page[S.start];
        const t1 = t0 + s.dur, nxt = V.scenes[k + 1], mine = (s.beats || []).map((b) => b.t);
        const free = (t) => !mine.some((m) => Math.abs(m - t) < 0.8);
        // ação logo no começo que exige um ponto (a maçã cai em 2 s): ele já começa lá
        const firstSpot = (S.events || []).find((e) => e.spot && S.page[e.spot]);
        let here = firstSpot && firstSpot.t + O - t0 < 3.2 ? firstSpot.spot : S.start;
        const tIn = t0;
        beats.push({ t: tIn, act: k === 0 && opts.start ? "wave" : "talk", hold: 1.2, place: pg(here), dur: 0.01 });
        if (!(S.events || []).some((e) => e.t + O < t0 + 2.2) && free(t0 + 1.2))
          B(t0 + 1.2, "point", { target: () => S.focusPage, hold: 1.2 });
        (S.events || []).forEach((e) => {
          const te = e.t + O;
          if (e.spot && e.spot !== here && S.page[e.spot]) {   // vai até onde a ação acontece (chega antes dela)
            const a = pg(here), b = pg(e.spot), walk = Math.min(3.2, Math.max(0.9, Math.hypot(b.x - a.x, 2.2 * (b.y - a.y)) / ((a.s + b.s) / 2) / 55));
            beats.push({ t: Math.max(tIn + 0.05, te - walk - 0.25), act: "talk", hold: 0.1, place: b });
            here = e.spot;
          }
          if (e.react && free(te + (e.delay || 0))) {
            const nb = { t: te + (e.delay || 0), act: e.react, hold: e.hold || 1.2 };
            if (e.react === "point" || e.react === "reach") nb.target = () => S.focusPage;
            beats.push(nb);
          }
        });
        (s.beats || []).forEach((b) => {
          const nb = { t: b.t, act: b.act, hold: b.hold, prop: b.prop || undefined, show: b.show || undefined,
                       to: b.to, sound: b.sound || undefined, until: b.show ? Math.min(t1, b.t + 2.6) : undefined };
          if (b.spot && S.page[b.spot]) { nb.place = pg(b.spot); here = b.spot; }
          if (b.act === "point" || b.act === "reach") nb.target = () => (b.point_to === "show" && b.to) || S.focusPage;
          beats.push(nb);
        });
        if (!nxt || nxt.kind !== "set") beats.push({ t: t1, act: "talk", hold: 0.1, place: H, dur: 0.01 });
        return;
      }
      // ênfases: data sai da mão e vira o texto grande; frase de impacto, ele aponta; nome, ele apresenta
      (s.say || []).forEach((x) => {
        if (!x.el) return;
        if (x.style === "date") B(x.t + O - 0.55, "present", { show: x.text.replace(/\*/g, ""), to: center(x.el), until: x.ta + O + 0.05, hold: 1.1 });
        else if (x.style === "big") B(x.ta + O - 0.1, "point", { target: center(x.el), hold: 1.2 });
        else B(x.ta + O - 0.1, "present", { hold: 1.2 });
      });
      // fotos que entram na palavra: a cada duas, ele aponta para a nova foto (olha para a cena)
      // opts.everyShot (vertical, foto como objeto): reage a TODA foto que cai, alternando apontar e alcançar a impressão
      (s.shots || []).forEach((sh, k) => {
        if (!k || (!opts.everyShot && k % 2 !== 1)) return;
        if ((s.say || []).some((x) => Math.abs(x.t - sh.start) < 1.5) || (s.beats || []).some((b) => Math.abs(b.t - O - sh.start) < 1.5)) return;
        const pr = opts.everyShot && s.printEls && s.printEls[k];
        const target = pr ? center(pr) : () => P.shot || [1150, 430];
        B(sh.start + O + (opts.everyShot ? 0.35 : 0.2), opts.everyShot && k % 2 === 0 ? "reach" : "point", { target, hold: 0.9 });
      });
      if ((s.beats || []).length) {           // o roteiro mandou: segue o roteiro
        s.beats.forEach((b) => {
          const nb = { t: b.t, act: b.act, hold: b.hold, prop: b.prop || undefined, show: b.show || undefined,
                       to: b.to, sound: b.sound || undefined, until: b.show ? Math.min(t0 + s.dur, b.t + 2.6) : undefined };
          if (b.place != null) nb.place = { x: H.x + (b.place - 540) * (opts.placeScale || 0.5), y: H.y, s: H.s };
          if (b.act === "point") nb.target = () => P[b.point_to] || (b.point_to === "show" && b.to) || P.right;
          beats.push(nb);
        });
        return;
      }
      const main = s.cardEl || s.sceneEl;
      if (s.kind === "chapter") B(t0 + 0.3, "present", { hold: 1.6 });
      else if (s.kind === "title" && k === 0 && opts.start) { if (ask(s.heading) || ask(s.text)) B(t0 + 1.5, "think", { hold: 1.4 }); }
      else if (s.kind === "title") B(t0 + 0.25, ask(s.heading) || ask(s.text) ? "think" : "present", { hold: 1.4 });
      else if (s.kind === "kinetic" && ask(s.text)) B(t0 + 0.4, "think", { hold: 1.4 });
      else if (s.kind === "stat" && s.numEl) {   // o número sai da mão e vira o número grande
        const txt = (s.prefix || "") + opts.fmt(s.value || 0, s.decimals || 0) + (s.suffix ? " " + s.suffix : "");
        B(t0 + 0.02, "present", { show: txt, to: center(s.numEl), until: t0 + 0.95, hold: 0.9 });
        B(t0 + 0.95, "cheer", { hold: 1.0 });
      } else if (s.kind === "bullets" && s.itemEls) s.itemEls.forEach((el, i) => B(cue(i) - 0.05, "point", { target: center(el), hold: 0.9 }));
      else if (s.kind === "compare" && s.colEls) {
        B(cue(0) - 0.05, "point", { target: center(s.colEls[0]), hold: 1.0 });
        B(cue(s.items.length) - 0.05, "point", { target: center(s.colEls[1]), hold: 1.0 });
      } else if (s.kind === "quote") B(t0 + 0.3, "present", { hold: 1.6 });
      else if (["image", "timeline", "chart", "map"].includes(s.kind) && main) B((s.cues && s.cues[0] != null ? cue(0) : t0 + 0.45) - 0.05, "point", { target: center(main), hold: 1.5 });
    });
    const FWs = V.finale || [];
    if (FWs.length && opts.finalPlace) {     // fechamento: anda até o meio, apresenta a frase, comemora na última palavra
      const F0 = FWs[0].s + O - 0.2, last = FWs[FWs.length - 1].s + O;
      for (let i = beats.length - 1; i >= 0; i--) if (beats[i].t >= F0 - 0.3) beats.splice(i, 1);
      B(F0, "present", { place: opts.finalPlace, dur: 1.1, hold: Math.max(0.6, last - F0 - 0.4) });
      B(last - 0.1, "cheer", { hold: 0 });
    } else if (V.last_word != null) B(V.last_word - 0.1, "wave", { hold: 0 });
    return beats;
  };

  /* Fechamento sincronizado (todos os formatos do zero): a última frase da narração aparece no centro, palavra por
     palavra no instante em que é falada (a falada em destaque), sem tempo extra no vídeo; `outro` opcional logo
     abaixo, depois da última palavra. words: [{text, s, e, hl}] (s locais). Devolve {F0, render(t) -> 0..1}. */
  window.Guide.finale = function (box, words, o = {}) {
    const win = (t, a, b) => clamp((t - a) / (b - a), 0, 1);
    const FW = (words || []).map((w) => {
      const sp = document.createElement("span"); sp.className = "fw" + (w.hl ? " hl" : ""); sp.textContent = w.text;
      box.appendChild(sp); box.appendChild(document.createTextNode(" "));
      return { ...w, sp };
    });
    const F0 = FW.length ? FW[0].s - 0.2 : Infinity;
    let outro = null;
    if (o.outro && FW.length) { outro = document.createElement("div"); outro.className = "fin-outro"; outro.textContent = o.outro; box.appendChild(outro); }
    function render(t) {
      FW.forEach((w) => {
        const u = win(t, w.s - 0.05, w.s + 0.25);
        w.sp.style.opacity = u;
        w.sp.style.transform = "translateY(" + (1 - out3(u)) * 50 + "px) scale(" + (0.75 + 0.25 * back(u)) + ")";
        w.sp.className = "fw" + (w.hl ? " hl" : "") + (t >= w.s && t < w.e + 0.05 ? " on" : "");
      });
      if (outro) {
        const u2 = win(t, FW[FW.length - 1].e, FW[FW.length - 1].e + 0.35);
        outro.style.opacity = u2; outro.style.transform = "translateY(" + (1 - out3(u2)) * 40 + "px) scale(" + (0.8 + 0.2 * back(u2)) + ")";
      }
      return ease(win(t, F0, F0 + 0.35));
    }
    return { F0, render, words: FW };
  };

  // liga boca e clima aos dados do vídeo: {mouth: [30/s], mouth_w: [30/s], moods: [[t_s, nome], ...]}
  window.Guide.speech = function (V) {
    const at = (arr, t, d) => (arr && arr.length ? (arr[clamp(Math.floor(t * 30), 0, arr.length - 1)] ?? d) : d);
    const ms = (V.moods || []).slice().sort((a, b) => a[0] - b[0]);
    return {
      mouth: (t) => at(V.mouth, t, 0),
      mouthW: (t) => at(V.mouth_w, t, 0.5),
      persona: V.persona || null,
      mood: (t) => {
        let k = -1; while (k + 1 < ms.length && ms[k + 1][0] <= t) k++;
        if (k < 0) return { name: "neutral", prev: null, since: -9 };
        let j = k; while (j > 0 && ms[j - 1][1] === ms[k][1]) j--;   // início do trecho com o mesmo clima
        return { name: ms[k][1], prev: j > 0 ? ms[j - 1][1] : null, since: j > 0 ? ms[j][0] : -9 };
      },
    };
  };
})();
