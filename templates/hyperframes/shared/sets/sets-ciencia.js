/* Cenários de ciência e ideias (ver sets.js para o kit `k`). */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const ink = D.ink;
  const bg = (k, top, bot, id) => k.svg(k.back, `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bot}"/></linearGradient></defs><rect x="-300" y="-300" width="2520" height="1700" fill="url(#${id})"/>`).nextElementSibling;
  // mola amortecida 0..1 (balanço que passa do ponto e assenta)
  const spring = (u) => (u <= 0 ? 0 : 1 - Math.exp(-5 * u) * Math.cos(9 * u));
  const floor = (k, y, c1, c2) => k.svg(k.mid, `<rect x="-200" y="${y}" width="2320" height="${1300 - y}" fill="${c1}"/>` +
    Array.from({ length: 14 }, (_, i) => `<path d="M${-200 + i * 170},${y} L${-700 + i * 260},1080" stroke="${c2}" stroke-width="3" opacity="0.5"/>`).join("") + `<path d="M-200,${y} L2120,${y}" ${ink(3)}/>`);

  // ── quadro-negro: escreve frases e fórmulas com giz, sublinha, apaga ──────────────────────────────────
  R["quadro-negro"] = (k) => {
    k.sky(["#e7d8b8", "#e7d8b8"], "#9a6b45", 800);
    bg(k, "#efe2c4", "#dcc9a3", k.s.id + "-w");
    k.svg(k.back, `<rect x="-300" y="640" width="2520" height="170" fill="#b98d62"/><path d="M-300,640 L2220,640" ${ink(3)}/>` +
      `<circle cx="1600" cy="200" r="62" fill="#fff" ${ink(4)}/><path d="M1600,200 L1600,160 M1600,200 L1630,214" ${ink(4)}/>` +
      `<rect x="250" y="160" width="160" height="210" fill="#f6f0e2" ${ink(3)}/><path d="M290,210 h80 M290,240 h60 M290,270 h80 M290,300 h50" ${ink(3)}/>`);
    floor(k, 800, "#9a6b45", "#7d5536");
    const B = [520, 160, 1400, 610];
    k.svg(k.mid, `<rect x="${B[0] - 22}" y="${B[1] - 22}" width="${B[2] - B[0] + 44}" height="${B[3] - B[1] + 44}" rx="6" fill="#8a5a33" ${ink(4)}/><rect x="${B[0]}" y="${B[1]}" width="${B[2] - B[0]}" height="${B[3] - B[1]}" fill="#2f4a3c"/><path d="M${B[0] + 40},${B[1] + 60} l80,-30 M${B[2] - 200},${B[3] - 50} l120,-20" stroke="#fff" opacity="0.07" stroke-width="30"/><rect x="${B[0] - 10}" y="${B[3] + 18}" width="${B[2] - B[0] + 20}" height="16" fill="#7a4e2b" ${ink(3)}/><rect x="${B[0] + 80}" y="${B[3] + 10}" width="40" height="10" fill="#fff"/>`);
    // mesa do professor (à direita) com globo e livros
    k.svg(k.mid, `<rect x="1180" y="760" width="330" height="26" fill="#7a4e2b" ${ink(4)}/><rect x="1200" y="786" width="24" height="120" fill="#6a4226" ${ink(3)}/><rect x="1466" y="786" width="24" height="120" fill="#6a4226" ${ink(3)}/>` +
      `<circle cx="1440" cy="700" r="44" fill="#4f95d8" ${ink(3)}/><path d="${D.blob(1430, 690, 18, 7, 3, 0.3)}" fill="#6dbb5a"/><path d="M1440,744 L1440,760 M1410,760 h60" ${ink(4)}/>` + D.book(1240, 760, 90, 22, "#b8402f") + D.book(1250, 738, 76, 20, "#3b6fd0"));
    const chalk = k.svg(k.mid, "<g></g>");
    const LS = 82, X0 = B[0] + 60;
    let line = 0, items = [];
    const writeLine = (txt, t, size = 66) => {
      const y = B[1] + 90 + line * LS;
      const n = k.svg(chalk, D.text(X0, y, size, txt, { anchor: "start", fill: "#f4f1e6", extra: 'opacity="0.95"' }));
      const w = Math.min(B[2] - X0 - 20, txt.length * size * 0.5 + 40);
      if (t != null) { k.write(n, t, Math.min(1.8, 0.25 + txt.length * 0.07), X0 - 10, y - size, w + 20, size * 1.4); }
      items.push({ n, y, w, x: X0 });
      line++;
      return n;
    };
    k.texts.forEach((tx) => writeLine(tx, null));
    const evs = k.events.slice().sort((a, b) => a.t - b.t);
    evs.forEach((e) => {
      const t = e.t;
      if (e.do === "escrever") writeLine(e.text || "...", t);
      else if (e.do === "formula") {
        const big = line === 0, y = big ? (B[1] + B[3]) / 2 + 40 : Math.min(B[3] - 40, B[1] + 110 + line * LS), size = big ? 140 : 96;
        const n = k.svg(chalk, D.text((B[0] + B[2]) / 2, y, size, e.text || "E = mc²", { fill: "#ffe98a" }));
        const w = (e.text || "E = mc²").length * size * 0.52 + 60;
        k.write(n, t, 0.9, (B[0] + B[2]) / 2 - w / 2, y - size, w, size * 1.4);
        items.push({ n, y, w, x: (B[0] + B[2]) / 2 - w / 2 });
        line = big ? 4 : line + 1.4;
      } else if (e.do === "sublinhar" && items.length) {
        const it = items[items.length - 1], cx = it.x + it.w / 2, cy = it.y - 22;
        const o = k.svg(chalk, `<path d="M${cx - it.w / 2 - 20},${cy + 8} C${cx - it.w / 2 - 30},${cy - 60} ${cx + it.w / 2 + 40},${cy - 64} ${cx + it.w / 2 + 24},${cy + 6} C${cx + it.w / 2 + 10},${cy + 60} ${cx - it.w / 2 - 10},${cy + 54} ${cx - it.w / 2 - 6},${cy - 4}" fill="none" stroke="#ff8f6a" stroke-width="7" stroke-linecap="round"/>`);
        k.draw(o, t, 0.7);
        const ar = k.svg(chalk, `<path d="M${Math.min(B[2] - 30, cx + it.w / 2 + 160)},${cy - 120} Q${cx + it.w / 2 + 120},${cy - 40} ${cx + it.w / 2 + 40},${cy - 20} M${cx + it.w / 2 + 40},${cy - 20} l26,-26 M${cx + it.w / 2 + 40},${cy - 20} l34,6" fill="none" stroke="#ff8f6a" stroke-width="7" stroke-linecap="round"/>`);
        k.draw(ar, t + 0.6, 0.5);
      } else if (e.do === "apagar") {
        const er = k.svg(k.mid, `<g><rect x="-60" y="-28" width="120" height="56" rx="8" fill="#c9a26a" ${ink(3)}/><rect x="-60" y="10" width="120" height="18" fill="#4a4a52"/></g>`);
        k.tl.fromTo(er, { x: B[0] + 60, y: B[1] + 80, opacity: 1 }, { x: B[2] - 60, y: B[3] - 80, duration: 1.1, ease: "sine.inOut", immediateRender: false }, t);
        k.tl.set(er, { opacity: 0 }, 0); k.tl.set(er, { opacity: 1 }, t); k.tl.set(er, { opacity: 0 }, t + 1.15);
        k.tl.to(chalk.children, { opacity: 0, duration: 0.9, stagger: 0.05 }, t + 0.1);
        line = 0; items = [];
      }
    });
    k.svg(k.front, `<path d="M380,1080 L420,900 L520,900 L540,1080" fill="#8a5a33" ${ink(4)}/><rect x="400" y="880" width="150" height="26" fill="#9b6a3a" ${ink(4)}/>`);
  };

  // ── laboratório: frascos que borbulham, explosão de fumaça, arco elétrico, descoberta ────────────────────
  R.laboratorio = (k) => {
    k.sky(["#d9e4e8", "#c6d4d9"], "#5d6a72", 820);
    bg(k, "#dfe9ec", "#c3d2d8", k.s.id + "-w");
    k.svg(k.back, Array.from({ length: 12 }, (_, i) => `<path d="M${-100 + i * 180},0 L${-100 + i * 180},820" stroke="#b4c4ca" stroke-width="3"/>`).join("") + Array.from({ length: 6 }, (_, i) => `<path d="M-200,${i * 140} L2120,${i * 140}" stroke="#b4c4ca" stroke-width="3"/>`).join(""));
    // estantes com potes
    k.svg(k.back, [[300, 330], [1450, 300]].map(([x, y]) => `<rect x="${x - 170}" y="${y}" width="340" height="16" fill="#7a5233" ${ink(3)}/>` + [0, 1, 2, 3].map((j) => `<rect x="${x - 150 + j * 80}" y="${y - 70 + (j % 2) * 16}" width="56" height="${70 - (j % 2) * 16}" rx="8" fill="${["#9fd8b0", "#f3c26a", "#c7a8f0", "#8fc3ff"][j]}" opacity="0.85" ${ink(3)}/>`).join("")).join(""));
    floor(k, 860, "#5d6a72", "#4b565d");
    // bancada
    k.svg(k.mid, `<rect x="560" y="740" width="1000" height="34" fill="#3d4650" ${ink(4)}/><rect x="590" y="774" width="940" height="110" fill="#6b7782" ${ink(4)}/><path d="M820,774 v110 M1060,774 v110 M1300,774 v110" ${ink(3)}/>`);
    const id = k.s.id;
    // balão redondo (980), erlenmeyer (1130), tubos (1250); bobinas (740 e 1460)
    const liq = (fill, cls) => `class="${cls}" fill="${fill}"`;
    k.svg(k.mid, `<defs><clipPath id="${id}-f1"><circle cx="980" cy="680" r="56"/></clipPath><clipPath id="${id}-f2"><path d="M1110,600 L1110,640 L1070,736 L1190,736 L1150,640 L1150,600Z"/></clipPath></defs>`);
    const l1 = k.svg(k.mid, `<rect x="900" y="672" width="160" height="80" clip-path="url(#${id}-f1)" ${liq("#6fd27a", "lq")}/>`);
    const l2 = k.svg(k.mid, `<rect x="1050" y="680" width="160" height="60" clip-path="url(#${id}-f2)" ${liq("#ff8fc0", "lq")}/>`);
    k.svg(k.mid, `<circle cx="980" cy="680" r="56" fill="#e9f7ff" fill-opacity="0.25" ${ink(4)}/><rect x="966" y="580" width="28" height="50" fill="#e9f7ff" fill-opacity="0.3" ${ink(4)}/><path d="M1110,600 L1110,640 L1070,736 L1190,736 L1150,640 L1150,600Z" fill="#e9f7ff" fill-opacity="0.25" ${ink(4)}/><path d="M955,660 q10,-20 30,-24" stroke="#fff" stroke-width="6" opacity="0.6" fill="none"/>` +
      `<rect x="1220" y="690" width="120" height="14" fill="#7a5233" ${ink(3)}/>` + [0, 1, 2].map((i) => `<rect x="${1232 + i * 36}" y="620" width="22" height="90" rx="11" fill="${["#ffd34a", "#8fc3ff", "#c7a8f0"][i]}" fill-opacity="0.8" ${ink(3)}/>`).join(""));
    const coil = (x) => `<rect x="${x - 24}" y="600" width="48" height="140" fill="#b87333" ${ink(3)}/>` + Array.from({ length: 7 }, (_, i) => `<path d="M${x - 24},${612 + i * 18} h48" stroke="#7a4a20" stroke-width="5"/>`).join("") + `<circle cx="${x}" cy="590" r="26" fill="#c9ccd6" ${ink(3)}/>`;
    k.svg(k.mid, coil(760) + coil(1440));
    // bolhas nos frascos (sempre; mais fortes ao borbulhar)
    const bub = k.svg(k.mid, `<g clip-path="url(#${id}-f1)">${Array.from({ length: 9 }, (_, i) => `<circle r="${4 + (i % 3) * 3}" fill="#fff" opacity="0.7"/>`).join("")}</g>`);
    const bub2 = k.svg(k.mid, `<g clip-path="url(#${id}-f2)">${Array.from({ length: 7 }, (_, i) => `<circle r="${4 + (i % 3) * 2}" fill="#fff" opacity="0.7"/>`).join("")}</g>`);
    const boil = k.events.filter((e) => e.do === "borbulhar").map((e) => e.t);
    const rate = (t) => 0.4 + boil.reduce((m, b) => m + (t > b ? 2.2 * Math.min(1, (t - b) * 2) : 0), 0);
    k.frame((t) => {
      const r = rate(t);
      bub.querySelectorAll("circle").forEach((c, i) => { const y = 735 - (((t - k.t0) * 60 * r + i * 31) % 120); c.setAttribute("cx", 950 + ((i * 23) % 60)); c.setAttribute("cy", y); });
      bub2.querySelectorAll("circle").forEach((c, i) => { const y = 735 - (((t - k.t0) * 50 * r + i * 37) % 110); c.setAttribute("cx", 1105 + ((i * 17) % 50)); c.setAttribute("cy", y); });
    });
    const steam = k.svg(k.mid, `<g opacity="0">${D.smoke(980, 540, 0.5, "#fff", 4)}</g>`);
    k.on("borbulhar", (t) => {
      k.tl.to(l1, { attr: { fill: "#9b6ff0" }, duration: 1.2 }, t + 0.3);
      k.tl.to(l2, { attr: { fill: "#ffd34a" }, duration: 1.2 }, t + 0.5);
      k.tl.fromTo(steam, { opacity: 0, y: 0 }, { opacity: 0.8, y: -60, duration: 1.5, ease: "power1.out" }, t + 0.4);
      k.tl.to(steam, { opacity: 0, duration: 0.8 }, t + 2);
    });
    k.on("explodir", (t) => {
      const cloud = k.svg(k.front, `<g>${D.smoke(1130, 560, 1.6, "#9a9aa4", 41)}${D.smoke(1050, 480, 1.3, "#b4b4bc", 51)}</g>`);
      k.tl.fromTo(cloud, { scale: 0.1, opacity: 0, transformOrigin: "50% 80%" }, { scale: 1.2, opacity: 0.95, duration: 0.45, ease: "power3.out" }, t);
      k.tl.to(cloud, { opacity: 0, y: -120, duration: 1.6, ease: "power1.in" }, t + 1.2);
      k.flash(t, "#fff3c0", 0.5, 0.7); k.shake(t, 12, 0.7);
      const soot = k.svg(k.mid, `<g opacity="0">${D.rays(1130, 640, 40, 120, 9, "#2a2a30", 10)}</g>`);
      k.tl.to(soot, { opacity: 0.5, duration: 0.2 }, t + 0.1);
    });
    k.on("faisca", (t) => {
      const arc = k.svg(k.mid, `<g opacity="0"><path class="a1" fill="none" stroke="#bfe7ff" stroke-width="14" opacity="0.4"/><path class="a2" fill="none" stroke="#fff" stroke-width="4"/></g>`);
      k.frame((tt) => { if (tt < t || tt > t + 1.6) { arc.style.opacity = 0; return; } arc.style.opacity = 1;
        const Rn = k.rng(Math.floor(tt * 30)); let d = "M760,590"; for (let x = 820; x < 1440; x += 60) d += ` L${x},${560 + (Rn() - 0.5) * 120}`; d += " L1440,590";
        arc.querySelector(".a1").setAttribute("d", d); arc.querySelector(".a2").setAttribute("d", d); });
      k.flash(t, "#d8f1ff", 0.3, 0.5);
    });
    k.on("descoberta", (t, e) => {
      const g = k.svg(k.mid, `<g opacity="0"><circle cx="980" cy="680" r="140" fill="#ffe27a" opacity="0.45"/>${D.rays(980, 680, 80, 170, 12, "#ffe27a", 6)}</g>`);
      k.mid.insertBefore(g, l1);
      k.tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: 0.4 }, t);
      k.tl.to(l1, { attr: { fill: "#ffd34a" }, duration: 0.5 }, t);
      if (e.text) { const lb = k.svg(k.mid, `<g><rect x="900" y="470" width="160" height="50" rx="8" fill="#fff" ${ink(3)}/>${D.text(980, 508, 38, e.text, { fill: "#1e1b26" })}</g>`); k.pop(lb, t + 0.3); }
      const Rn = k.rng(4);
      for (let i = 0; i < 10; i++) { const s = k.svg(k.mid, `<path d="M0,-12 L3,-3 L12,0 L3,3 L0,12 L-3,3 L-12,0 L-3,-3Z" fill="#fff6b0" opacity="0"/>`);
        k.tl.fromTo(s, { x: 980, y: 640, opacity: 1, scale: 0.5 }, { x: 980 + (Rn() - 0.5) * 500, y: 360 + Rn() * 200, opacity: 0, scale: 1.4, rotation: 180, duration: 1.4, ease: "power2.out", immediateRender: false }, t + 0.1 + i * 0.05);
        k.tl.set(s, { opacity: 0 }, 0); }
    });
  };

  // ── átomo: elétrons em órbita, fissão com clarão, anéis de energia ───────────────────────────────────────
  R.atomo = (k) => {
    k.sky(["#0b1430", "#15204a"], "#1b2233", 1000);
    bg(k, "#0d1636", "#1a2752", k.s.id + "-w");
    k.svg(k.back, Array.from({ length: 22 }, (_, i) => `<path d="M${-200 + i * 110},0 L${-200 + i * 110},1080" stroke="#2a3a70" stroke-width="2" opacity="0.6"/>`).join("") + Array.from({ length: 10 }, (_, i) => `<path d="M-200,${i * 110} L2120,${i * 110}" stroke="#2a3a70" stroke-width="2" opacity="0.6"/>`).join(""));
    k.svg(k.mid, `<rect x="-200" y="1000" width="2320" height="300" fill="#1b2233"/><path d="M-200,1000 L2120,1000" stroke="#4a6ad8" stroke-width="4"/>`);
    const C = [1150, 470];
    const glow = k.svg(k.mid, `<circle cx="${C[0]}" cy="${C[1]}" r="230" fill="#6aa0ff" opacity="0.12"/>`);
    const orbits = [0, 60, 120].map((a) => k.svg(k.mid, `<ellipse cx="${C[0]}" cy="${C[1]}" rx="300" ry="96" fill="none" stroke="#8fb4ff" stroke-width="4" opacity="0.7" transform="rotate(${a} ${C[0]} ${C[1]})"/>`));
    const Rn = k.rng(9), nuc = [];
    for (let i = 0; i < 14; i++) { const a = Rn() * Math.PI * 2, r = Math.sqrt(Rn()) * 52; nuc.push([C[0] + Math.cos(a) * r, C[1] + Math.sin(a) * r, i % 2]); }
    const half = (side) => k.svg(k.mid, `<g>${nuc.filter((p) => (p[0] < C[0]) === (side < 0)).map(([x, y, n]) => `<circle cx="${x}" cy="${y}" r="24" fill="${n ? "#e8564a" : "#a9b0c2"}" ${ink(3)}/><circle cx="${x - 7}" cy="${y - 8}" r="7" fill="#fff" opacity="0.5"/>`).join("")}</g>`);
    const hl = half(-1), hr = half(1);
    const els = [0, 1, 2].map(() => k.svg(k.mid, `<g><circle r="26" fill="#5aa0ff" opacity="0.3"/><circle r="14" fill="#7fd0ff" ${ink(3)}/></g>`));
    const boost = k.events.filter((e) => e.do === "orbitar").map((e) => e.t);
    const ang = (t) => { let a = (t - k.t0) * 2.2; boost.forEach((b) => { if (t > b) a += Math.min(t - b, 4) * 5; }); return a; };
    k.frame((t) => els.forEach((e, i) => { const a = ang(t) + i * 2.1, rot = (i * 60 * Math.PI) / 180, x = Math.cos(a) * 300, y = Math.sin(a) * 96;
      e.setAttribute("transform", `translate(${C[0] + x * Math.cos(rot) - y * Math.sin(rot)},${C[1] + x * Math.sin(rot) + y * Math.cos(rot)})`); }));
    k.frame((t) => glow.setAttribute("opacity", (0.12 + 0.05 * Math.sin(t * 3)).toFixed(3)));
    k.on("energia", (t) => {
      for (let i = 0; i < 4; i++) { const r = k.svg(k.mid, `<circle cx="${C[0]}" cy="${C[1]}" r="60" fill="none" stroke="#9fd0ff" stroke-width="6" opacity="0"/>`);
        k.tl.fromTo(r, { attr: { r: 60 }, opacity: 0.9 }, { attr: { r: 520 }, opacity: 0, duration: 1.3, ease: "power1.out", immediateRender: false }, t + i * 0.35); }
    });
    k.on("dividir", (t) => {
      k.tl.to(hl, { x: -170, y: -30, rotation: -25, transformOrigin: "50% 50%", duration: 0.8, ease: "power3.out" }, t);
      k.tl.to(hr, { x: 170, y: 30, rotation: 25, transformOrigin: "50% 50%", duration: 0.8, ease: "power3.out" }, t);
      k.flash(t, "#e6f3ff", 0.9, 0.9); k.shake(t, 14, 1);
      const ring = k.svg(k.mid, `<circle cx="${C[0]}" cy="${C[1]}" r="40" fill="none" stroke="#fff" stroke-width="14" opacity="0"/>`);
      k.tl.fromTo(ring, { attr: { r: 40 }, opacity: 1 }, { attr: { r: 900 }, opacity: 0, duration: 1.4, ease: "power2.out", immediateRender: false }, t);
      const Rq = k.rng(12);
      for (let i = 0; i < 6; i++) { const n = k.svg(k.mid, `<circle r="14" fill="#a9b0c2" ${ink(3)} opacity="0"/>`); const a = Rq() * Math.PI * 2;
        k.tl.fromTo(n, { x: C[0], y: C[1], opacity: 1 }, { x: C[0] + Math.cos(a) * 900, y: C[1] + Math.sin(a) * 600, duration: 1.2, ease: "power1.out", immediateRender: false }, t);
        k.tl.set(n, { opacity: 0 }, 0); }
      orbits.forEach((o) => k.tl.to(o, { opacity: 0.1, duration: 0.5 }, t));
    });
  };

  // ── mente: cabeça de perfil com cérebro; lâmpada, neurônios, engrenagens, esquecer ─────────────────────
  R.mente = (k) => {
    k.sky(["#2a1f4a", "#4a3a7a"], "#2a2540", 1000);
    bg(k, "#2b2150", "#53428a", k.s.id + "-w");
    k.svg(k.back, D.stars(80, 3, -200, -100, 2300, 1100));
    k.svg(k.mid, `<rect x="-200" y="1000" width="2320" height="300" fill="#2a2540"/><path d="M-200,1000 L2120,1000" ${ink(3)} stroke="#6a5aa0"/>`);
    // cabeça de perfil (olhando para a esquerda, para o boneco)
    const head = "M1420,980 L1420,860 Q1480,820 1470,700 Q1520,560 1440,420 Q1360,250 1170,240 Q960,230 900,400 Q880,460 890,500 L840,600 Q830,620 870,625 L880,680 Q860,700 885,712 Q870,740 890,760 Q900,800 960,800 L1010,800 L1010,980 Z";
    k.svg(k.mid, `<path d="${head}" fill="#f1d7c0" ${ink(5)}/><path d="M1140,700 Q1180,680 1200,720" fill="none" ${ink(4)}/>`);
    const BC = [1180, 400];
    const brain = k.svg(k.mid, `<g><path d="${D.blob(BC[0], BC[1], 170, 16, 77, 0.12)}" fill="#f7a8c0" ${ink(4)}/>` + [0, 1, 2, 3, 4, 5].map((i) => `<path d="M${BC[0] - 140 + i * 50},${BC[1] - 90 + (i % 2) * 30} q30,40 0,80 q-30,40 10,90" fill="none" stroke="#d9789a" stroke-width="5" stroke-linecap="round"/>`).join("") + `</g>`);
    const nodes = Array.from({ length: 9 }, (_, i) => { const r = k.rng(500 + i); return [BC[0] + (r() - 0.5) * 240, BC[1] + (r() - 0.5) * 200]; });
    k.on("conexoes", (t) => {
      const g = k.svg(k.mid, "<g></g>");
      nodes.forEach((a, i) => { const b = nodes[(i + 3) % nodes.length]; const l = k.svg(g, `<path d="M${a[0]},${a[1]} Q${(a[0] + b[0]) / 2},${(a[1] + b[1]) / 2 - 40} ${b[0]},${b[1]}" fill="none" stroke="#ffe27a" stroke-width="5"/>`); k.draw(l, t + i * 0.12, 0.5); });
      nodes.forEach((a, i) => { const n = k.svg(g, `<circle cx="${a[0]}" cy="${a[1]}" r="12" fill="#fff6b0" ${ink(3)}/>`); k.pop(n, t + i * 0.1); });
      const pulse = k.svg(g, `<circle r="9" fill="#fff"/>`);
      k.frame((tt) => { if (tt < t) { pulse.style.opacity = 0; return; } pulse.style.opacity = 1; const u = ((tt - t) * 1.5) % nodes.length, i = Math.floor(u), f = u - i, a = nodes[i], b = nodes[(i + 3) % nodes.length];
        pulse.setAttribute("transform", `translate(${a[0] + (b[0] - a[0]) * f},${a[1] + (b[1] - a[1]) * f})`); });
    });
    k.on("engrenagens", (t) => {
      const gs = [[1120, 380, 60, 10, "#c9ccd6"], [1228, 330, 42, 8, "#e8c34a"], [1235, 455, 48, 9, "#9aa0b0"]].map(([x, y, r, n, c]) => [k.svg(k.mid, `<g>${D.gear(x, y, r, n, c)}</g>`), x, y, n]);
      gs.forEach(([g], i) => k.pop(g, t + i * 0.12));
      k.frame((tt) => gs.forEach(([g, x, y, n], i) => g.children[0].setAttribute("transform", `rotate(${(i % 2 ? -1 : 1) * (tt - t) * 200 / n * 10} ${x} ${y})`)));
    });
    k.on("ideia", (t) => {
      const b = k.svg(k.mid, D.bulb(BC[0], BC[1] - 20, 1.6));
      k.pop(b, t);
      k.tl.fromTo(b.querySelector(".glow"), { opacity: 0.2 }, { opacity: 0.7, duration: 0.35, yoyo: true, repeat: 5 }, t + 0.4);
      k.tl.to(brain, { opacity: 0.5, duration: 0.3 }, t);
    });
    k.on("esquecer", (t) => {
      const Rn = k.rng(66);
      for (let i = 0; i < 10; i++) { const x = BC[0] + (Rn() - 0.5) * 260, y = BC[1] + (Rn() - 0.5) * 200;
        const p = k.svg(k.mid, `<rect x="-16" y="-16" width="32" height="32" fill="#f7a8c0" ${ink(3)}/>`);
        k.tl.fromTo(p, { x, y, opacity: 0, rotation: 0 }, { opacity: 1, duration: 0.05, immediateRender: true }, t + i * 0.08);
        k.tl.to(p, { x: x + 300 + Rn() * 300, y: y - 200 - Rn() * 200, rotation: 200, opacity: 0, duration: 1.4, ease: "power1.out" }, t + 0.05 + i * 0.08); }
      k.tl.to(brain, { opacity: 0.55, duration: 1.2 }, t);
    });
  };

  // ── relógio gigante: ponteiros disparam (contador de anos), param, sino badala ──────────────────────────
  R.relogio = (k) => {
    k.sky(["#3a2c46", "#5a4560"], "#3b2a2a", 900);
    bg(k, "#4a3756", "#2e2236", k.s.id + "-w");
    k.svg(k.back, Array.from({ length: 9 }, (_, i) => `<path d="M${-200 + i * 280},0 L${-200 + i * 280},900" stroke="#5c4768" stroke-width="40" opacity="0.5"/>`).join(""));
    floor(k, 900, "#3b2a2a", "#2b1e1e");
    const C = [1100, 400], RR = 280;
    // caixa do pêndulo
    k.svg(k.mid, `<rect x="${C[0] - 110}" y="${C[1] + 250}" width="220" height="${900 - C[1] - 250}" fill="#7a4e2b" ${ink(4)}/><rect x="${C[0] - 70}" y="${C[1] + 290}" width="140" height="${900 - C[1] - 330}" fill="#3a2418" ${ink(3)}/>`);
    const pend = k.svg(k.mid, `<g><path d="M${C[0]},${C[1] + 250} L${C[0]},${C[1] + 440}" ${ink(5)} stroke="#d9b04a"/><circle cx="${C[0]}" cy="${C[1] + 460}" r="32" fill="#e8c34a" ${ink(4)}/></g>`);
    k.svg(k.mid, `<circle cx="${C[0]}" cy="${C[1]}" r="${RR + 30}" fill="#8a5a33" ${ink(5)}/><circle cx="${C[0]}" cy="${C[1]}" r="${RR}" fill="#f6efdc" ${ink(4)}/>` +
      Array.from({ length: 60 }, (_, i) => { const a = (i / 60) * Math.PI * 2, r1 = i % 5 ? RR - 18 : RR - 36; return `<path d="M${C[0] + Math.cos(a) * r1},${C[1] + Math.sin(a) * r1} L${C[0] + Math.cos(a) * (RR - 8)},${C[1] + Math.sin(a) * (RR - 8)}" ${ink(i % 5 ? 2 : 5)}/>`; }).join("") +
      ["XII", "III", "VI", "IX"].map((n, i) => { const a = -Math.PI / 2 + (i * Math.PI) / 2; return D.text(C[0] + Math.cos(a) * (RR - 80), C[1] + Math.sin(a) * (RR - 80) + 22, 64, n, { fill: "#1e1b26", font: "Georgia, serif" }); }).join(""));
    const bell = k.svg(k.mid, `<g><path d="M${C[0] - 50},${C[1] - RR - 30} Q${C[0] - 50},${C[1] - RR - 110} ${C[0]},${C[1] - RR - 112} Q${C[0] + 50},${C[1] - RR - 110} ${C[0] + 50},${C[1] - RR - 30} Z" fill="#e8c34a" ${ink(4)}/></g>`);
    const hm = k.svg(k.mid, `<path d="M${C[0]},${C[1] + 30} L${C[0]},${C[1] - RR + 40}" ${ink(9)}/>`), hh = k.svg(k.mid, `<path d="M${C[0]},${C[1] + 24} L${C[0]},${C[1] - RR + 120}" ${ink(14)}/>`);
    k.svg(k.mid, `<circle cx="${C[0]}" cy="${C[1]}" r="16" fill="#b8402f" ${ink(3)}/>`);
    const spins = k.events.filter((e) => e.do === "girar").map((e) => e.t), stops = k.events.filter((e) => e.do === "parar").map((e) => e.t);
    const minute = (t) => {   // ângulo do ponteiro dos minutos (graus)
      const st = stops.find((s) => t > s);
      const tt = st != null ? Math.min(t, st) : t;
      let a = (tt - k.t0) * 6; spins.forEach((b) => { if (tt > b) a += Math.min(tt - b, 2.6) * 1400; });
      return a;
    };
    k.frame((t) => { const m = minute(t); hm.setAttribute("transform", `rotate(${m} ${C[0]} ${C[1]})`); hh.setAttribute("transform", `rotate(${m / 12} ${C[0]} ${C[1]})`);
                     pend.setAttribute("transform", `rotate(${14 * Math.sin(t * Math.PI)} ${C[0]} ${C[1] + 250})`); });
    k.on("girar", (t, e) => {
      const nums = (e.text || "").match(/\d+/g);
      if (!nums || nums.length < 2) return;
      const a = +nums[0], b = +nums[1];
      const BY = k.view.W < k.view.H ? C[1] + 70 : C[1] + RR + 50;   // vertical: dentro do mostrador (embaixo passa a legenda)
      const box = k.svg(k.front, `<g><rect x="${C[0] - 190}" y="${BY}" width="380" height="110" rx="14" fill="#1e1b26" opacity="0.88"/><text class="cnt" x="${C[0]}" y="${BY + 80}" font-size="84" text-anchor="middle" font-family="Georgia, serif" font-weight="700" fill="#ffe27a">${a}</text></g>`);
      const tx = box.querySelector(".cnt");
      k.show(box, t, 0.3);
      k.frame((tt) => { const u = Math.max(0, Math.min(1, (tt - t) / 2.6)); tx.textContent = String(Math.round(a + (b - a) * (1 - Math.pow(1 - u, 2)))); });
      k.hide(box, Math.min(k.t1 - 0.3, t + 4));
    });
    k.on("badalar", (t) => {
      k.tl.to(bell, { rotation: 14, transformOrigin: "50% 0%", duration: 0.12, yoyo: true, repeat: 7, ease: "sine.inOut" }, t);
      for (let i = 0; i < 3; i++) { const w = k.svg(k.mid, `<path d="M${C[0] - 90},${C[1] - RR - 140} Q${C[0]},${C[1] - RR - 200} ${C[0] + 90},${C[1] - RR - 140}" fill="none" stroke="#ffe27a" stroke-width="6" opacity="0"/>`);
        k.tl.fromTo(w, { opacity: 1, y: 0, scale: 1, transformOrigin: "50% 100%" }, { opacity: 0, y: -80, scale: 1.8, duration: 0.9, immediateRender: false }, t + i * 0.3); }
    });
    k.on("parar", (t) => k.shake(t, 6, 0.3));
  };

  // ── foguete: contagem regressiva grande, ignição, tremor e subida ────────────────────────────────────────
  R.foguete = (k) => {
    k.sky(["#1d2a5a", "#f2a65a"], "#4a4a52", 860);
    const sky = bg(k, "#1d2a5a", "#f2a65a", k.s.id + "-w");
    k.svg(k.back, D.stars(80, 5, -200, -200, 2300, 500) + D.hills(870, 90, 1920, "#3a3a5a", 71, 6));
    floor(k, 880, "#4a4a52", "#3a3a40");
    const RX = 1120, RB = 820;
    // torre
    k.svg(k.mid, `<rect x="1250" y="340" width="70" height="540" fill="none" ${ink(5)} stroke="#c8402f"/>` + Array.from({ length: 9 }, (_, i) => `<path d="M1250,${340 + i * 60} L1320,${400 + i * 60} M1320,${340 + i * 60} L1250,${400 + i * 60}" stroke="#c8402f" stroke-width="4"/>`).join(""));
    const arm = k.svg(k.mid, `<rect x="1180" y="480" width="80" height="18" fill="#c8402f" ${ink(3)}/>`);
    k.svg(k.mid, `<rect x="960" y="${RB}" width="360" height="60" fill="#6a6a74" ${ink(4)}/>`);
    const rocket = k.svg(k.mid, `<g><g class="fl" opacity="0"><path d="M${RX - 40},${RB} Q${RX},${RB + 220} ${RX + 40},${RB} Z" fill="#ff9a2a" ${ink(3)}/><path d="M${RX - 20},${RB} Q${RX},${RB + 130} ${RX + 20},${RB} Z" fill="#fff3a0"/></g>` +
      `<path d="M${RX - 60},${RB - 10} L${RX - 60},${RB - 330} Q${RX},${RB - 470} ${RX + 60},${RB - 330} L${RX + 60},${RB - 10} Z" fill="#f2f2f6" ${ink(5)}/><path d="M${RX - 60},${RB - 120} L${RX - 110},${RB - 10} L${RX - 60},${RB - 10} Z M${RX + 60},${RB - 120} L${RX + 110},${RB - 10} L${RX + 60},${RB - 10} Z" fill="#c8402f" ${ink(4)}/>` +
      `<circle cx="${RX}" cy="${RB - 300}" r="26" fill="#7fc4ff" ${ink(4)}/><path d="M${RX - 60},${RB - 360} L${RX + 60},${RB - 360}" stroke="#c8402f" stroke-width="10"/>${k.texts[0] ? D.text(RX, RB - 160, 40, k.texts[0], { fill: "#1e1b26", font: "Arial, sans-serif", extra: `transform="rotate(-90 ${RX} ${RB - 170})"` }) : ""}</g>`);
    const fl = rocket.querySelector(".fl");
    k.frame((t) => fl.setAttribute("transform", `translate(${RX},${RB}) scale(${1 + 0.12 * Math.sin(t * 31)},${1 + 0.2 * Math.sin(t * 23)}) translate(${-RX},${-RB})`));
    k.on("contagem", (t, e) => {
      const ns = (e.text || "3 2 1").split(/\s+/).filter(Boolean);
      ns.forEach((n, i) => {
        const g = k.svg(k.front, D.text(820, 420, 260, n, { fill: "#fff", font: "Georgia, serif", extra: 'stroke="#1e1b26" stroke-width="12"' }));
        k.tl.fromTo(g, { scale: 1.8, opacity: 0, transformOrigin: "50% 50%" }, { scale: 1, opacity: 1, duration: 0.25, ease: "power3.out" }, t + i * 0.9);
        k.tl.to(g, { opacity: 0, scale: 0.7, duration: 0.25 }, t + i * 0.9 + 0.65);
      });
    });
    k.on("lancar", (t) => {
      k.tl.to(fl, { opacity: 1, duration: 0.2 }, t);
      k.tl.to(arm, { x: 70, rotation: -20, transformOrigin: "100% 50%", duration: 0.6 }, t - 0.3);
      const Rn = k.rng(19);
      for (let i = 0; i < 10; i++) { const s = k.svg(k.mid, `<g opacity="0">${D.smoke(0, 0, 1, i % 2 ? "#e6e2dc" : "#cfcac4", 100 + i)}</g>`); const dir = i % 2 ? 1 : -1;
        k.tl.fromTo(s, { x: RX, y: RB + 20, scale: 0.3, opacity: 1 }, { x: RX + dir * (120 + Rn() * 380), y: RB + 10 - Rn() * 60, scale: 1.6 + Rn(), opacity: 0.9, duration: 2.2, ease: "power2.out", immediateRender: false }, t + 0.1 + i * 0.05);
        k.tl.set(s, { opacity: 0 }, 0); }
      k.tl.to(rocket, { y: -1500, duration: 3.4, ease: "power2.in" }, t + 0.7);
      k.shake(t + 0.1, 12, 2.4);
      k.tl.to(sky, { opacity: 0.6, duration: 2 }, t + 1);
    });
  };

  // ── balança: pratos com rótulos que pesam para um lado, para o outro, equilibram ──────────────────────
  R.balanca = (k) => {
    k.sky(["#f0e6d2", "#e2d4b8"], "#6b4a33", 860);
    bg(k, "#f2e8d4", "#ddcdae", k.s.id + "-w");
    k.svg(k.back, [300, 700, 1500, 1800].map((x) => `<rect x="${x - 40}" y="120" width="80" height="740" fill="#e9dcc2" ${ink(3)}/><rect x="${x - 56}" y="100" width="112" height="30" fill="#e2d2b2" ${ink(3)}/>`).join("") + `<rect x="-300" y="60" width="2520" height="40" fill="#c9b48a" ${ink(3)}/>`);
    floor(k, 860, "#6b4a33", "#5a3c28");
    const V = k.view.W < k.view.H, C = V ? [990, 330] : [1150, 330], L = V ? 270 : 330;   // vertical: faixa x 510..1410
    k.svg(k.mid, `<path d="M${C[0]},${C[1]} L${C[0]},820" ${ink(10)} stroke="#b08a3a"/><path d="M${C[0] - 120},860 Q${C[0]},780 ${C[0] + 120},860 Z" fill="#c9a24a" ${ink(4)}/><circle cx="${C[0]}" cy="${C[1] - 20}" r="22" fill="#e8c34a" ${ink(4)}/>`);
    const beam = k.svg(k.mid, `<g><path d="M${C[0] - L},${C[1]} L${C[0] + L},${C[1]}" ${ink(12)} stroke="#c9a24a"/><path d="M${C[0] - L},${C[1]} L${C[0] + L},${C[1]}" stroke="#e8c34a" stroke-width="6" stroke-linecap="round"/></g>`);
    const pan = (lbl) => k.svg(k.mid, `<g><path d="M-90,200 L0,0 L90,200" fill="none" stroke="#8a6a2a" stroke-width="4"/><path d="M-120,200 Q0,270 120,200 Z" fill="#e8c34a" ${ink(4)}/>${lbl ? `<rect x="-110" y="120" width="220" height="70" rx="10" fill="#fff" ${ink(3)}/>${D.text(0, 170, 46, lbl, { fill: "#1e1b26" })}` : ""}</g>`);
    const pl = pan(k.texts[0] || ""), pr = pan(k.texts[1] || "");
    const evs = k.events.filter((e) => /^pesar|^equilibrar/.test(e.do)).sort((a, b) => a.t - b.t);
    const target = { "pesar-esquerda": -14, "pesar-direita": 14, equilibrar: 0 };
    const angle = (t) => { let a = 0; evs.forEach((e) => { if (t > e.t) { const to = target[e.do]; a = a + (to - a) * spring(t - e.t); } }); return a; };
    k.frame((t) => {
      const a = angle(t), r = (a * Math.PI) / 180;
      beam.setAttribute("transform", `rotate(${a} ${C[0]} ${C[1]})`);
      pl.setAttribute("transform", `translate(${C[0] - L * Math.cos(r)},${C[1] - L * Math.sin(r)})`);
      pr.setAttribute("transform", `translate(${C[0] + L * Math.cos(r)},${C[1] + L * Math.sin(r)})`);
    });
  };
})();
