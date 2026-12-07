/* Cenários de sociedade, economia, política e mistério (ver sets.js para o kit `k`). */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const ink = D.ink;
  const grad = (k, layer, id, top, bot, y0 = -300, h = 1700) => k.svg(layer, `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bot}"/></linearGradient></defs><rect x="-300" y="${y0}" width="2520" height="${h}" fill="url(#${id})"/>`).nextElementSibling;
  const confetti = (k, layer, t, n = 60, seed = 3, dur = 3) => {   // técnica do bloco confetti (determinística)
    const Rn = k.rng(seed), cols = ["#f3c42a", "#e8402f", "#2f86d8", "#4caf50", "#ff8fc0", "#fff"];
    for (let i = 0; i < n; i++) {
      const c = k.svg(layer, `<rect x="-7" y="-4" width="14" height="8" fill="${cols[i % cols.length]}" opacity="0"/>`);
      const x = 300 + Rn() * 1320, d = dur * (0.7 + Rn() * 0.5);
      k.tl.fromTo(c, { x, y: -40 - Rn() * 200, opacity: 1, rotation: 0 }, { x: x + (Rn() - 0.5) * 300, y: 1120, rotation: 540 + Rn() * 540, duration: d, ease: "none", immediateRender: false }, t + Rn() * 0.6);
      k.tl.set(c, { opacity: 0 }, 0);
    }
  };

  // ── palco: cortina que abre e revela o painel, holofote, aplausos com confete ───────────────────────────
  R.palco = (k) => {
    k.sky(["#140c1c", "#1e1228"], "#5a3420", 860);
    grad(k, k.back, k.s.id + "-w", "#1a1024", "#2a1830");
    const reveal = (k.events.find((e) => e.do === "abrir-cortina") || {}).text || k.texts[0] || "";
    k.svg(k.back, `<rect x="560" y="120" width="800" height="680" fill="#1d2a5a" ${ink(4)}/>` + D.stars(70, 8, 580, 140, 760, 640) +
      (reveal ? D.text(960, 520, 150, reveal, { fill: "#ffd84a", font: "Georgia, serif", extra: 'stroke="#5a3a00" stroke-width="4"' }) : ""));
    k.svg(k.mid, `<rect x="-200" y="860" width="2320" height="400" fill="#7a4a2a"/><path d="M-200,860 L2120,860" ${ink(4)}/>` + Array.from({ length: 16 }, (_, i) => `<path d="M${-200 + i * 150},860 L${-600 + i * 240},1080" stroke="#5a3420" stroke-width="3"/>`).join("") + `<rect x="-200" y="840" width="2320" height="24" fill="#5a3420" ${ink(3)}/>`);
    const drape = (x, w, flip) => { let d = `M${x},60`; for (let i = 0; i <= 6; i++) d += ` Q${x + (i + 0.5) * w / 6},${70 + (i % 2) * 30} ${x + (i + 1) * w / 6},60`; return `<path d="${d} L${x + w},860 ${Array.from({ length: 6 }, (_, i) => `Q${x + w - (i + 0.5) * w / 6},${880 + (i % 2) * 14} ${x + w - (i + 1) * w / 6},860`).join(" ")} Z" fill="#b01e2a" ${ink(4)}/>` + Array.from({ length: 5 }, (_, i) => `<path d="M${x + (i + 1) * w / 6},70 L${x + (i + 1) * w / 6 + (flip ? -10 : 10)},850" stroke="#7a0f1a" stroke-width="5"/>`).join(""); };
    const cl = k.svg(k.mid, `<g>${drape(560, 400, false)}</g>`), cr = k.svg(k.mid, `<g>${drape(960, 400, true)}</g>`);
    k.svg(k.mid, `<g>${drape(-200, 560, false)}${drape(1360, 560, true)}</g><rect x="-200" y="20" width="2320" height="80" fill="#8a1420" ${ink(4)}/>` + Array.from({ length: 14 }, (_, i) => `<path d="M${-200 + i * 170},100 q85,50 170,0" fill="#a01a26" ${ink(3)}/>`).join(""));
    const ev = k.events.find((e) => e.do === "abrir-cortina");
    if (ev) { k.tl.to(cl, { x: -330, scaleX: 0.3, svgOrigin: "560 0", duration: 1.2, ease: "power2.inOut" }, ev.t); k.tl.to(cr, { scaleX: 0.3, svgOrigin: "1360 0", duration: 1.2, ease: "power2.inOut" }, ev.t); }
    else { k.tl.set(cl, { scaleX: 0.3, svgOrigin: "560 0" }, 0); k.tl.set(cr, { scaleX: 0.3, svgOrigin: "1360 0" }, 0); }
    k.on("holofote", (t) => {
      const c = k.spot("centro");
      const dark = k.svg(k.mid, `<rect x="-300" y="-300" width="2520" height="1700" fill="#000" opacity="0"/>`);
      const beam = k.svg(k.mid, `<g opacity="0"><path d="M${c[0] - 50},-40 L${c[0] + 50},-40 L${c[0] + 230},${c[1] + 10} L${c[0] - 230},${c[1] + 10}Z" fill="#fff8d0" opacity="0.28"/><ellipse cx="${c[0]}" cy="${c[1] + 8}" rx="230" ry="40" fill="#fff8d0" opacity="0.4"/></g>`);
      k.tl.to(dark, { opacity: 0.55, duration: 0.15 }, t); k.tl.to(beam, { opacity: 1, duration: 0.1 }, t);
      k.tl.to([dark, beam], { opacity: 0, duration: 0.6 }, Math.min(k.t1 - 0.6, t + 3.2));
    });
    // plateia (frente): cabeças que balançam; aplausos levantam braços
    const Rn = k.rng(9); let heads = "";
    for (let i = 0; i < 26; i++) { const x = 320 + i * 54 + Rn() * 14, y = 1080 + Rn() * 16; heads += `<g class="hd"><circle cx="${x}" cy="${y - 40}" r="26" fill="#140c18"/><path d="M${x - 40},${y + 30} Q${x},${y - 30} ${x + 40},${y + 30}Z" fill="#140c18"/><path class="ar" d="M${x - 20},${y - 10} l-16,-60 M${x + 20},${y - 10} l16,-60" stroke="#140c18" stroke-width="12" stroke-linecap="round" opacity="0"/></g>`; }
    const crowd = k.svg(k.front, `<g>${heads}</g>`);
    const claps = k.events.filter((e) => e.do === "aplausos").map((e) => e.t);
    k.frame((t) => { const on = claps.some((c) => t > c && t < c + 3.5);
      crowd.querySelectorAll(".hd").forEach((h, i) => { h.setAttribute("transform", `translate(0,${on ? -10 * Math.abs(Math.sin(t * 9 + i)) : 2 * Math.sin(t * 1.5 + i)})`); h.querySelector(".ar").setAttribute("opacity", on ? 1 : 0); }); });
    k.on("aplausos", (t) => confetti(k, k.front, t, 70, 5));
  };

  // ── cidade moderna: anoitece (janelas acendem), trânsito, guindaste ergue um prédio ────────────────────
  R["cidade-moderna"] = (k) => {
    k.sky(["#6fb3e8", "#e8f2f8"], "#8a8a92", 880);
    grad(k, k.back, k.s.id + "-sky", "#6fb3e8", "#eaf3f9", -300, 1180);
    const night = k.svg(k.back, `<rect x="-300" y="-300" width="2520" height="1180" fill="#141a3a" opacity="0"/>`);
    const Rn = k.rng(15), wins = [];
    const bld = (x, w, h, col, layer, far) => {
      let s = `<rect x="${x}" y="${880 - h}" width="${w}" height="${h}" fill="${col}" ${ink(far ? 2.5 : 4)}/>`;
      for (let yy = 880 - h + 24; yy < 860; yy += 44) for (let xx = x + 16; xx < x + w - 24; xx += 40) s += `<rect class="win" x="${xx}" y="${yy}" width="22" height="26" fill="#9fc7e6" opacity="${far ? 0.6 : 0.9}"/>`;
      return k.svg(layer, `<g>${s}</g>`);
    };
    for (let i = 0; i < 14; i++) bld(-120 + i * 160, 130, 260 + Rn() * 260, ["#8a94a8", "#9aa2b4", "#7c869c"][i % 3], k.back, true);
    for (let i = 0; i < 8; i++) bld(-60 + i * 280, 200, 320 + Rn() * 260, ["#c9b8a0", "#b8c2cf", "#d8cbb4", "#a8b4c4"][i % 4], k.mid, false);
    k.back.querySelectorAll(".win").forEach((w) => wins.push(w)); k.mid.querySelectorAll(".win").forEach((w) => wins.push(w));
    // guindaste e prédio que sobe
    const BX = 1220, floors = [];
    k.svg(k.mid, `<path d="M1480,880 L1480,180 M1500,880 L1500,180" ${ink(5)} stroke="#e8b42a"/>` + Array.from({ length: 12 }, (_, i) => `<path d="M1480,${880 - i * 58} L1500,${822 - i * 58}" stroke="#e8b42a" stroke-width="4"/>`).join("") + `<path d="M1180,190 L1720,190" ${ink(6)} stroke="#e8b42a"/><rect x="1660" y="190" width="60" height="50" fill="#6a6a74" ${ink(3)}/>`);
    const hook = k.svg(k.mid, `<g><path d="M0,0 L0,200" stroke="#1e1b26" stroke-width="3"/><path d="M-10,200 q10,24 20,0" fill="none" ${ink(4)}/></g>`);
    k.tl.set(hook, { x: BX + 100, y: 190 }, 0);
    for (let f = 0; f < 9; f++) floors.push(k.svg(k.mid, `<g><rect x="${BX}" y="${880 - (f + 1) * 56}" width="200" height="56" fill="#cfd6df" ${ink(3)}/>${[0, 1, 2, 3].map((j) => `<rect class="win" x="${BX + 14 + j * 46}" y="${880 - (f + 1) * 56 + 14}" width="28" height="28" fill="#9fc7e6"/>`).join("")}</g>`));
    floors.forEach((g) => g.querySelectorAll(".win").forEach((w) => wins.push(w)));
    const build = k.events.find((e) => e.do === "construir");
    if (build) floors.forEach((g, f) => k.tl.fromTo(g, { opacity: 0, y: -240 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, build.t + f * 0.32));
    // rua (atrás da calçada) e calçada com postes
    k.svg(k.mid, `<rect x="-200" y="880" width="2320" height="90" fill="#4a4a52"/><path d="M-200,925 L2120,925" stroke="#f3d34a" stroke-width="6" stroke-dasharray="50 40"/><rect x="-200" y="970" width="2320" height="300" fill="#a8a8b0"/><path d="M-200,970 L2120,970" ${ink(4)}/>` + Array.from({ length: 12 }, (_, i) => `<path d="M${-200 + i * 200},970 L${-260 + i * 220},1080" stroke="#8a8a92" stroke-width="3"/>`).join(""));
    const lamps = [480, 1440].map((x) => k.svg(k.mid, `<g><path d="M${x},975 L${x},700 q0,-30 40,-30" fill="none" ${ink(6)} stroke="#3a3a42"/><circle class="lp" cx="${x + 46}" cy="676" r="14" fill="#d8d8d0" ${ink(3)}/><circle class="lg" cx="${x + 46}" cy="690" r="90" fill="#ffe27a" opacity="0"/></g>`));
    const car = (c, dir) => `<g transform="scale(${dir},1)"><path d="M-90,0 L-90,-34 Q-80,-40 -50,-42 L-30,-70 L40,-70 L64,-42 Q90,-40 92,-30 L92,0Z" fill="${c}" ${ink(4)}/><path d="M-24,-64 L-10,-44 L30,-44 L36,-64Z" fill="#cfe8ff" ${ink(2)}/><circle cx="-50" cy="0" r="18" fill="#2a2a30" ${ink(3)}/><circle cx="56" cy="0" r="18" fill="#2a2a30" ${ink(3)}/></g>`;
    k.on("trafego", (t) => {
      ["#d8402f", "#2f6fd0", "#f3c42a", "#3f9a5a"].forEach((c, i) => { const dir = i % 2 ? -1 : 1, g = k.svg(k.mid, `<g>${car(c, dir)}</g>`);
        k.mid.insertBefore(g, k.mid.querySelector("rect[fill='#a8a8b0']"));
        k.tl.fromTo(g, { x: dir > 0 ? -300 : 2200, y: dir > 0 ? 960 : 935 }, { x: dir > 0 ? 2200 : -300, duration: 3.2, ease: "none" }, t - 0.5 + i * 0.7); });
    });
    k.on("noite", (t) => {
      k.tl.to(night, { opacity: 0.8, duration: 1.8, ease: "power1.inOut" }, t);
      const lit = wins.filter((w, i) => (i * 7919) % 10 < 6);
      lit.forEach((w, i) => k.tl.to(w, { attr: { fill: "#ffd86a" }, opacity: 1, duration: 0.1 }, t + 0.8 + (i % 25) * 0.06));
      lamps.forEach((l) => { k.tl.to(l.querySelector(".lp"), { attr: { fill: "#fff3a0" }, duration: 0.1 }, t + 1); k.tl.to(l.querySelector(".lg"), { opacity: 0.3, duration: 0.3 }, t + 1); });
      const dim = k.svg(k.mid, `<rect x="-300" y="-300" width="2520" height="1700" fill="#141a3a" opacity="0" style="mix-blend-mode:multiply"/>`);
      k.mid.insertBefore(dim, k.mid.firstChild);
    });
    k.svg(k.front, [380, 1540].map((x) => `<rect x="${x - 40}" y="990" width="80" height="120" rx="10" fill="#3f7a3a" ${ink(4)}/>${D.bush(x, 1000, 0.9, "#4f9a45", x)}`).join(""));
  };

  // ── bolsa de valores: gráfico que sobe ou despenca, chuva de moedas, bolha que estoura ─────────────────
  R.bolsa = (k) => {
    k.sky(["#0e1830", "#16224a"], "#20283a", 880);
    grad(k, k.back, k.s.id + "-w", "#0e1830", "#1a2850");
    const P = [560, 130, 1500, 690], id = k.s.id;
    k.svg(k.mid, `<rect x="${P[0] - 16}" y="${P[1] - 16}" width="${P[2] - P[0] + 32}" height="${P[3] - P[1] + 32}" rx="14" fill="#2a3240" ${ink(4)}/><rect x="${P[0]}" y="${P[1]}" width="${P[2] - P[0]}" height="${P[3] - P[1]}" fill="#0a1224"/>` +
      Array.from({ length: 6 }, (_, i) => `<path d="M${P[0]},${P[1] + 40 + i * 100} L${P[2]},${P[1] + 40 + i * 100}" stroke="#22345a" stroke-width="2"/>`).join("") + Array.from({ length: 9 }, (_, i) => `<path d="M${P[0] + 60 + i * 110},${P[1]} L${P[0] + 60 + i * 110},${P[3]}" stroke="#22345a" stroke-width="2"/>`).join(""));
    const flick = k.svg(k.mid, `<rect x="${P[0]}" y="${P[1]}" width="${P[2] - P[0]}" height="${P[3] - P[1]}" fill="#ff2a2a" opacity="0"/>`);
    // linha base (oscila) e segmentos que cada evento acrescenta
    let pt = [P[0] + 40, P[1] + 380];
    const Rn = k.rng(31); let d = `M${pt[0]},${pt[1]}`;
    for (let i = 1; i <= 6; i++) { pt = [P[0] + 40 + i * 60, P[1] + 380 + (Rn() - 0.5) * 60]; d += ` L${pt[0]},${pt[1]}`; }
    k.svg(k.mid, `<path d="${d}" fill="none" stroke="#8fb4ff" stroke-width="7" stroke-linejoin="round"/>`);
    const evs = k.events.filter((e) => e.do === "subir" || e.do === "cair").sort((a, b) => a.t - b.t);
    const step = Math.min(160, (P[2] - 80 - pt[0]) / Math.max(1, evs.length));
    evs.forEach((e) => {
      const up = e.do === "subir", n = 5; let dd = `M${pt[0]},${pt[1]}`, p = pt.slice();
      for (let i = 1; i <= n; i++) { p = [pt[0] + (step * i) / n, pt[1] + (up ? -1 : 1) * (i / n) * (up ? Math.min(240, pt[1] - P[1] - 60) : Math.min(300, P[3] - pt[1] - 30)) + (Rn() - 0.5) * 24]; dd += ` L${p[0]},${p[1]}`; }
      const col = up ? "#3ddc84" : "#ff4a4a";
      const seg = k.svg(k.mid, `<path d="${dd}" fill="none" stroke="${col}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>`);
      k.draw(seg, e.t, up ? 1.2 : 0.7, up ? "power1.inOut" : "power3.in");
      const arrow = k.svg(k.mid, `<g><path d="M${p[0]},${p[1]} l${up ? -26 : -26},${up ? 4 : -4} M${p[0]},${p[1]} l${up ? -4 : -4},${up ? 26 : -26}" stroke="${col}" stroke-width="9" stroke-linecap="round"/>${e.text ? `<rect x="${p[0] - 170}" y="${p[1] + (up ? -110 : 30)}" width="170" height="72" rx="10" fill="${col}" ${ink(3)}/>${D.text(p[0] - 85, p[1] + (up ? -58 : 82), 54, e.text, { fill: "#0a1224", font: "Arial, sans-serif" })}` : ""}</g>`);
      k.pop(arrow, e.t + (up ? 1.1 : 0.7), 0.35);
      if (!up) { k.tl.fromTo(flick, { opacity: 0 }, { opacity: 0.35, duration: 0.08, yoyo: true, repeat: 5, immediateRender: false }, e.t + 0.6); k.shake(e.t + 0.7, 10, 0.6); }
      pt = p;
    });
    // fita de cotações
    const tick = k.svg(k.mid, `<g><rect x="-200" y="740" width="2320" height="60" fill="#0a0f1c" ${ink(3)}/><g class="tx">${["PETR +2,1%", "VALE -0,8%", "OURO +1,4%", "DÓLAR -0,3%", "IBOV +0,9%", "BTC -3,2%", "SOJA +0,6%"].map((s, i) => D.text(i * 320, 782, 34, s, { anchor: "start", fill: s.includes("-") ? "#ff6a6a" : "#5ae89a", font: "Arial, sans-serif" })).join("")}</g></g>`).querySelector(".tx");
    k.frame((t) => tick.setAttribute("transform", `translate(${1920 - (((t - k.t0) * 120) % 2400)},0)`));
    k.svg(k.mid, `<rect x="-200" y="880" width="2320" height="300" fill="#20283a"/><path d="M-200,880 L2120,880" ${ink(3)}/>` + [1180, 1500].map((x) => `<rect x="${x - 120}" y="840" width="240" height="20" fill="#3a4252" ${ink(3)}/><rect x="${x - 60}" y="760" width="120" height="76" rx="6" fill="#0a1224" ${ink(3)}/><path d="M${x - 50},810 l25,-14 l20,8 l30,-24" stroke="#3ddc84" stroke-width="4" fill="none"/>`).join(""));
    k.on("moedas", (t) => {
      const Rq = k.rng(77);
      for (let i = 0; i < 36; i++) { const c = k.svg(k.front, `<g opacity="0"><ellipse rx="22" ry="22" fill="#f3c42a" ${ink(3)}/>${D.text(0, 12, 30, "$", { fill: "#a87a10", font: "Arial, sans-serif" })}</g>`), x = 400 + Rq() * 1200;
        k.tl.fromTo(c, { x, y: -60, opacity: 1, scaleX: 1 }, { y: 1000 + Rq() * 60, scaleX: -1, duration: 1.2 + Rq() * 0.6, ease: "power2.in", immediateRender: false }, t + Rq() * 1.2); k.tl.set(c, { opacity: 0 }, 0); }
    });
    k.on("bolha", (t, e) => {
      const b = k.svg(k.mid, `<g><circle cx="1030" cy="420" r="160" fill="#8fd8ff" fill-opacity="0.25" stroke="#cfefff" stroke-width="6"/><path d="M950,340 q30,-40 80,-44" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.7"/>${D.text(1030, 445, 72, e.text || "BOLHA", { fill: "#fff" })}</g>`);
      k.tl.fromTo(b, { scale: 0.1, opacity: 0, transformOrigin: "50% 50%" }, { scale: 1.15, opacity: 1, duration: 1.5, ease: "power1.in" }, t);
      k.tl.to(b, { scale: 1.5, opacity: 0, duration: 0.12 }, t + 1.55);
      const drops = k.svg(k.mid, `<g opacity="0">${D.rays(1030, 420, 150, 230, 14, "#cfefff", 6)}</g>`);
      k.tl.fromTo(drops, { opacity: 1, scale: 0.8, transformOrigin: "50% 50%" }, { opacity: 0, scale: 1.4, duration: 0.5, immediateRender: false }, t + 1.55);
      k.tl.set(drops, { opacity: 0 }, 0);
    });
  };

  // ── parlamento: tribuna com microfone, votação com placar, bancada que aplaude, martelo ───────────────
  R.parlamento = (k) => {
    k.sky(["#3a4a6a", "#5a6a8a"], "#5a3a2a", 900);
    grad(k, k.back, k.s.id + "-w", "#40507a", "#2a3450");
    k.svg(k.back, `<path d="M260,900 L260,300 Q960,-40 1660,300 L1660,900 Z" fill="#4a5a84" ${ink(4)}/>` + [0, 1, 2, 3, 4].map((i) => `<path d="M${400 + i * 280},880 L${400 + i * 280},360" stroke="#5a6a94" stroke-width="40" opacity="0.6"/>`).join(""));
    // bancadas em arco com silhuetas
    const seats = [];
    for (let r = 0; r < 4; r++) {
      const y = 560 + r * 90, rad = 820 - r * 60;
      k.svg(k.back, `<path d="M${960 - rad},${y + 40} Q960,${y - 60} ${960 + rad},${y + 40}" fill="none" stroke="#6a4226" stroke-width="30"/>`);
      const n = 16 - r * 2;
      for (let i = 0; i < n; i++) { const u = i / (n - 1), x = 960 - rad * 0.92 + u * rad * 1.84, yy = y + 30 - Math.sin(u * Math.PI) * 50;
        seats.push(k.svg(k.back, `<g>${D.person(x, yy, 0.8 + r * 0.1, ["#2a2a3a", "#3a2a2a", "#2a3a2a"][(i + r) % 3])}<path class="ar" d="M${x - 9},${yy - 45} l-8,-28 M${x + 9},${yy - 45} l8,-28" stroke="#2a2a3a" stroke-width="6" stroke-linecap="round" opacity="0"/></g>`)); }
    }
    // mesa da presidência, placar e bandeiras
    k.svg(k.mid, `<rect x="720" y="500" width="480" height="70" fill="#6a4226" ${ink(4)}/><rect x="700" y="490" width="520" height="16" fill="#8a5a33" ${ink(3)}/>` +
      D.flag(600, 520, 300, "#2f8a4a") + D.flag(1320, 520, 300, "#2f5aa8"));
    const board = k.svg(k.mid, `<g opacity="0"><rect x="760" y="150" width="400" height="140" rx="12" fill="#0a1224" ${ink(4)}/><text class="sc" x="960" y="245" font-size="76" text-anchor="middle" font-family="Arial, sans-serif" font-weight="700" fill="#ffe27a"></text></g>`);
    k.svg(k.mid, `<rect x="-200" y="900" width="2320" height="300" fill="#5a3a2a"/><path d="M-200,900 L2120,900" ${ink(3)}/><path d="M560,900 L360,1080 M1360,900 L1560,1080" stroke="#7a1a2a" stroke-width="120" opacity="0.6"/>`);
    // urna
    const urn = k.svg(k.mid, `<g><rect x="1330" y="820" width="140" height="120" rx="8" fill="#e9eef4" ${ink(4)}/><rect x="1370" y="814" width="60" height="10" fill="#1e1b26"/></g>`);
    // tribuna na frente do boneco (ele fica atrás dela)
    const tb = k.spot("tribuna");
    k.svg(k.front, `<path d="M${tb[0] - 120},${tb[1] - 100} L${tb[0] + 120},${tb[1] - 100} L${tb[0] + 100},${tb[1] + 60} L${tb[0] - 100},${tb[1] + 60} Z" fill="#7a4e2b" ${ink(5)}/><rect x="${tb[0] - 136}" y="${tb[1] - 120}" width="272" height="26" rx="6" fill="#8a5a33" ${ink(4)}/><circle cx="${tb[0]}" cy="${tb[1] - 20}" r="34" fill="#e8c34a" ${ink(3)}/>`);
    const mic = k.svg(k.front, `<g><path d="M${tb[0] + 40},${tb[1] - 120} q10,-60 -20,-90" fill="none" ${ink(5)}/><rect x="${tb[0] + 4}" y="${tb[1] - 230}" width="22" height="34" rx="10" fill="#3a3a42" ${ink(3)}/><circle class="led" cx="${tb[0] + 15}" cy="${tb[1] - 186}" r="6" fill="#555"/></g>`);
    k.on("discurso", (t) => k.tl.to(mic.querySelector(".led"), { attr: { fill: "#ff3a2a" }, duration: 0.1 }, t + 0.8));
    k.on("votar", (t, e) => {
      for (let i = 0; i < 6; i++) { const p = k.svg(k.mid, `<rect x="-24" y="-16" width="48" height="32" fill="#fff" ${ink(2)} opacity="0"/>`);
        k.tl.fromTo(p, { x: 1400 + (i % 3 - 1) * 60, y: 600, opacity: 1, rotation: -20 + i * 8 }, { x: 1400, y: 822, rotation: 0, duration: 0.6, ease: "power2.in", immediateRender: false }, t + i * 0.25);
        k.tl.set(p, { opacity: 0 }, t + i * 0.25 + 0.6); k.tl.set(p, { opacity: 0 }, 0); }
      k.mid.appendChild(urn);
      if (e.text) { board.querySelector(".sc").textContent = e.text; k.tl.fromTo(board, { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: 0.5, ease: "back.out(2)" }, t + 1.6); }
    });
    const claps = k.events.filter((e) => e.do === "aplausos").map((e) => e.t);
    k.frame((t) => { const on = claps.some((c) => t > c && t < c + 3);
      seats.forEach((s, i) => { s.setAttribute("transform", `translate(0,${on ? -14 - 5 * Math.abs(Math.sin(t * 8 + i)) : 0})`); s.querySelector(".ar").setAttribute("opacity", on ? 1 : 0); }); });
    k.on("martelo", (t) => {
      const g = k.svg(k.mid, `<g><path d="M1120,480 L1060,430" ${ink(8)} stroke="#6a4226"/><rect x="1030" y="400" width="70" height="40" rx="8" fill="#8a5a33" ${ink(4)} transform="rotate(-40 1065 420)"/></g>`);
      k.tl.fromTo(g, { rotation: -35, svgOrigin: "1120 480" }, { rotation: 10, duration: 0.18, ease: "power3.in", yoyo: true, repeat: 1 }, t - 0.18);
      const hit = k.svg(k.mid, `<g opacity="0">${D.rays(1050, 490, 20, 60, 8, "#ffe27a", 6)}</g>`);
      k.tl.fromTo(hit, { opacity: 1 }, { opacity: 0, duration: 0.4, immediateRender: false }, t); k.tl.set(hit, { opacity: 0 }, 0);
      k.shake(t, 6, 0.3);
    });
  };

  // ── fábrica (Revolução Industrial): engrenagens, fumaça das chaminés, apito a vapor, esteira ───────────
  R.fabrica = (k) => {
    k.sky(["#8a8478", "#d8c8a8"], "#5a5048", 880);
    grad(k, k.back, k.s.id + "-sky", "#8a8478", "#dccaa8", -300, 1180);
    k.svg(k.back, [[150, 300], [380, 260], [1700, 320]].map(([x, h]) => `<rect x="${x}" y="${880 - h}" width="200" height="${h}" fill="#7a6a62" ${ink(3)}/><rect x="${x + 140}" y="${880 - h - 160}" width="34" height="160" fill="#6a5a52" ${ink(3)}/>`).join(""));
    // prédio principal de tijolos
    k.svg(k.mid, `<rect x="760" y="420" width="820" height="460" fill="#a8523a" ${ink(5)}/><path d="M740,430 L1170,300 L1600,430 Z" fill="#6a3a2a" ${ink(5)}/>` +
      Array.from({ length: 11 }, (_, i) => `<path d="M760,${450 + i * 40} h820" stroke="#8a3f2c" stroke-width="2"/>`).join("") +
      [0, 1, 2].map((i) => `<rect x="${1240 + i * 100}" y="520" width="70" height="110" fill="#f3d98a" ${ink(3)}/><path d="M${1275 + i * 100},520 v110 M${1240 + i * 100},575 h70" ${ink(2)}/>`).join(""));
    const stacks = [[860, 300], [980, 250], [1480, 280]];
    k.svg(k.mid, stacks.map(([x, h]) => `<rect x="${x - 36}" y="${420 - h}" width="72" height="${h}" fill="#8a4a36" ${ink(4)}/><rect x="${x - 44}" y="${420 - h}" width="88" height="24" fill="#6a3a2a" ${ink(3)}/>`).join(""));
    const puffs = stacks.map(([x, h], j) => { const g = k.svg(k.back, `<g>${[0, 1, 2, 3, 4].map((i) => `<path class="p" d="${D.blob(0, 0, 34, 8, 10 + i + j * 5, 0.2)}" fill="#bdb6ad" ${ink(2.5)}/>`).join("")}</g>`); return [g, x, 420 - h]; });
    const heavy = k.events.filter((e) => e.do === "fumaca").map((e) => e.t);
    k.frame((t) => puffs.forEach(([g, x, y], j) => { const hv = heavy.some((h) => t > h) ? 1 : 0;
      g.querySelectorAll(".p").forEach((p, i) => { const u = (((t - k.t0) * 0.35 + i / 5 + j * 0.13) % 1); const sc = 0.5 + u * (1.6 + hv * 1.6);
        p.setAttribute("transform", `translate(${x + u * 160 + 10 * Math.sin(u * 6)},${y - 20 - u * 300}) scale(${sc})`); p.setAttribute("opacity", ((1 - u) * (0.7 + hv * 0.3)).toFixed(2)); p.setAttribute("fill", hv ? "#5a5450" : "#bdb6ad"); }); }));
    // engrenagens na fachada
    const gears = [[920, 640, 90, 12, "#9a9ca8"], [1062, 578, 60, 9, "#c9a24a"], [1070, 740, 66, 10, "#8a8c98"]].map(([x, y, r, n, c]) => [k.svg(k.mid, `<g>${D.gear(x, y, r, n, c)}</g>`), x, y, n]);
    const fast = k.events.filter((e) => e.do === "engrenagens").map((e) => e.t);
    k.frame((t) => { let a = (t - k.t0) * 40; fast.forEach((f) => { if (t > f) a += (t - f) * 160; });
      gears.forEach(([g, x, y, n], i) => g.setAttribute("transform", `rotate(${(i % 2 ? -1 : 1) * a * (12 / n)} ${x} ${y})`)); });
    // cano do apito
    k.svg(k.mid, `<path d="M1180,300 L1180,230 L1220,230" fill="none" stroke="#c9a24a" stroke-width="16"/><rect x="1214" y="214" width="30" height="32" fill="#c9a24a" ${ink(3)}/>`);
    k.on("apito", (t) => { const s = k.svg(k.mid, `<g opacity="0">${D.smoke(1300, 220, 1, "#fff", 61)}</g>`);
      k.tl.fromTo(s, { opacity: 1, scale: 0.1, x: -70, transformOrigin: "0% 50%" }, { scale: 1.3, x: 40, duration: 0.6, ease: "power3.out", immediateRender: false }, t);
      k.tl.to(s, { opacity: 0, y: -60, duration: 1 }, t + 0.8); k.tl.set(s, { opacity: 0 }, 0); });
    // pátio e esteira
    k.svg(k.mid, `<rect x="-200" y="880" width="2320" height="300" fill="#5a5048"/><path d="M-200,880 L2120,880" ${ink(3)}/>`);
    const belt = k.svg(k.mid, `<g><rect x="760" y="900" width="900" height="34" rx="17" fill="#3a3a42" ${ink(4)}/>${Array.from({ length: 10 }, (_, i) => `<circle class="rl" cx="${790 + i * 93}" cy="917" r="12" fill="#8a8c98" ${ink(2)}/>`).join("")}<path d="M800,934 L800,980 M1620,934 L1620,980" ${ink(6)}/></g>`);
    const boxes = Array.from({ length: 5 }, (_, i) => k.svg(k.mid, `<g><rect x="-36" y="-60" width="72" height="60" fill="#c9965a" ${ink(3)}/><path d="M-36,-40 h72 M0,-60 v20" stroke="#8a5a2a" stroke-width="3"/></g>`));
    const run = k.events.filter((e) => e.do === "esteira").map((e) => e.t);
    k.frame((t) => { let x = 0; run.forEach((r) => { if (t > r) x += (t - r) * 180; }); x += (t - k.t0) * 20;
      boxes.forEach((b, i) => b.setAttribute("transform", `translate(${760 + ((x + i * 190) % 950)},900)`));
      belt.querySelectorAll(".rl").forEach((r) => r.setAttribute("stroke-dasharray", "6 6")); });
    k.svg(k.front, `<path d="M380,1080 L380,960 L560,960 L560,1080" fill="#7a6a5a" ${ink(4)}/><rect x="360" y="940" width="220" height="30" fill="#8a7a6a" ${ink(4)}/><rect x="410" y="900" width="60" height="44" fill="#4a4a52" ${ink(3)}/>`);
  };

  // ── detetive: quadro de cortiça com cartões, fio vermelho, lupa, carimbo ─────────────────────────────
  R.detetive = (k) => {
    k.sky(["#2a2620", "#3a342a"], "#2a2018", 880);
    grad(k, k.back, k.s.id + "-w", "#3a342a", "#221e18");
    const Bd = [560, 110, 1500, 720];
    k.svg(k.mid, `<rect x="${Bd[0] - 20}" y="${Bd[1] - 20}" width="${Bd[2] - Bd[0] + 40}" height="${Bd[3] - Bd[1] + 40}" fill="#6a4226" ${ink(5)}/><rect x="${Bd[0]}" y="${Bd[1]}" width="${Bd[2] - Bd[0]}" height="${Bd[3] - Bd[1]}" fill="#c9965a"/>` +
      Array.from({ length: 40 }, (_, i) => { const r = k.rng(i + 1); return `<circle cx="${Bd[0] + r() * (Bd[2] - Bd[0])}" cy="${Bd[1] + r() * (Bd[3] - Bd[1])}" r="${2 + r() * 3}" fill="#a87a44" opacity="0.6"/>`; }).join(""));
    const slots = k.view.W===1080 ? [[780,230],[1140,230],[960,420],[780,560],[1140,560],[960,610]]
                               : [[700,230],[1300,220],[980,380],[700,560],[1320,560],[1000,610]];
    const cards = [], cardEls = [];
    const card = (i, txt, t) => {
      const [x, y] = slots[i % slots.length], rot = ((i * 37) % 11) - 5, photo = i % 2 === 0;
      const g = k.svg(k.mid, `<g transform="rotate(${rot} ${x} ${y})"><rect x="${x - 110}" y="${y - 80}" width="220" height="${photo ? 170 : 120}" fill="${photo ? "#f6f2e8" : "#fff3a8"}" ${ink(3)}/>${photo ? `<rect x="${x - 90}" y="${y - 62}" width="180" height="100" fill="#8a8a92"/><circle cx="${x}" cy="${y - 22}" r="24" fill="#4a4a52"/><path d="M${x - 44},${y + 38} q44,-50 88,0" fill="#4a4a52"/>` : ""}${D.text(x, y + (photo ? 76 : 4), 40, txt, { fill: "#1e1b26" })}<circle cx="${x}" cy="${y - 80}" r="11" fill="#d8202f" ${ink(2)}/></g>`);
      if (t != null) k.tl.fromTo(g, { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, ease: "back.out(2)" }, t);
      cards.push([x, y - 80]);
      cardEls.push(g);
      return g;
    };
    k.texts.forEach((tx, i) => card(i, tx, null));
    const strings = k.svg(k.mid, "<g></g>");
    k.events.slice().sort((a, b) => a.t - b.t).forEach((e) => {
      if (e.do === "foto") card(cards.length, e.text || "?", e.t);
      else if (e.do === "ligar" && cards.length >= 2) {
        const a = cards[cards.length - 2], b = cards[cards.length - 1];
        const s = k.svg(strings, `<path d="M${a[0]},${a[1]} Q${(a[0] + b[0]) / 2},${(a[1] + b[1]) / 2 + 60} ${b[0]},${b[1]}" fill="none" stroke="#d8202f" stroke-width="5"/>`);
        k.draw(s, e.t, 0.8);
      } else if (e.do === "lupa") {
        const tgt = cards[cards.length - 1] || [960, 400];
        const lens = k.svg(k.front, `<g opacity="0"><circle cx="0" cy="0" r="90" fill="#cfe8ff" fill-opacity="0.25" stroke="#3a3a42" stroke-width="16"/><path d="M62,62 L150,150" stroke="#6a4226" stroke-width="26" stroke-linecap="round"/><path d="M-50,-40 q20,-30 50,-34" stroke="#fff" stroke-width="8" fill="none" opacity="0.7"/></g>`);
        k.tl.fromTo(lens, { x: 600, y: 650, opacity: 0 }, { x: tgt[0], y: tgt[1] + 90, opacity: 1, duration: 1.2, ease: "power2.inOut" }, e.t);
        k.tl.to(lens, { scale: 1.25, transformOrigin: "0px 0px", duration: 0.3, yoyo: true, repeat: 1 }, e.t + 1.2);
        k.tl.to(lens, { opacity: 0, duration: 0.4 }, Math.min(k.t1 - 0.4, e.t + 3));
      } else if (e.do === "revelar") {
        if(cardEls.length)k.tl.set(cardEls,{visibility:'hidden'},e.t);
        const st = k.svg(k.front, `<g><rect x="700" y="520" width="520" height="92" rx="10" fill="#fff3ce" stroke="#d8202f" stroke-width="8"/>${D.text(960, 581, 56, e.text || "CULPADO", { fill: "#ae1424", font: "Impact, Arial Black, sans-serif" })}</g>`);
        k.tl.fromTo(st, { scale: .94, opacity: 0, transformOrigin: "50% 50%" }, { scale: 1, opacity: 1, duration: 0.18, ease: "power2.out" }, e.t);
        k.shake(e.t + 0.25, 10, 0.4);
      }
    });
    // mesa com luminária (frente/meio)
    k.svg(k.mid, `<rect x="-200" y="880" width="2320" height="300" fill="#2a2018"/><path d="M-200,880 L2120,880" ${ink(3)}/>`);
    k.svg(k.front, `<rect x="160" y="900" width="700" height="30" fill="#5a3826" ${ink(4)}/><rect x="180" y="930" width="660" height="200" fill="#4a2c1c" ${ink(4)}/>` +
      `<path d="M330,900 L320,800 L250,760" fill="none" ${ink(7)} stroke="#2a4a3a"/><path d="M200,740 L290,730 L300,790 L220,800Z" fill="#2f6a4a" ${ink(4)}/><path d="M220,800 L300,790 L420,900 L180,900Z" fill="#ffe9a0" opacity="0.2"/>` +
      `<rect x="640" y="870" width="120" height="30" fill="#f6f2e8" ${ink(2)} transform="rotate(-6 700 885)"/>`);
  };
})();
