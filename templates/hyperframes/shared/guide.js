/*
  guide.js — o apresentador dos vídeos: boneco palito de cabeça redonda, animado por código (sem estado: pose(t)).

  const g = Guide(svgLayer, {
    home: {x, y, s},            // posição do QUADRIL na página e escala (s=1 -> 100 px de altura de corpo)
    beats: [{t, act, hold, target, show, to, until, place, face}],   // ações no tempo (ver ACTS)
    mouth: (t) => 0..1,         // abertura da boca (envelope do áudio da narração)
    showLayer: elemento HTML para os objetos que saem da mão (números, fórmulas, emojis)
  });
  g.render(t)

  ACTS: idle, explain (gesticula com a fala), point (aponta para target(t) -> [x, y] na página), wave, cheer
  (comemora pulando), think (mão no queixo), shrug, surprise, show (estende a mão; `show` = texto que sai da mão e
  voa até `to`), count (mão levantada), run (corre; `face` 1|-1).
  Troca de pose com mistura de 0,3 s; depois de `hold` volta para explain/idle. `place` muda posição/escala
  (ex.: crescer no final). Tudo em função de t: qualquer quadro pode ser renderizado isolado.
*/
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const ease = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
  const out3 = (u) => 1 - Math.pow(1 - u, 3);
  const back = (u) => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2); };
  const KEYS = ["lt", "lk", "rt", "rk", "la1", "la2", "ra1", "ra2", "lean", "tilt", "jump", "mopen", "look"];

  const LEGS = { lt: -0.14, lk: -0.06, rt: 0.14, rk: 0.06 };
  function base(t) {
    return { ...LEGS, la1: -0.2, la2: -0.1, ra1: 0.2, ra2: 0.1, lean: 0.015 * Math.sin(t * 1.3),
             tilt: 0.05 * Math.sin(t * 0.9), jump: 1.5 * Math.sin(t * 2.2), mopen: -1, look: 0 };
  }
  const ACTS = {
    idle: (t) => base(t),
    explain: (t, u, c) => {  // mãos à frente do peito; abrem nas palavras com mais energia
      const m = c.talk(t), g1 = clamp(0.5 + 0.5 * Math.sin(t * 2.3) * m + 0.35 * m, 0, 1), g2 = clamp(0.5 + 0.5 * Math.sin(t * 1.9 + 1.7) * m + 0.35 * m, 0, 1);
      return { ...base(t), la1: -0.3 - 0.35 * g1, la2: lerp(2.3, 0.4, g1), ra1: 0.3 + 0.35 * g2, ra2: lerp(-2.3, -0.4, g2),
               tilt: 0.08 * Math.sin(t * 1.7) * (0.4 + m), lean: 0.02 * Math.sin(t * 1.1), jump: 1.5 * Math.sin(t * 2.2) - 2 * m };
    },
    point: (t, u, c) => {
      const A = c.angle;
      return { ...base(t), ra1: A, ra2: A + 0.05 * Math.sin(t * 2), la1: -0.25, la2: -0.15,
               lean: 0.05 * Math.sign(Math.sin(A)), tilt: 0.14 * Math.sign(Math.sin(A)), look: Math.sign(Math.sin(A)),
               jump: 1.5 * Math.sin(t * 2.2) - 5 * Math.exp(-u * 8) };
    },
    wave: (t, u) => ({ ...base(t), ra1: 2.45, ra2: 2.9 + 0.5 * Math.sin(u * 10), la1: -0.2, la2: -0.1,
                       tilt: 0.12 * Math.sin(u * 5), jump: 2 * Math.sin(t * 2.2) }),
    cheer: (t, u) => {
      const j = Math.abs(Math.sin(u * 7.5)) * Math.exp(-u * 1.4);
      return { ...base(t), la1: -2.55, la2: -2.85 + 0.2 * Math.sin(u * 9), ra1: 2.55, ra2: 2.85 - 0.2 * Math.sin(u * 9),
               lt: -0.25 - 0.3 * j, lk: 0.25 * j, rt: 0.25 + 0.3 * j, rk: -0.25 * j, jump: 34 * j, mopen: 0.8 };
    },
    think: (t, u) => ({ ...base(t), ra1: 0.5, ra2: 2.8, la1: 0.55, la2: 1.85, tilt: 0.2, lean: -0.03, look: 1, mopen: 0.08 }),
    shrug: (t, u) => ({ ...base(t), la1: -1.1, la2: -2.55, ra1: 1.1, ra2: 2.55, tilt: 0.18 * Math.sin(u * 3),
                        jump: 5 * Math.sin(u * 6) * Math.exp(-u * 2) }),
    surprise: (t, u) => ({ ...base(t), la1: -2.25, la2: -2.0, ra1: 2.25, ra2: 2.0, lean: -0.07,
                           jump: 20 * Math.exp(-u * 4) * Math.abs(Math.sin(u * 9)), mopen: 0.95 }),
    show: (t, u) => ({ ...base(t), ra1: 1.45 + 0.1 * Math.exp(-u * 6), ra2: 2.15, la1: -0.3, la2: -0.2, lean: 0.04, look: 1 }),
    count: (t, u) => ({ ...base(t), ra1: 2.35, ra2: 3.05 + 0.18 * Math.sin(u * 8), la1: -0.25, la2: -0.15 }),
    run: (t, u, c) => {
      const p = t * 13, s1 = Math.sin(p), s2 = Math.sin(p + Math.PI), f = 1;
      return { lt: 0.75 * s1 * f, rt: 0.75 * s2 * f, lk: (0.75 * s1 - Math.max(0, -s1) * 1.2) * f,
               rk: (0.75 * s2 - Math.max(0, -s2) * 1.2) * f, la1: -0.8 * s1 * f, ra1: -0.8 * s2 * f,
               la2: (-0.8 * s1 + 1.3) * f, ra2: (-0.8 * s2 + 1.3) * f, lean: 0.18 * f, tilt: 0.1 * f,
               jump: -Math.abs(Math.sin(p)) * 5, mopen: 0.25, look: f };
    },
  };

  function mix(a, b, w) { const o = {}; KEYS.forEach((k) => { o[k] = lerp(a[k], b[k], w); }); return o; }

  window.Guide = function (layer, o) {
    const g = document.createElementNS(NS, "g");
    layer.appendChild(g);
    g.innerHTML = '<path class="k"/><circle class="hk"/><path class="w"/><circle class="hw"/>' +
      '<circle class="eye" fill="#111"/><circle class="eye" fill="#111"/><ellipse class="mouth" fill="#111"/>';
    const P = { k: g.querySelector("path.k"), w: g.querySelector("path.w"), hk: g.querySelector(".hk"), hw: g.querySelector(".hw"),
                eyes: g.querySelectorAll(".eye"), mouth: g.querySelector(".mouth") };
    P.k.setAttribute("style", "stroke:rgba(8,10,18,0.85);stroke-width:7.5;stroke-linecap:round;stroke-linejoin:round;fill:none");
    P.w.setAttribute("style", "stroke:#fff;stroke-width:3.6;stroke-linecap:round;stroke-linejoin:round;fill:none");
    P.hk.setAttribute("fill", "rgba(8,10,18,0.85)"); P.hw.setAttribute("fill", "#fff");

    // batidas expandidas: depois de `hold`, volta para explain
    const beats = [];
    (o.beats || []).slice().sort((a, b) => a.t - b.t).forEach((b, i, all) => {
      beats.push(b);
      const nxt = all[i + 1];
      if (b.hold && (!nxt || nxt.t > b.t + b.hold)) beats.push({ t: b.t + b.hold, act: o.rest || "explain", face: b.face });
    });
    beats.sort((a, b) => a.t - b.t);
    const places = beats.filter((b) => b.place);
    const shows = beats.filter((b) => b.show).map((b) => {
      const e = document.createElement("div");
      e.className = "gshow"; e.textContent = b.show; o.showLayer.appendChild(e);
      return { b, e };
    });
    const talk = (t) => (o.mouth ? o.mouth(t) : 0);
    let hand = [0, 0], place = o.home;

    function placeAt(t) {
      let cur = o.home;
      for (const b of places) {
        if (t < b.t) break;
        const u = ease(clamp((t - b.t) / 0.8, 0, 1));
        cur = { x: lerp(cur.x, b.place.x, u), y: lerp(cur.y, b.place.y, u), s: lerp(cur.s, b.place.s, u) };
      }
      return cur;
    }
    function poseOf(b, t) {
      const pl = placeAt(t), sh = [pl.x, pl.y - 37 * pl.s];
      let angle = 1.2;
      if (b && b.target) { const tg = b.target(t); if (tg) angle = clamp(Math.atan2(tg[0] - sh[0], tg[1] - sh[1]), 0.35, 3.05); }
      const f = ACTS[(b && b.act) || "idle"] || ACTS.idle;
      return f(t, b ? Math.max(0, t - b.t) : t, { angle, talk, face: b && b.face });
    }

    function render(t, ov) {  // ov (opcional): {x, y, s, face, act} controla o boneco de fora (ex.: correndo na rota)
      let k = -1;
      while (k + 1 < beats.length && beats[k + 1].t <= t) k++;
      let cur = beats[k], prev = beats[k - 1];
      if (ov) { cur = { t: 0, act: ov.act || "idle", face: ov.face }; prev = null; }
      let p = poseOf(cur, t);
      if (cur && !ov) { const w = ease(clamp((t - cur.t) / 0.3, 0, 1)); if (w < 1) p = mix(poseOf(prev, t), p, w); }
      place = ov ? { x: ov.x, y: ov.y, s: ov.s } : placeAt(t);
      const face = cur && cur.face ? cur.face : 1;
      const seg = (x, y, a, l) => [x + l * Math.sin(a), y + l * Math.cos(a)];
      const hip = [0, -p.jump];
      const neck = [hip[0] + 42 * Math.sin(p.lean), hip[1] - 42 * Math.cos(p.lean)];
      const head = [neck[0] + 21 * Math.sin(p.tilt + p.lean), neck[1] - 21], R = 18;
      const lkn = seg(hip[0], hip[1], p.lt, 27), lft = seg(lkn[0], lkn[1], p.lk, 27);
      const rkn = seg(hip[0], hip[1], p.rt, 27), rft = seg(rkn[0], rkn[1], p.rk, 27);
      const sh = [neck[0], neck[1] + 5];
      const lel = seg(sh[0], sh[1], p.la1, 21), lha = seg(lel[0], lel[1], p.la2, 20);
      const rel = seg(sh[0], sh[1], p.ra1, 21), rha = seg(rel[0], rel[1], p.ra2, 20);
      const f2 = (a) => a[0].toFixed(1) + "," + a[1].toFixed(1);
      const d = "M" + f2(lft) + "L" + f2(lkn) + "L" + f2(hip) + "L" + f2(rkn) + "L" + f2(rft) + "M" + f2(hip) + "L" + f2(neck)
              + "M" + f2(lha) + "L" + f2(lel) + "L" + f2(sh) + "L" + f2(rel) + "L" + f2(rha);
      P.k.setAttribute("d", d); P.w.setAttribute("d", d);
      P.hk.setAttribute("cx", head[0]); P.hk.setAttribute("cy", head[1]); P.hk.setAttribute("r", R + 3.4);
      P.hw.setAttribute("cx", head[0]); P.hw.setAttribute("cy", head[1]); P.hw.setAttribute("r", R);
      const lx = 4 * p.look, blink = (t % 3.7) < 0.11 || (t % 5.3) < 0.09;
      P.eyes.forEach((e, n) => { e.setAttribute("cx", head[0] + lx + (n ? 5.5 : -5.5)); e.setAttribute("cy", head[1] - 3);
                                  e.setAttribute("r", blink ? 0.5 : 1.6); });
      const m = p.mopen >= 0 ? p.mopen : talk(t);
      P.mouth.setAttribute("cx", head[0] + lx); P.mouth.setAttribute("cy", head[1] + 6);
      P.mouth.setAttribute("cy", head[1] + 7);
      P.mouth.setAttribute("rx", 3.2 + 1.2 * m); P.mouth.setAttribute("ry", 0.7 + 4.6 * m);
      g.setAttribute("transform", "translate(" + place.x.toFixed(1) + "," + place.y.toFixed(1) + ") scale(" + (place.s * face) + "," + place.s + ")");
      hand = [place.x + rha[0] * place.s * face, place.y + rha[1] * place.s];

      shows.forEach(({ b, e }) => {
        const t0 = b.t + 0.15, fly = 0.65, until = b.until || b.t + 2.2;
        if (t < t0 || t > until) { e.style.opacity = 0; return; }
        const u = clamp((t - t0) / fly, 0, 1), eu = out3(u);
        const to = typeof b.to === "function" ? b.to(t) : (b.to || [540, 760]);
        const ctl = [lerp(hand[0], to[0], 0.3), Math.min(hand[1], to[1]) - 260];
        const x = (1 - eu) * (1 - eu) * hand[0] + 2 * (1 - eu) * eu * ctl[0] + eu * eu * to[0];
        const y = (1 - eu) * (1 - eu) * hand[1] + 2 * (1 - eu) * eu * ctl[1] + eu * eu * to[1];
        const sc = 0.25 + 0.75 * back(u);
        e.style.opacity = Math.min(1, u * 4) * (1 - clamp((t - (until - 0.3)) / 0.3, 0, 1));
        e.style.transform = "translate(" + x + "px," + y + "px) translate(-50%,-50%) scale(" + sc + ") rotate(" + (1 - eu) * -25 + "deg)";
      });
    }
    return { render, hand: () => hand, place: () => place };
  };
})();
