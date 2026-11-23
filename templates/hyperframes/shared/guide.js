/*
  guide.js (v2) — o apresentador: boneco palito de traço fino e cabeça redonda, animado por código.

  Sem estado: tudo é função de t (qualquer quadro pode ser renderizado sozinho, em paralelo).

  const g = Guide(svgLayer, {
    home: {x, y, s},        // posição dos PÉS na página e escala (s=1 -> ~135 px de altura)
    beats: [...],           // ações no tempo (abaixo)
    mouth: (t) => 0..1,     // energia da fala (envelope do áudio) -> boca, cabeça e gestos
    fxLayer: elemento HTML  // onde surgem objetos (adereços, objetos que voam, símbolos ? ! ♪ ✨)
  });
  g.render(t, ov?)          // ov = {x, y, s, face, act} controla de fora (ex.: correndo numa rota)

  beat = { t, act, hold, target(t)->[x,y], prop: "📍", show: "37", to: [x,y] | fn, until, place: {x,y,s}, face, fx }
    act: idle | talk | point | wave | think | shrug | surprise | cheer | present (palma para cima, objeto na mão) |
         hold2 (dois objetos, um em cada mão) | count | dance | crouch | kick | run   (caminhar é automático ao mudar place)
    prop: emoji/texto que aparece NA mão (fica enquanto durar a ação); show: objeto que sai da mão e voa até `to`.

  Rig: pés plantados no chão com IK de 2 ossos (joelhos dobram de verdade quando o quadril desce, balança ou pula);
  braços em FK com cotovelo relativo; mistura por grupo (corpo 0,28 s; braços 0,4 s com leve passada do ponto;
  cabeça 0,2 s); respiração, troca de apoio, piscadas, cabeça acompanha a fala; gestos de fala abertos que mudam
  a cada frase de gesto; caminhada com passos que não deslizam quando `place` muda.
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
             lsh: -0.16 - 0.03 * Math.sin(t * 1.1), lel: 0.22, rsh: 0.16 + 0.03 * Math.sin(t * 1.3 + 1), rel: -0.22,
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
    const b = relaxed(t), m = c.talk(t), slot = Math.floor(t / 0.95), u = (t / 0.95) - slot;
    const g0 = GESTS[Math.floor(hash(slot) * GESTS.length)], g1 = GESTS[Math.floor(hash(slot + 1) * GESTS.length)];
    const w = sm(0.55, 1.0, u), amt = clamp(c.talkAvg(t) * 1.6, 0, 1);
    ARMS.forEach((k) => { b[k] = lerp(b[k], lerp(g0[k], g1[k], w), amt); });
    b.lsh -= 0.08 * m; b.rsh += 0.08 * m;           // batida na sílaba forte
    b.tilt += 0.06 * Math.sin(t * 2.7) * amt; b.jump += 1.2 * m;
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
  const SYMBOL = { think: "?  ?  ?", surprise: "!", cheer: "✨", dance: "♪", shrug: "?" };

  function mix(a, b, wBody, wArms, wHead) {
    const o = {};
    BODY.forEach((k) => { o[k] = lerp(a[k], b[k], wBody); });
    ARMS.forEach((k) => { o[k] = lerp(a[k], b[k], wArms); });
    HEAD.forEach((k) => { o[k] = k === "mopen" ? (wHead < 0.5 ? a[k] : b[k]) : lerp(a[k], b[k], wHead); });
    return o;
  }

  function leg(hip, foot, out) {  // IK de 2 ossos; joelho dobra para fora (vista de frente)
    const dx = foot[0] - hip[0], dy = foot[1] - hip[1], d = Math.min(Math.hypot(dx, dy), THIGH + SHIN - 0.01);
    const a = Math.acos(clamp((THIGH * THIGH + d * d - SHIN * SHIN) / (2 * THIGH * d), -1, 1));
    const base = Math.atan2(dy, dx) + out * a;
    return [hip[0] + THIGH * Math.cos(base), hip[1] + THIGH * Math.sin(base)];
  }

  window.Guide = function (layer, o) {
    const g = document.createElementNS(NS, "g");
    layer.appendChild(g);
    g.innerHTML = '<ellipse class="shadow" fill="rgba(0,0,0,0.35)"/><path class="k"/><path class="w"/>' +
      '<circle class="hk"/><circle class="hw"/><path class="brow" fill="none"/>' +
      '<circle class="eye" fill="#111"/><circle class="eye" fill="#111"/><ellipse class="mouth" fill="#111"/>';
    const P = { k: g.querySelector("path.k"), w: g.querySelector("path.w"), hk: g.querySelector(".hk"), hw: g.querySelector(".hw"),
                eyes: g.querySelectorAll(".eye"), mouth: g.querySelector(".mouth"), brow: g.querySelector(".brow"), sh: g.querySelector(".shadow") };
    P.k.setAttribute("style", "stroke:rgba(8,10,18,0.85);stroke-width:7.5;stroke-linecap:round;stroke-linejoin:round;fill:none");
    P.w.setAttribute("style", "stroke:#fff;stroke-width:3.6;stroke-linecap:round;stroke-linejoin:round;fill:none");
    P.brow.setAttribute("style", "stroke:#111;stroke-width:1.6;stroke-linecap:round");
    P.hk.setAttribute("fill", "rgba(8,10,18,0.85)"); P.hw.setAttribute("fill", "#fff");
    const fxl = o.fxLayer || o.showLayer || document.body;

    const beats = [];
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
    const shows = beats.filter((b) => b.show).map((b) => ({ b, e: mk("gshow", b.show) }));
    const syms = beats.filter((b) => SYMBOL[b.act] && b.fx !== false).map((b) => ({ b, e: mk("gsym", b.fx || SYMBOL[b.act]) }));
    const talk = (t) => (o.mouth ? o.mouth(t) : 0);
    const talkAvg = (t) => (talk(t - 0.3) + talk(t - 0.15) + talk(t) + talk(t + 0.15)) / 4;
    const C = { talk, talkAvg };

    function placeAt(t) {
      let cur = o.home;
      for (const b of places) {
        if (t < b.t) break;
        const dur = b.dur || 0.9, u = ease(clamp((t - b.t) / dur, 0, 1));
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
    function render(t, ov) {
      let k = -1;
      while (k + 1 < beats.length && beats[k + 1].t <= t) k++;
      let cur = beats[k], prev = beats[k - 1];
      if (ov) { cur = { t: 0, act: ov.act || "idle", face: ov.face }; prev = null; }
      place = ov ? { x: ov.x, y: ov.y, s: ov.s } : placeAt(t);
      let p = poseOf(cur, t, place);
      if (cur && !ov) {
        const d = t - cur.t;
        const wB = ease(clamp(d / 0.28, 0, 1)), wA = outBack(clamp(d / 0.4, 0, 1)), wH = ease(clamp(d / 0.2, 0, 1));
        if (wA < 1 || wB < 1) p = mix(poseOf(prev, t, place), p, wB, wA, wH);
      }
      // caminhada: se o lugar está mudando, os pés andam (fase pela distância percorrida: sem deslizar)
      if (!ov) {
        const pa = placeAt(t - 0.05), pb = placeAt(t + 0.05), vx = (pb.x - pa.x) / 0.1 / place.s;
        if (Math.abs(vx) > 25) {
          const ph = place.x / place.s / 16, w = clamp((Math.abs(vx) - 25) / 40, 0, 1);
          p.lfx = lerp(p.lfx, -3 + 15 * Math.sin(ph), w); p.rfx = lerp(p.rfx, 3 - 15 * Math.sin(ph), w);
          p.lfy = lerp(p.lfy, -9 * Math.max(0, Math.cos(ph)), w); p.rfy = lerp(p.rfy, -9 * Math.max(0, -Math.cos(ph)), w);
          p.knee = Math.sign(vx) * w; p.lean = lerp(p.lean, 0.08 * Math.sign(vx), w);
          p.lsh = lerp(p.lsh, -0.45 * Math.sin(ph), w); p.rsh = lerp(p.rsh, 0.45 * Math.sin(ph), w);
          p.jump += 2.5 * Math.abs(Math.sin(ph)) * w; p.look = Math.sign(vx);
        }
      }
      const face = cur && cur.face ? cur.face : 1;
      const m = p.mopen >= 0 ? p.mopen : talk(t);

      const hip = [p.hipX, HIP0 + p.crouch * 28 - p.jump];
      const lf = [p.lfx, p.lfy - p.jump * 0.35], rf = [p.rfx, p.rfy - p.jump * 0.35];
      // joelhos: para fora parado; para a frente (sentido do passo) andando/correndo
      const kd = p.knee || 0, lk = leg(hip, lf, lerp(1, -Math.sign(kd) || 1, Math.abs(kd))), rk = leg(hip, rf, lerp(-1, -Math.sign(kd) || -1, Math.abs(kd)));
      const neck = [hip[0] + TORSO * Math.sin(p.lean), hip[1] - TORSO * Math.cos(p.lean)];
      const sh = [neck[0] - 4 * Math.sin(p.lean), neck[1] + 4 * Math.cos(p.lean)];
      const arm = (s, e) => { const ua = p.lean + s, el = [sh[0] + UPPER * Math.sin(ua), sh[1] + UPPER * Math.cos(ua)];
                              const fa = ua + e; return [el, [el[0] + FORE * Math.sin(fa), el[1] + FORE * Math.cos(fa)]]; };
      const [lel, lha] = arm(p.lsh, p.lel), [rel, rha] = arm(p.rsh, p.rel);
      const ha = p.lean * 0.6 + p.tilt + 0.05 * talk(t);
      const head = [neck[0] + 22 * Math.sin(ha), neck[1] - 22 * Math.cos(ha)];
      const f2 = (a) => a[0].toFixed(1) + "," + a[1].toFixed(1);
      const d = "M" + f2(lf) + "L" + f2(lk) + "L" + f2(hip) + "L" + f2(rk) + "L" + f2(rf) + "M" + f2(hip) + "L" + f2(neck)
              + "M" + f2(lha) + "L" + f2(lel) + "L" + f2(sh) + "L" + f2(rel) + "L" + f2(rha);
      P.k.setAttribute("d", d); P.w.setAttribute("d", d);
      P.hk.setAttribute("cx", head[0]); P.hk.setAttribute("cy", head[1]); P.hk.setAttribute("r", R + 3.4);
      P.hw.setAttribute("cx", head[0]); P.hw.setAttribute("cy", head[1]); P.hw.setAttribute("r", R);
      const lx = 4.5 * p.look, blink = (t % 3.7) < 0.11 || ((t + 1.3) % 5.9) < 0.09;
      P.eyes.forEach((e, n) => { e.setAttribute("cx", head[0] + lx + (n ? 5.5 : -5.5)); e.setAttribute("cy", head[1] - 3);
                                  e.setAttribute("r", blink ? 0.5 : 1.7); });
      const by = head[1] - 8 - 1.6 * p.brow;
      P.brow.setAttribute("d", p.brow > 0.2 ? "M" + (head[0] + lx - 8) + "," + (by + 1) + "L" + (head[0] + lx - 3) + "," + by +
                          "M" + (head[0] + lx + 3) + "," + by + "L" + (head[0] + lx + 8) + "," + (by + 1) : "");
      P.mouth.setAttribute("cx", head[0] + lx); P.mouth.setAttribute("cy", head[1] + 7);
      P.mouth.setAttribute("rx", 3.2 + 1.2 * m); P.mouth.setAttribute("ry", 0.7 + 4.6 * m);
      const air = clamp(p.jump / 30, 0, 1);
      P.sh.setAttribute("cx", hip[0] * 0.5); P.sh.setAttribute("cy", 2); P.sh.setAttribute("rx", 26 * (1 - 0.4 * air)); P.sh.setAttribute("ry", 4.5 * (1 - 0.4 * air));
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
    return { render, hand: () => hand, place: () => place };
  };
})();
