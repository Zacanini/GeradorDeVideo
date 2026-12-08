/*
  sets.js — cenários desenhados (cena `set`): um MUNDO em camadas onde o boneco atua.

  Mundo de 1920x1080 em coordenadas próprias; o wide mostra tudo, o vertical mostra x 510..1410 ampliado 1,2x
  (céu e chão continuam acima e abaixo). Três camadas com parallax (fundo, meio, frente); a frente fica ACIMA
  do boneco (ele pode passar atrás de um arbusto, mesa, mureta), o que dá profundidade. Câmera viva (aproxima e
  desliza devagar; tremor nos impactos) aplicada também ao boneco, para ele "estar" no cenário.

  Os cenários se registram em Sets.REG[nome] = (k) => {...} (sets-*.js) e usam o kit `k`:
    k.back / k.mid / k.front     <g> de cada camada (desenhe com k.svg(camada, "<svg...>"))
    k.tl, k.t0, k.t1, k.dur       timeline GSAP e janela da cena (s absolutos do template)
    k.on(acao, (t, ev, i) => {})  agenda o que acontece em cada evento (ev.text = texto do evento)
    k.spot(nome) -> [x, y, s]     ponto do boneco (já ajustado ao formato); k.head(nome) -> [x, y] topo da cabeça
    k.frame((t) => {})            desenho por quadro (órbitas, ondas, chamas): função pura do tempo
    k.shake(t, força, dur)        tremor de câmera; k.flash(t, cor, dur) clarão de tela
    k.sky([topo, horizonte], chão, yHorizonte)  cores que preenchem o que sobra no vertical
    k.rng(seed)                   aleatório determinístico (quadros renderizados em paralelo dão o mesmo resultado)
    k.texts                       textos do roteiro (set.texts)
  Tudo é determinístico (função de t): qualquer quadro pode ser renderizado sozinho.
*/
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const REG = {};
  const VIEW = {
    wide: { W: 1920, H: 1080, k: 1, ox: 0, oy: 0, x0: 0, x1: 1920 },
    vertical: { W: 1080, H: 1920, k: 1.2, ox: -612, oy: 312, x0: 660, x1: 1260 },
  };
  const view = (fmt) => VIEW[fmt] || VIEW.wide;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = (u) => u * u * (3 - 2 * u);

  function rng(seed) {   // mulberry32
    let a = (seed >>> 0) || 1;
    return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
                   t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function svg(parent, str) {   // anexa um trecho de SVG e devolve o 1º elemento criado
    const g = document.createElementNS(NS, "g");
    g.innerHTML = str;
    const first = g.firstElementChild;
    while (g.firstChild) parent.appendChild(g.firstChild);
    return first;
  }
  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  // ── kit de desenho (strings SVG; traço de tinta + cor chapada, estilo livro ilustrado) ─────────────────
  const D = {
    INK: "#1e1b26",
    ink: (w = 4) => `stroke="#1e1b26" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"`,
    blob(cx, cy, r, n, seed, wob = 0.18) {   // forma orgânica fechada (copa, nuvem, arbusto, pedra)
      const R = rng(seed), pts = [];
      for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, rr = r * (1 - wob + 2 * wob * R()); pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); }
      return D.smooth(pts, true);
    },
    smooth(pts, closed) {   // curva Catmull-Rom -> Bézier
      const n = pts.length, P = (i) => pts[closed ? (i + n) % n : clamp(i, 0, n - 1)];
      let d = `M${P(0)[0].toFixed(1)},${P(0)[1].toFixed(1)}`;
      for (let i = 0; i < (closed ? n : n - 1); i++) {
        const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
        const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6], c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
        d += `C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
      }
      return d + (closed ? "Z" : "");
    },
    cloud(x, y, s, fill = "#fff", seed = 1) {
      const R = rng(seed); let d = "";
      for (let i = 0; i < 5; i++) { const cx = x + (i - 2) * 38 * s + (R() - 0.5) * 14 * s, cy = y - Math.sin((i / 4) * Math.PI) * 26 * s; d += `<circle cx="${cx}" cy="${cy}" r="${(34 + R() * 16) * s}"/>`; }
      return `<g fill="${fill}">${d}<rect x="${x - 95 * s}" y="${y - 10 * s}" width="${190 * s}" height="${34 * s}" rx="${17 * s}"/></g>`;
    },
    hills(y, h, w, fill, seed, n = 5, stroke = true) {   // faixa de colinas até o pé da tela
      const R = rng(seed), pts = [[-60, y]];
      for (let i = 0; i <= n; i++) pts.push([-60 + (i * (w + 120)) / n, y - h * (0.35 + 0.65 * R())]);
      pts.push([w + 60, y]);
      return `<path d="${D.smooth(pts, false)} L${w + 60},1200 L-60,1200 Z" fill="${fill}" ${stroke ? D.ink(3) : ""}/>`;
    },
    ground(y, fill, line = true) { return `<rect x="-200" y="${y}" width="2320" height="${1300 - y}" fill="${fill}"/>` + (line ? `<path d="M-200,${y} L2120,${y}" ${D.ink(3)} opacity="0.5"/>` : ""); },
    tuft(x, y, s, fill = "#3d7a3a") {   // tufo de grama (camada da frente)
      return `<path d="M${x - 22 * s},${y} Q${x - 18 * s},${y - 30 * s} ${x - 26 * s},${y - 48 * s} Q${x - 6 * s},${y - 26 * s} ${x},${y - 56 * s} Q${x + 6 * s},${y - 26 * s} ${x + 26 * s},${y - 46 * s} Q${x + 16 * s},${y - 24 * s} ${x + 22 * s},${y} Z" fill="${fill}" ${D.ink(3)}/>`;
    },
    bush(x, y, s, fill = "#4f8f45", seed = 3) {
      return `<path d="${D.blob(x, y - 34 * s, 60 * s, 9, seed, 0.2)}" fill="${fill}" ${D.ink(4)}/>` +
             `<path d="${D.blob(x - 18 * s, y - 50 * s, 22 * s, 7, seed + 1, 0.15)}" fill="#fff" opacity="0.12"/>`;
    },
    tree(x, y, s, o = {}) {   // árvore de copa redonda (o.leaf, o.trunk, o.seed)
      const leaf = o.leaf || "#4e9a47", trunk = o.trunk || "#7a5233", sd = o.seed || 7;
      return `<path d="M${x - 16 * s},${y} C${x - 10 * s},${y - 90 * s} ${x - 22 * s},${y - 150 * s} ${x - 8 * s},${y - 190 * s} L${x + 10 * s},${y - 190 * s} C${x + 22 * s},${y - 140 * s} ${x + 12 * s},${y - 80 * s} ${x + 20 * s},${y} Z" fill="${trunk}" ${D.ink(4)}/>` +
             `<path d="${D.blob(x, y - 260 * s, 130 * s, 13, sd, 0.16)}" fill="${leaf}" ${D.ink(4)}/>` +
             `<path d="${D.blob(x - 40 * s, y - 300 * s, 55 * s, 9, sd + 2, 0.15)}" fill="#fff" opacity="0.13"/>`;
    },
    pine(x, y, s, fill = "#2f5d3a") {
      return `<path d="M${x},${y - 200 * s} L${x + 46 * s},${y - 110 * s} L${x + 26 * s},${y - 110 * s} L${x + 62 * s},${y - 30 * s} L${x - 62 * s},${y - 30 * s} L${x - 26 * s},${y - 110 * s} L${x - 46 * s},${y - 110 * s} Z" fill="${fill}" ${D.ink(3)}/><rect x="${x - 7 * s}" y="${y - 30 * s}" width="${14 * s}" height="${30 * s}" fill="#6b4a2e" ${D.ink(3)}/>`;
    },
    stars(n, seed, x0 = 0, y0 = 0, w = 1920, h = 600, cls = "tw") {
      const R = rng(seed); let s = "";
      for (let i = 0; i < n; i++) s += `<circle class="${cls}" cx="${(x0 + R() * w).toFixed(0)}" cy="${(y0 + R() * h).toFixed(0)}" r="${(0.8 + R() * 2.2).toFixed(1)}" fill="#fff" opacity="${(0.35 + R() * 0.6).toFixed(2)}"/>`;
      return s;
    },
    sun(x, y, r, c1 = "#ffe48a", c2 = "#ffb53d") {
      return `<circle cx="${x}" cy="${y}" r="${r * 2.4}" fill="${c1}" opacity="0.18"/><circle cx="${x}" cy="${y}" r="${r * 1.5}" fill="${c1}" opacity="0.25"/><circle cx="${x}" cy="${y}" r="${r}" fill="${c2}" ${D.ink(3)}/>`;
    },
    flag(x, y, h, color, cls = "") {
      return `<g class="${cls}"><path d="M${x},${y} L${x},${y - h}" ${D.ink(5)}/><path class="cloth" d="M${x},${y - h} Q${x + 40},${y - h - 10} ${x + 80},${y - h + 4} L${x + 80},${y - h + 50} Q${x + 40},${y - h + 40} ${x},${y - h + 48} Z" fill="${color}" ${D.ink(3)}/></g>`;
    },
    person(x, y, s, fill = "#2a2733") {   // silhueta simples (multidão, soldados, plateia)
      return `<g fill="${fill}"><circle cx="${x}" cy="${y - 62 * s}" r="${11 * s}"/><path d="M${x - 15 * s},${y} L${x - 13 * s},${y - 32 * s} Q${x - 14 * s},${y - 50 * s} ${x},${y - 50 * s} Q${x + 14 * s},${y - 50 * s} ${x + 13 * s},${y - 32 * s} L${x + 15 * s},${y} Z"/></g>`;
    },
    gear(cx, cy, r, teeth, fill = "#8d8f99") {
      let d = ""; const n = teeth * 2;
      for (let i = 0; i < n; i++) { const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1) / n) * Math.PI * 2, rr = i % 2 ? r : r * 1.18;
        d += (i ? "L" : "M") + (cx + Math.cos(a0) * rr).toFixed(1) + "," + (cy + Math.sin(a0) * rr).toFixed(1) + "L" + (cx + Math.cos(a1) * rr).toFixed(1) + "," + (cy + Math.sin(a1) * rr).toFixed(1); }
      return `<path d="${d}Z" fill="${fill}" ${D.ink(3)}/><circle cx="${cx}" cy="${cy}" r="${r * 0.32}" fill="#3a3842" ${D.ink(3)}/>`;
    },
    book(x, y, w, h, color) { return `<rect x="${x}" y="${y - h}" width="${w}" height="${h}" rx="2" fill="${color}" ${D.ink(2.5)}/><path d="M${x + 3},${y - h * 0.78} h${w - 6} M${x + 3},${y - h * 0.22} h${w - 6}" stroke="#f3d98a" stroke-width="2" opacity="0.7"/>`; },
    text(x, y, size, str, o = {}) {
      const esc = String(str).replace(/&/g, "&amp;").replace(/</g, "&lt;");
      return `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${o.anchor || "middle"}" font-family="${o.font || "Caveat, 'Patrick Hand', cursive"}" font-weight="${o.weight || 700}" fill="${o.fill || "#fff"}" ${o.cls ? `class="${o.cls}"` : ""} ${o.extra || ""}>${esc}</text>`;
    },
    bulb(x, y, s) {   // lâmpada da ideia (centro do vidro em x,y)
      return `<g class="bulb"><circle cx="${x}" cy="${y}" r="${60 * s}" fill="#ffe56b" opacity="0.35" class="glow"/>` +
             `<path d="M${x - 24 * s},${y + 8 * s} C${x - 34 * s},${y - 30 * s} ${x - 10 * s},${y - 42 * s} ${x},${y - 42 * s} C${x + 10 * s},${y - 42 * s} ${x + 34 * s},${y - 30 * s} ${x + 24 * s},${y + 8 * s} C${x + 16 * s},${y + 18 * s} ${x + 12 * s},${y + 22 * s} ${x + 11 * s},${y + 30 * s} L${x - 11 * s},${y + 30 * s} C${x - 12 * s},${y + 22 * s} ${x - 16 * s},${y + 18 * s} ${x - 24 * s},${y + 8 * s} Z" fill="#fff6b8" ${D.ink(3)}/>` +
             `<rect x="${x - 12 * s}" y="${y + 30 * s}" width="${24 * s}" height="${14 * s}" rx="3" fill="#9a9aa4" ${D.ink(3)}/>` +
             [0, 1, 2, 3, 4].map((i) => { const a = -Math.PI / 2 + (i - 2) * 0.55; return `<path d="M${x + Math.cos(a) * 52 * s},${y - 8 * s + Math.sin(a) * 52 * s} L${x + Math.cos(a) * 74 * s},${y - 8 * s + Math.sin(a) * 74 * s}" ${D.ink(4)} stroke="#ffd23d"/>`; }).join("") + `</g>`;
    },
    smoke(x, y, s, fill = "#d9d6d2", seed = 5, cls = "puff") {   // nuvem de fumaça (vários blobs)
      const R = rng(seed); let o = "";
      for (let i = 0; i < 5; i++) o += `<path class="${cls}" d="${D.blob(x + (R() - 0.5) * 80 * s, y + (R() - 0.5) * 50 * s, (34 + R() * 26) * s, 8, seed + i, 0.18)}" fill="${fill}" ${D.ink(3)}/>`;
      return o;
    },
    rays(x, y, r1, r2, n, color, w = 6, cls = "") {
      let o = ""; for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2; o += `<path class="${cls}" d="M${x + Math.cos(a) * r1},${y + Math.sin(a) * r1} L${x + Math.cos(a) * r2},${y + Math.sin(a) * r2}" stroke="${color}" stroke-width="${w}" stroke-linecap="round"/>`; }
      return o;
    },
  };

  // eventos do roteiro: {do, t, text}; reação do boneco é do diretor (guide.js)
  function kit(s, fmt, layers, tl, root) {
    const S = s.set, v = view(fmt), frames = [], postFrames = [], shakes = [], flashes = [];
    let writeId = 0;
    const spots = S.spots || {};
    const spot = (n) => { const p = spots[n] || spots[S.start] || [960, 1000, 2]; return [clamp(p[0], v.x0, v.x1), p[1], p[2]]; };
    const k = {
      ...layers, tl, fmt, s, D, svg, el, rng, texts: S.texts || [], events: S.events || [],
      t0: s.start, t1: s.start + s.dur, dur: s.dur, view: v,
      on(name, fn) { k.events.filter((e) => e.do === name).forEach((e, i) => fn(e.t, e, i)); },
      has(name) { return k.events.some((e) => e.do === name); },
      spot, head(n) { const p = spot(n); return [p[0], p[1] - 133 * p[2]]; },
      frame(fn) { frames.push(fn); },
      afterGuide(fn) { postFrames.push(fn); },
      focus(x, y) { S.focusPage = [v.ox + x * v.k, v.oy + y * v.k]; },
      shake(t, amp = 10, dur = 0.6) { shakes.push({ t, amp, dur }); },
      flash(t, color = "#fff", dur = 0.5, peak = 0.85) {
        const f = el("rect", { x: -400, y: -400, width: 2720, height: 1900, fill: color, opacity: 0 }, layers.front);
        tl.fromTo(f, { opacity: 0 }, { opacity: peak, duration: 0.06, ease: "none", immediateRender: false }, t);
        tl.to(f, { opacity: 0, duration: dur, ease: "power2.out" }, t + 0.06);
      },
      sky(cols, groundCol, hy) {   // pinta o fundo da tela (sobras do vertical) nas cores do cenário
        const py = v.oy + hy * v.k, H = v.H;
        root.style.background = `linear-gradient(180deg, ${cols[0]} 0px, ${cols[1]} ${py}px, ${groundCol} ${py + 1}px, ${groundCol} ${H}px)`;
      },
      // anima um valor de 0 a 1 entre a e b (para usar dentro de frame)
      u(t, a, b) { return clamp((t - a) / Math.max(1e-3, b - a), 0, 1); },
      // traço que se desenha (técnica do bloco whiteboard-ink / svg-stroke-trace)
      draw(node, t, dur = 0.8, ez = "power1.inOut") {
        const L = node.getTotalLength ? Math.ceil(node.getTotalLength()) + 2 : 2000;
        node.style.strokeDasharray = `${L} ${L}`;
        tl.fromTo(node, { strokeDashoffset: L }, { strokeDashoffset: 0, duration: dur, ease: ez }, t);
      },
      // texto escrito à mão: revela da esquerda para a direita (retângulo de recorte do tamanho dado)
      write(node, t, dur, x, y, w, h) {
        const id = "wr" + Array.from(s.id).map(c=>c.codePointAt(0).toString(16)).join("_") + "_" + writeId++;
        const cp = el("clipPath", { id }, node.parentNode);
        const r = el("rect", { x, y, width: 0, height: h }, cp);
        node.setAttribute("clip-path", `url(#${id})`);
        tl.fromTo(r, { attr: { width: 0 } }, { attr: { width: w }, duration: dur, ease: "none" }, t);
      },
      pop(node, t, dur = 0.45, from = 0) {
        tl.fromTo(node, { scale: from, opacity: 0, transformOrigin: "50% 50%" },
                  { scale: 1, opacity: 1, duration: dur, ease: "back.out(2)" }, t);
      },
      show(node, t, dur = 0.4) { tl.fromTo(node, { opacity: 0 }, { opacity: 1, duration: dur, ease: "power1.out" }, t); },
      hide(node, t, dur = 0.4) { tl.to(node, { opacity: 0, duration: dur, ease: "power1.in" }, t); },
      // ── ciências ──
      // fórmula LaTeX (KaTeX) dentro do mundo, centrada em (x, y); `\cl{nome}{...}` marca um termo (destacar/riscar)
      tex(layer, x, y, latex, o = {}) {
        const w = o.w || 1400, h = o.h || 260;
        const fo = el("foreignObject", { x: x - (o.align === "left" ? 0 : w / 2), y: y - h / 2, width: w, height: h }, layer);
        const div = document.createElementNS("http://www.w3.org/1999/xhtml", "div");
        div.setAttribute("class", "settex");
        div.style.cssText = `width:${w}px;height:${h}px;display:flex;align-items:center;justify-content:${o.align === "left" ? "flex-start" : "center"};` +
                            `font-size:${o.size || 64}px;color:${o.color || "#f4f1e6"};line-height:1.2`;
        const src = String(latex).replace(/\\cl\{([\w-]+)\}/g, "\\htmlClass{cl-$1}");
        div.innerHTML = window.katex ? window.katex.renderToString(src, { throwOnError: false, trust: true, strict: "ignore", output: "html" }) : src;
        fo.appendChild(div);
        return fo;
      },
      // escreve a fórmula termo a termo (cada átomo do KaTeX sobe e aparece)
      writeTex(fo, t, dur = 0.9) {
        const parts = [...fo.querySelectorAll(".katex-html .base > *")].filter((e) => !e.classList.contains("strut"));
        if (!parts.length) return k.show(fo, t, 0.3);
        tl.set(fo, { opacity: 1 }, t);
        tl.fromTo(parts, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)", stagger: Math.min(0.12, dur / parts.length) }, t);
      },
      // termo marcado com \cl{nome}: brilho com caixa / risco vermelho
      glowTex(fo, name, t) {
        const e = fo.querySelector(".cl-" + name);
        if (!e) return;
        tl.fromTo(e, { backgroundColor: "rgba(255,214,74,0)", boxShadow: "0 0 0 0px rgba(255,214,74,0)" },
                  { backgroundColor: "rgba(255,214,74,0.28)", boxShadow: "0 0 0 6px rgba(255,214,74,0.9)", duration: 0.25 }, t);
        tl.fromTo(e, { scale: 1 }, { scale: 1.15, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out" }, t);
      },
      strikeTex(fo, name, t) {
        const e = fo.querySelector(".cl-" + name);
        if (!e) return;
        e.style.backgroundImage = "linear-gradient(#ff4a3a, #ff4a3a)";
        e.style.backgroundRepeat = "no-repeat";
        e.style.backgroundPosition = "0 55%";
        tl.fromTo(e, { backgroundSize: "0% 7px" }, { backgroundSize: "100% 7px", duration: 0.35, ease: "power2.out" }, t);
        tl.to(e, { opacity: 0.45, duration: 0.3 }, t + 0.35);
      },
      // seta de vetor (atualizável por quadro): devolve {g, set(x1,y1,x2,y2)}
      arrow(layer, color, label = "", w = 7) {
        const g = el("g", {}, layer);
        const p = el("path", { fill: "none", stroke: color, "stroke-width": w, "stroke-linecap": "round", "stroke-linejoin": "round" }, g);
        const tx = label ? svg(g, D.text(0, 0, 36, label, { fill: color, font: "Georgia, serif", extra: 'stroke="#ffffff" stroke-width="8" paint-order="stroke" stroke-linejoin="round" font-style="italic"' })) : null;
        return { g, set(x1, y1, x2, y2) {
          const a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1), hd = Math.min(26, L * 0.4);
          p.setAttribute("d", L < 2 ? "" : `M${x1},${y1} L${x2},${y2} M${x2 - hd * Math.cos(a - 0.45)},${y2 - hd * Math.sin(a - 0.45)} L${x2},${y2} L${x2 - hd * Math.cos(a + 0.45)},${y2 - hd * Math.sin(a + 0.45)}`);
          if (tx) tx.setAttribute("opacity", L < 2 ? 0 : 1);
          if (tx) {   // além da ponta, afastado pela metade da largura/altura do texto na direção da seta
            const c = Math.cos(a), sn = Math.sin(a), hw = label.length * 10 + 6, hh = 20;
            tx.setAttribute("x", x2 + c * (18 + hw * Math.abs(c)) + sn * 4); tx.setAttribute("y", y2 + sn * (18 + hh * Math.abs(sn)) + 12);
          }
        } };
      },
      // parâmetros do cenário (padrões do catálogo + roteiro)
      P: s.set.params || {},
    };
    return { k, frames, postFrames, shakes, flashes };
  }

  const CAM = {   // movimento de câmera por cena: [zoom final, deslize em px de mundo]
    auto: [1.07, -26], static: [1, 0], push: [1.14, 0], pull: [0.97, 0], "pan-left": [1.06, 70], "pan-right": [1.06, -70],
  };

  window.Sets = {
    REG, D, VIEW, view, rng,
    /* Pontos do boneco em coordenadas da página (o diretor usa): s.set.page = {spot: {x,y,s}}, s.set.focusPage. */
    prepare(V, fmt) {
      const v = view(fmt);
      (V.scenes || []).forEach((s) => {
        if (s.kind !== "set" || !s.set) return;
        const P = {};
        for (const n in s.set.spots || {}) {
          const p = s.set.spots[n];
          P[n] = { x: v.ox + clamp(p[0], v.x0, v.x1) * v.k, y: v.oy + p[1] * v.k, s: p[2] * v.k };
        }
        s.set.page = P;
        const f = s.set.focus || [960, 500];
        s.set.focusPage = [v.ox + f[0] * v.k, v.oy + f[1] * v.k];
      });
    },
    /* Monta todos os cenários do vídeo. layer: div de tela cheia (atrás do palco); front: div acima do boneco;
       guideEl: o <svg> do boneco (recebe a mesma câmera). Devolve render(t) para chamar a cada quadro. */
    mount(V, fmt, o) {
      const v = view(fmt), list = [], tl = o.tl;
      (V.scenes || []).forEach((s, idx) => {
        if (s.kind !== "set" || !s.set) return;
        const build = REG[s.set.name];
        if (!build) { console.warn("cenário desconhecido:", s.set.name); return; }
        const root = document.createElement("div");
        root.className = "setroot set-" + s.set.name;
        o.layer.appendChild(root);
        const world = document.createElementNS(NS, "svg");
        world.setAttribute("viewBox", "0 0 1920 1080");
        world.setAttribute("class", "setworld");
        world.style.cssText = `position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;transform-origin:0 0;transform:translate(${v.ox}px,${v.oy}px) scale(${v.k})`;
        root.appendChild(world);
        const frontRoot = document.createElement("div");
        frontRoot.className = "setfront";
        o.front.appendChild(frontRoot);
        const fsvg = world.cloneNode(false);
        frontRoot.appendChild(fsvg);
        const back = el("g", { class: "L-back" }, world), mid = el("g", { class: "L-mid" }, world), front = el("g", { class: "L-front" }, fsvg);
        const overlay = el("g", { class: "L-overlay" }, world); // títulos/notas fora da câmera do mundo
        // material comum de todos os cenários (etapa 3): luz quente do alto à esquerda + chão mais escuro, grão e vinheta
        const light = document.createElement("div"); light.className = "setlight"; root.appendChild(light);
        const grain = document.createElement("div"); grain.className = "setgrain"; root.appendChild(grain);
        const vign = document.createElement("div"); vign.className = "setvign"; root.appendChild(vign);
        const { k, frames, postFrames, shakes } = kit(s, fmt, { back, mid, front }, tl, root);
        k.hand = (side = 1) => {
          const p = o.hand && o.hand();
          return p && p[side] ? [(p[side][0] - v.ox) / v.k, (p[side][1] - v.oy) / v.k] : null;
        };
        k.overlay = overlay;
        build(k);
        // entrada/saída: fusão com leve recuo (o cenário "assenta"); a frente acompanha
        const prev = V.scenes[idx - 1], next = V.scenes[idx + 1];
        const a = s.start, b = s.start + s.dur;
        tl.set([root, frontRoot], { opacity: 0 }, 0);
        tl.fromTo([root, frontRoot], { opacity: 0 }, { opacity: 1, duration: idx > 0 ? 0.15 : 0.01, ease: "power2.out", immediateRender: false }, a);
        tl.to([root, frontRoot], { opacity: 0, duration: 0.15, ease: "power2.in" }, b - 0.15);
        tl.set([root, frontRoot], { opacity: 0 }, b);
        const cam = CAM[s.set.camera] || CAM.auto;
        list.push({ s, a, b, frames, postFrames, shakes, cam, back, mid, front, focus: s.set.focus || [960, 500] });
      });
      const gEl = o.guideEl;
      function camAt(e, t) {
        if (e.s.set.camera_moves && e.s.set.camera_moves.length) {
          let old = { z: 1, fx: 960, fy: 500 };
          for (const m of e.s.set.camera_moves) {
            if (t < m.t) break;
            const u = ease(clamp((t - m.t) / m.dur, 0, 1));
            const now = { z: old.z + (m.zoom - old.z) * u,
                          fx: old.fx + (m.focus[0] - old.fx) * u, fy: old.fy + (m.focus[1] - old.fy) * u,
                          px: 0, py: 0, aimed: true };
            if (u < 1) return now;
            old = now;
          }
          return { ...old, px: 0, py: 0, aimed: true };
        }
        const u = ease(clamp((t - e.s.start) / Math.max(1, e.s.dur), 0, 1));
        const dm = v.W < v.H ? 0.35 : 1;   // vertical: zoom e pan menores para não cortar as bordas
        let z = 1 + (e.cam[0] - 1) * u * dm, px = e.cam[1] * (u - 0.5) * dm, py = 0;
        e.shakes.forEach((h) => { const d = t - h.t; if (d >= 0 && d < h.dur) { const f = h.amp * (1 - d / h.dur); px += f * Math.sin(d * 71); py += f * Math.cos(d * 53); } });
        return { z, px, py };
      }
      const tf = (e, c, m) => {   // parallax: m = quanto a camada acompanha a câmera
        if (c.aimed) return `translate(960,500) scale(${c.z}) translate(${-c.fx},${-c.fy})`;
        const z = 1 + (c.z - 1) * m, [fx, fy] = e.focus;
        return `translate(${fx + c.px * m},${fy + c.py * m}) scale(${z}) translate(${-fx},${-fy})`;
      };
      const render = function (t) {
        let active = null;
        for (const e of list) {
          if (t < e.a - 0.1 || t > e.b + 0.6) continue;
          e.frames.forEach((fn) => fn(t));
          const c = camAt(e, t);
          e.back.setAttribute("transform", tf(e, c, 0.45));
          e.mid.setAttribute("transform", tf(e, c, 1));
          e.front.setAttribute("transform", tf(e, c, 1.3));
          if (t >= e.a && t < e.b) active = { e, c };
        }
        if (gEl) {   // o boneco recebe a câmera da camada do meio (ele está no cenário)
          if (active) {
            const { e, c } = active, [fx, fy] = c.aimed ? [c.fx, c.fy] : e.focus;
            gEl.style.transformOrigin = `${v.ox + fx * v.k}px ${v.oy + fy * v.k}px`;
            gEl.style.transform = `translate(${(c.px + (c.aimed ? 960-fx : 0)) * v.k}px,${(c.py + (c.aimed ? 500-fy : 0)) * v.k}px) scale(${c.z})`;
          } else gEl.style.transform = "";
        }
      };
      render.afterGuide = (t) => list.forEach(e => {
        if (t >= e.a && t < e.b) e.postFrames.forEach(fn => fn(t));
      });
      return render;
    },
  };
})();
