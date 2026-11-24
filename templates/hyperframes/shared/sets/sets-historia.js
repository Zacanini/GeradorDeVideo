/* Cenários de história (ver sets.js para o kit `k`). */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const ink = D.ink;
  const grad = (k, layer, id, top, bot, y0 = -300, h = 1700) => k.svg(layer, `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bot}"/></linearGradient></defs><rect x="-300" y="${y0}" width="2520" height="${h}" fill="url(#${id})"/>`).nextElementSibling;
  const over = (k, layer, color, t, to = 0.6, dur = 2.5) => {   // escurece/tinge o céu (pôr do sol, tempestade)
    const r = k.svg(layer, `<rect x="-300" y="-300" width="2520" height="1700" fill="${color}" opacity="0"/>`);
    k.tl.fromTo(r, { opacity: 0 }, { opacity: to, duration: dur, ease: "power1.inOut" }, t);
    return r;
  };
  const dust = (k, layer, x, y, s, t, seed, col = "#cbb894") => {
    const c = k.svg(layer, `<g>${D.smoke(x, y, s, col, seed)}</g>`);
    k.tl.fromTo(c, { scale: 0.2, opacity: 0, transformOrigin: "50% 100%" }, { scale: 1.3, opacity: 0.95, duration: 0.5, ease: "power3.out" }, t);
    k.tl.to(c, { opacity: 0, y: -60, duration: 1.4 }, t + 0.8);
    return c;
  };

  R["canal-romano"] = (k) => {
    k.sky(["#a7c7d8", "#f1d2a5"], "#716451", 835);
    k.svg(k.back, D.hills(670, 220, 1920, "#9d9979", 29));
    k.svg(k.mid, `<path d="M350 485 L1500 652 L1500 910 L350 910 Z" fill="#88664f" ${ink(5)}/>` +
      `<path d="M350 485 L1500 652" stroke="#d6b79a" stroke-width="88" stroke-linecap="round"/>` +
      `<path d="M350 485 L1500 652" stroke="#284b53" stroke-width="52" stroke-linecap="round"/>`);
    const stream = k.svg(k.mid, `<path d="M350 485 L1500 652" fill="none" stroke="#6de2eb" stroke-width="30" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>`);
    const arrows = Array.from({ length: 3 }, () => k.svg(k.mid, `<path d="M-25 -16 L0 0 L-25 16" fill="none" stroke="#f4ffff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>`));
    k.on("fluir", (t) => {
      k.tl.to(stream, { attr: { "stroke-dashoffset": 0 }, duration: 1.25, ease: "none" }, t);
      arrows.forEach((arrow, i) => {
        const at = t + 0.55 + i * 0.27;
        k.tl.fromTo(arrow, { x: 530, y: 511, opacity: 0 }, { x: 1310, y: 624, opacity: 1, duration: 1.8, ease: "none", immediateRender: false }, at);
        k.tl.to(arrow, { opacity: 0, duration: 0.25 }, at + 1.8);
      });
    });
  };

  // ── biblioteca: livro que abre e brilha, livro que despenca, pilha que cresce ───────────────────────────
  R.biblioteca = (k) => {
    k.sky(["#5a3a2a", "#4a2f22"], "#6b4530", 860);
    grad(k, k.back, k.s.id + "-w", "#6a4630", "#3f281c");
    const cols = ["#8a2f2a", "#2f5a8a", "#3f7a46", "#c9a24a", "#6a3f8a", "#a85a2a", "#2a2a3a"];
    const shelf = (x0, w, y0, rows, seed) => {
      const Rn = k.rng(seed); let s = `<rect x="${x0}" y="${y0}" width="${w}" height="${rows * 130 + 20}" fill="#4a2c1c" ${ink(4)}/>`;
      for (let r = 0; r < rows; r++) { const y = y0 + 20 + r * 130 + 110; let x = x0 + 14;
        while (x < x0 + w - 40) { const bw = 18 + Rn() * 22, bh = 70 + Rn() * 36; s += D.book(x, y, bw, bh, cols[Math.floor(Rn() * cols.length)]); x += bw + 2; }
        s += `<rect x="${x0}" y="${y}" width="${w}" height="16" fill="#6b4530" ${ink(3)}/>`; }
      return s;
    };
    k.svg(k.back, shelf(-100, 560, 60, 6, 3) + shelf(1380, 640, 60, 6, 5));
    // janela com feixe de luz
    k.svg(k.back, `<rect x="760" y="80" width="400" height="460" rx="200" fill="#ffe9b0" ${ink(5)}/><path d="M960,80 L960,540 M760,330 L1160,330" ${ink(6)}/>`);
    k.svg(k.back, `<path d="M780,300 L1140,300 L1420,1080 L560,1080 Z" fill="#ffe9b0" opacity="0.12"/>`);
    // estante do meio com o livro que cai (à direita)
    k.svg(k.mid, `<rect x="-200" y="860" width="2320" height="300" fill="#6b4530"/><path d="M-200,860 L2120,860" ${ink(3)}/>` + Array.from({ length: 12 }, (_, i) => `<path d="M${-200 + i * 190},860 L${-500 + i * 260},1080" stroke="#5a3826" stroke-width="3"/>`).join(""));
    k.svg(k.mid, shelf(1200, 300, 300, 4, 11));
    const fall = k.svg(k.mid, `<g>${D.book(-14, 0, 28, 100, "#b8402f")}</g>`);
    k.tl.set(fall, { x: 1430, y: 430 }, 0);
    // escada
    k.svg(k.mid, `<path d="M1170,860 L1240,300 M1250,860 L1320,300" ${ink(6)} stroke="#8a5a33"/>` + Array.from({ length: 8 }, (_, i) => `<path d="M${1175 + i * 8.7},${800 - i * 70} L${1255 + i * 8.7},${800 - i * 70}" ${ink(5)} stroke="#8a5a33"/>`).join(""));
    // mesa com livro e vela
    k.svg(k.mid, `<rect x="820" y="770" width="420" height="24" fill="#7a4e2b" ${ink(4)}/><rect x="850" y="794" width="22" height="100" fill="#6a4226" ${ink(3)}/><rect x="1190" y="794" width="22" height="100" fill="#6a4226" ${ink(3)}/>` +
      `<rect x="1150" y="700" width="20" height="70" fill="#f3ead2" ${ink(3)}/><path d="M1160,700 q-12,-24 0,-44 q12,20 0,44Z" fill="#ffb53d" class="flm"/>`);
    const flame = k.mid.querySelector(".flm");
    k.frame((t) => flame.setAttribute("transform", `translate(1160,700) scale(${1 + 0.1 * Math.sin(t * 17)},${1 + 0.15 * Math.sin(t * 11)}) translate(-1160,-700)`));
    const title = (k.events.find((e) => e.do === "abrir-livro") || {}).text || k.texts[0] || "";
    const closed = k.svg(k.mid, `<g><rect x="930" y="730" width="170" height="40" rx="4" fill="#7a2a24" ${ink(4)}/>${title ? D.text(1015, 762, 26, title, { fill: "#f3d98a", font: "Georgia, serif" }) : ""}</g>`);
    const open = k.svg(k.mid, `<g opacity="0"><path d="M880,768 Q950,730 1015,760 Q1080,730 1150,768 L1150,780 L880,780 Z" fill="#f6eed6" ${ink(4)}/><path d="M1015,760 L1015,780" ${ink(3)}/><path d="M905,762 h80 M905,770 h70 M1040,762 h80 M1040,770 h70" stroke="#9a8a6a" stroke-width="3"/></g>`);
    k.on("abrir-livro", (t) => {
      k.tl.to(closed, { opacity: 0, duration: 0.2 }, t);
      k.tl.to(open, { opacity: 1, duration: 0.2 }, t + 0.1);
      const glow = k.svg(k.mid, `<g opacity="0"><ellipse cx="1015" cy="740" rx="180" ry="90" fill="#ffe27a" opacity="0.5"/></g>`);
      k.mid.insertBefore(glow, open);
      k.tl.to(glow, { opacity: 1, duration: 0.4 }, t + 0.2);
      const glyphs = ["A", "Ω", "π", "∑", "§", "α", "∞", "λ"];
      glyphs.forEach((g, i) => { const n = k.svg(k.mid, D.text(0, 0, 54, g, { cls: "livro-glyph", font: "Georgia, serif" }));
        k.tl.fromTo(n, { x: 960 + i * 18, y: 760, opacity: 0 }, { x: 760 + i * 70, y: 420 - (i % 3) * 60, opacity: 1, duration: 1.6, ease: "power2.out" }, t + 0.3 + i * 0.1);
        k.tl.to(n, { opacity: 0, duration: 0.6 }, t + 2.4 + i * 0.05); });
    });
    k.on("livro-cai", (t) => {
      k.tl.to(fall, { x: 1470, duration: 0.3, ease: "power1.out" }, t - 0.1);
      k.tl.to(fall, { y: 830, rotation: 200, duration: 0.6, ease: "power2.in" }, t + 0.2);
      k.tl.to(fall, { rotation: 270, y: 845, duration: 0.15 }, t + 0.8);
      dust(k, k.mid, 1470, 860, 0.5, t + 0.8, 7, "#b39a7a");
    });
    k.on("pilha", (t) => {
      for (let i = 0; i < 6; i++) { const b = k.svg(k.mid, `<g>${D.book(0, 0, 150 - (i % 2) * 20, 24, cols[(i * 3) % cols.length])}</g>`);
        k.tl.fromTo(b, { x: 860 + (i % 2) * 10, y: 500, opacity: 0, rotation: -12 }, { y: 770 - i * 24, opacity: 1, rotation: 0, duration: 0.35, ease: "bounce.out" }, t + i * 0.22); }
    });
    k.svg(k.front, `<path d="M360,1080 L380,930 L560,930 L580,1080" fill="#5a3826" ${ink(4)}/><rect x="350" y="910" width="240" height="30" rx="6" fill="#7a4e2b" ${ink(4)}/>`);
  };

  // ── campo de batalha: canhão dispara, tropas avançam, bandeira sobe na colina ───────────────────────────
  R["campo-batalha"] = (k) => {
    k.sky(["#8a8f98", "#d8cdb8"], "#6f7a48", 760);
    grad(k, k.back, k.s.id + "-sky", "#7f8792", "#e0d2b6", -300, 1100);
    k.svg(k.back, D.cloud(400, 200, 1.6, "#b8b9be", 3) + D.cloud(1400, 160, 2, "#a9abb2", 4));
    k.svg(k.back, D.hills(780, 160, 1920, "#9aa070", 91, 5) + `<path d="M1250,780 Q1450,560 1700,600 Q1850,640 2100,780 Z" fill="#8a9060" ${ink(3)}/>`);
    const fp = [1460, 610];
    const pole = k.svg(k.back, `<path d="M${fp[0]},${fp[1]} L${fp[0]},${fp[1] - 200}" ${ink(5)}/>`);
    const cA = (k.texts[0] || "#2f5aa8"), cB = (k.texts[1] || "#b8402f");
    const flag = k.svg(k.back, `<path d="M${fp[0]},0 Q${fp[0] + 50},-14 ${fp[0] + 100},4 L${fp[0] + 100},62 Q${fp[0] + 50},48 ${fp[0]},60 Z" fill="${cA}" ${ink(3)}/>`);
    k.tl.set(flag, { y: fp[1] - 60 }, 0);
    k.frame((t) => flag.setAttribute("d", `M${fp[0]},0 Q${fp[0] + 50},${-14 + 8 * Math.sin(t * 6)} ${fp[0] + 100},${4 + 6 * Math.sin(t * 6 + 1)} L${fp[0] + 100},62 Q${fp[0] + 50},${48 + 8 * Math.sin(t * 6)} ${fp[0]},60 Z`));
    // tropas ao longe (fileiras)
    const army = (n, col, y, s) => Array.from({ length: n }, (_, i) => D.person(i * 26, y + (i % 2) * 8, s, col) + `<path d="M${i * 26 + 10 * s},${y - 60 * s} l0,-40" stroke="${col}" stroke-width="2.5"/>`).join("");
    const rows = k.svg(k.back, `<g>${army(18, "#3a3a4a", 760, 0.55)}${army(16, "#2a2a3a", 790, 0.65)}</g>`);
    k.svg(k.back, `<g transform="translate(1520,0)">${army(10, "#5a2a2a", 770, 0.55)}</g>`);
    k.svg(k.mid, D.ground(800, "#6f7a48") + `<path d="M-100,880 Q500,840 1100,890 T2100,860 L2100,1200 L-100,1200Z" fill="#646e40"/>`);
    // canhão
    const CX = 1000, CY = 930;
    const barrel = k.svg(k.mid, `<g><rect x="${CX - 20}" y="${CY - 60}" width="200" height="56" rx="26" fill="#3a3a42" ${ink(4)}/><rect x="${CX + 160}" y="${CY - 66}" width="30" height="68" rx="8" fill="#2a2a30" ${ink(3)}/></g>`);
    k.tl.set(barrel, { rotation: -14, svgOrigin: `${CX} ${CY - 30}` }, 0);
    k.svg(k.mid, `<circle cx="${CX - 10}" cy="${CY + 10}" r="56" fill="#7a5233" ${ink(4)}/>` + Array.from({ length: 6 }, (_, i) => `<path d="M${CX - 10},${CY + 10} L${CX - 10 + Math.cos(i) * 56},${CY + 10 + Math.sin(i) * 56}" ${ink(3)}/>`).join("") + `<circle cx="${CX - 10}" cy="${CY + 10}" r="12" fill="#3a2a1a" ${ink(3)}/>`);
    k.on("disparar", (t, e, i) => {
      const mz = [CX + 190 * Math.cos(-0.244), CY - 30 + 190 * Math.sin(-0.244)];
      k.tl.to(barrel, { x: -30, duration: 0.08, ease: "power4.out" }, t); k.tl.to(barrel, { x: 0, duration: 0.6, ease: "power2.out" }, t + 0.1);
      const fl = k.svg(k.mid, `<g opacity="0">${D.rays(mz[0] + 20, mz[1] - 4, 10, 90, 9, "#ffd04a", 14)}<circle cx="${mz[0] + 30}" cy="${mz[1] - 6}" r="44" fill="#fff3a0"/></g>`);
      k.tl.fromTo(fl, { opacity: 1 }, { opacity: 0, duration: 0.25, immediateRender: false }, t); k.tl.set(fl, { opacity: 0 }, 0);
      dust(k, k.mid, mz[0] + 60, mz[1] + 10, 1.1, t + 0.02, 30 + i, "#d6d2cc");
      const ball = k.svg(k.back, `<circle r="9" fill="#1e1b26" opacity="0"/>`), tx = 1500 + (i % 3) * 120, ty = 740;
      k.tl.set(ball, { opacity: 1, x: mz[0] + 40, y: mz[1] }, t);
      k.tl.to(ball, { x: tx, duration: 0.9, ease: "none" }, t);
      k.tl.to(ball, { y: mz[1] - 240, duration: 0.42, ease: "power2.out" }, t);
      k.tl.to(ball, { y: ty, duration: 0.48, ease: "power2.in" }, t + 0.42);
      k.tl.set(ball, { opacity: 0 }, t + 0.9);
      const ex = k.svg(k.back, `<g>${D.smoke(tx, ty - 30, 0.8, "#6a6460", 40 + i)}<circle cx="${tx}" cy="${ty - 20}" r="40" fill="#ffb02a" class="xp"/></g>`);
      k.tl.fromTo(ex, { scale: 0.1, opacity: 0, transformOrigin: "50% 100%" }, { scale: 1.2, opacity: 1, duration: 0.3, ease: "power3.out" }, t + 0.9);
      k.tl.to(ex, { opacity: 0, y: -50, duration: 1.5 }, t + 1.3);
      k.flash(t, "#fff1c0", 0.35, 0.5); k.shake(t, 16, 0.7);
    });
    k.on("avancar", (t) => k.tl.fromTo(rows, { x: -120 }, { x: 520, duration: 6, ease: "none" }, t - 0.3));
    k.on("bandeira", (t, e) => {
      if (e.text) flag.setAttribute("fill", e.text);
      k.tl.fromTo(flag, { y: fp[1] - 60 }, { y: fp[1] - 200, duration: 1.3, ease: "power2.inOut" }, t);
    });
    // sacos de areia (trincheira) na frente: o boneco fica atrás deles
    const bag = (x, y) => `<path d="M${x - 60},${y} Q${x - 66},${y - 46} ${x},${y - 50} Q${x + 66},${y - 46} ${x + 60},${y} Q${x},${y + 14} ${x - 60},${y}Z" fill="#c9b07a" ${ink(4)}/>`;
    k.svg(k.front, [380, 500, 620, 740, 860].map((x) => bag(x, 1050)).join("") + [440, 560, 680, 800].map((x) => bag(x, 1000)).join("") + bag(500, 955) + bag(620, 955));
  };

  // ── navio no mar: ondas vivas, partida, tempestade, terra à vista; o boneco no cais ─────────────────────
  R["navio-mar"] = (k) => {
    k.sky(["#6fb3e8", "#e0f0fb"], "#2f6fa0", 640);
    grad(k, k.back, k.s.id + "-sky", "#6fb3e8", "#e6f3fb", -300, 960);
    const sunEl = k.svg(k.back, `<g>${D.sun(1500, 180, 46)}</g>`);
    const clouds = k.svg(k.back, `<g>${D.cloud(300, 200, 1, "#fff", 2)}${D.cloud(1200, 130, 0.8, "#fff", 3)}</g>`);
    k.frame((t) => clouds.setAttribute("transform", `translate(${((t - k.t0) * 12) % 300},0)`));
    const storm = k.events.filter((e) => e.do === "tempestade").map((e) => e.t);
    const amp = (t) => 1 + storm.reduce((m, b) => m + (t > b ? 1.8 * Math.min(1, (t - b) / 1.5) : 0), 0);
    const island = k.svg(k.back, `<g><path d="M640,650 Q760,560 900,650 Z" fill="#d8c08a" ${ink(3)}/><path d="M780,600 Q790,520 770,470" ${ink(6)} stroke="#7a5233" fill="none"/>${[0, 1, 2, 3, 4].map((i) => `<path d="M770,470 q${Math.cos(i * 1.3) * 60},${-20 + Math.sin(i * 1.3) * 20} ${Math.cos(i * 1.3) * 90},${30}" stroke="#3f8a3a" stroke-width="12" fill="none" stroke-linecap="round"/>`).join("")}</g>`);
    k.tl.set(island, { y: 120 }, 0);
    const wave = (y, col, a, f, sp, ph) => { const p = k.svg(k.back, `<path fill="${col}"/>`); k.frame((t) => { const A = a * amp(t); let d = `M-300,${y}`;
      for (let x = -300; x <= 2220; x += 60) d += ` L${x},${(y + A * Math.sin(x / f + t * sp + ph)).toFixed(1)}`; p.setAttribute("d", d + " L2220,1300 L-300,1300 Z"); }); return p; };
    wave(650, "#3a86c0", 6, 90, 1.2, 0);
    const SH = [1220, 690];
    const ship = k.svg(k.back, `<g><g class="hull"><path d="M-170,0 L170,0 L130,70 L-140,70 Z" fill="#7a4a2a" ${ink(4)}/><path d="M-160,14 L160,14" stroke="#e8c34a" stroke-width="5"/>${k.texts[0] ? D.text(0, 54, 30, k.texts[0], { fill: "#f3d98a", font: "Georgia, serif" }) : ""}<path d="M-20,0 L-20,-260 M70,0 L70,-200" ${ink(6)}/><path d="M-20,-250 Q60,-190 -20,-110 Z M-20,-100 Q80,-60 -20,-10 Z M70,-190 Q130,-140 70,-80 Z" fill="#f6f0de" ${ink(3)}/><path d="M-20,-260 l40,12 l-40,10Z" fill="#c8402f"/></g></g>`);
    k.tl.set(ship, { x: SH[0], y: SH[1] }, 0);
    const hull = ship.querySelector(".hull");
    k.frame((t) => { const A = amp(t); hull.setAttribute("transform", `translate(0,${(5 * A * Math.sin(t * 1.6)).toFixed(1)}) rotate(${(2.2 * A * Math.sin(t * 1.3 + 0.5)).toFixed(2)})`); });
    wave(720, "#2f78b2", 10, 110, 1.6, 1);
    wave(800, "#2a6aa0", 14, 130, 2, 2);
    // cais (meio) e postes (frente)
    k.svg(k.mid, `<path d="M-200,940 L2120,940 L2120,1200 L-200,1200 Z" fill="#9a6b45" ${ink(4)}/>` + Array.from({ length: 16 }, (_, i) => `<path d="M${-200 + i * 150},940 L${-200 + i * 150},1080" stroke="#7a5233" stroke-width="4"/>`).join("") + `<path d="M-200,990 L2120,990" stroke="#7a5233" stroke-width="3"/>` +
      `<rect x="1360" y="880" width="80" height="60" fill="#8a5a33" ${ink(3)}/><rect x="1450" y="900" width="70" height="40" fill="#7a4a2a" ${ink(3)}/>`);
    k.svg(k.front, [440, 1520].map((x) => `<rect x="${x - 22}" y="880" width="44" height="220" rx="8" fill="#7a5233" ${ink(4)}/><path d="M${x - 24},900 q24,14 48,0" ${ink(3)} stroke="#d9c08a" fill="none"/>`).join(""));
    k.on("zarpar", (t) => k.tl.to(ship, { x: 1600, y: 655, scale: 0.35, duration: 5, ease: "power1.in" }, t));
    k.on("tempestade", (t) => {
      k.back.insertBefore(over(k, k.back, "#2a3040", t, 0.8, 1.5), island);
      const Rn = k.rng(4); let s = "";
      for (let i = 0; i < 140; i++) s += `<path d="M${(Rn() * 2200 - 140).toFixed(0)},${(Rn() * 1100).toFixed(0)} l-14,40" stroke="#cfe3ff" stroke-width="3" opacity="0.6"/>`;
      const r1 = k.svg(k.front, `<g opacity="0">${s}</g>`), r2 = k.svg(k.front, `<g opacity="0">${s}</g>`);
      k.frame((tt) => { const y = ((tt - k.t0) * 1500) % 1100; r1.setAttribute("transform", `translate(${-y * 0.35},${y - 1100})`); r2.setAttribute("transform", `translate(${-y * 0.35},${y})`); });
      k.tl.to([r1, r2], { opacity: 1, duration: 1 }, t + 0.3);
      const b = k.svg(k.back, `<path d="M1000,0 L960,180 L1010,200 L940,420 L1000,440 L930,640" stroke="#fffbe6" stroke-width="8" fill="none" opacity="0"/>`);
      k.tl.set(b, { opacity: 1 }, t + 0.4); k.tl.set(b, { opacity: 0 }, t + 0.55); k.tl.set(b, { opacity: 1 }, t + 0.62); k.tl.set(b, { opacity: 0 }, t + 0.8);
      k.flash(t + 0.4, "#eef3ff", 0.6, 0.8); k.shake(t + 0.45, 9, 0.6);
    });
    k.on("terra-a-vista", (t) => k.tl.fromTo(island, { y: 120 }, { y: 0, duration: 1.4, ease: "power2.out" }, t));
  };

  // ── cidade antiga: templo, coluna que tomba, fogo, multidão, faixa no frontão ───────────────────────────
  R["cidade-antiga"] = (k) => {
    k.sky(["#5fa2de", "#f3e6c6"], "#d9c39a", 860);
    grad(k, k.back, k.s.id + "-sky", "#5fa2de", "#f6ead0", -300, 1180);
    k.svg(k.back, D.sun(420, 170, 46) + D.hills(800, 140, 1920, "#b9b48a", 13, 5));
    k.svg(k.back, [180, 1700, 1800].map((x) => `<path d="M${x},820 Q${x - 30},620 ${x},480 Q${x + 30},620 ${x},820Z" fill="#3f6a3a" ${ink(3)}/>`).join("") +
      `<rect x="1500" y="640" width="160" height="180" fill="#e8dcc0" ${ink(3)}/><path d="M1490,640 L1580,590 L1670,640Z" fill="#c9a07a" ${ink(3)}/><rect x="260" y="660" width="140" height="160" fill="#e8dcc0" ${ink(3)}/>`);
    const fire = k.svg(k.back, `<g opacity="0">${D.smoke(1560, 430, 1.6, "#5a5450", 3)}${D.smoke(1450, 300, 2, "#6a6460", 4)}<path class="fl" fill="#ff7a1a" ${ink(3)}/></g>`);
    const fl = fire.querySelector(".fl");
    k.frame((t) => { const pts = [[1430, 650]]; for (let i = 0; i <= 6; i++) pts.push([1450 + i * 35, 650 - 80 - (i % 2 ? 90 : 30) - 40 * Math.sin(t * 8 + i * 1.9)]); pts.push([1690, 650]);
      fl.setAttribute("d", D.smooth(pts, false) + " Z"); });
    k.svg(k.mid, D.ground(860, "#d9c39a") + `<path d="M-200,900 L2120,900" stroke="#c4ad84" stroke-width="3"/>`);
    // templo
    const T = [1100, 840], W = 640;
    k.svg(k.mid, [0, 1, 2].map((i) => `<rect x="${T[0] - W / 2 - 40 + i * 20}" y="${T[1] - i * 26}" width="${W + 80 - i * 40}" height="26" fill="#efe6d0" ${ink(3)}/>`).join(""));
    const colX = Array.from({ length: 6 }, (_, i) => T[0] - W / 2 + 40 + i * ((W - 80) / 5));
    const col = (x) => `<rect x="${x - 26}" y="${T[1] - 380}" width="52" height="300" fill="#f6efdc" ${ink(3)}/><path d="M${x - 10},${T[1] - 375} v290 M${x + 10},${T[1] - 375} v290" stroke="#d6c9a8" stroke-width="3"/><rect x="${x - 36}" y="${T[1] - 396}" width="72" height="18" fill="#efe6d0" ${ink(3)}/><rect x="${x - 34}" y="${T[1] - 84}" width="68" height="14" fill="#efe6d0" ${ink(3)}/>`;
    k.svg(k.mid, colX.slice(0, 5).map(col).join(""));
    const last = k.svg(k.mid, `<g>${col(colX[5])}</g>`);
    k.svg(k.mid, `<rect x="${T[0] - W / 2 - 20}" y="${T[1] - 430}" width="${W + 40}" height="36" fill="#efe6d0" ${ink(3)}/><path d="M${T[0] - W / 2 - 30},${T[1] - 430} L${T[0]},${T[1] - 560} L${T[0] + W / 2 + 30},${T[1] - 430} Z" fill="#f3ead6" ${ink(4)}/><path d="M${T[0] - W / 2 + 40},${T[1] - 440} L${T[0]},${T[1] - 530} L${T[0] + W / 2 - 40},${T[1] - 440} Z" fill="none" stroke="#d6c9a8" stroke-width="3"/>`);
    // estátua
    k.svg(k.mid, `<rect x="560" y="740" width="70" height="120" fill="#d8ccb0" ${ink(3)}/>${D.person(595, 740, 1.6, "#cfc3a6")}`);
    k.on("ruir", (t) => {
      k.tl.to(last, { rotation: 4, svgOrigin: `${colX[5] + 26} ${T[1] - 70}`, duration: 0.1, yoyo: true, repeat: 3 }, t - 0.3);
      k.tl.to(last, { rotation: 88, svgOrigin: `${colX[5] + 26} ${T[1] - 70}`, duration: 0.9, ease: "power2.in" }, t + 0.1);
      dust(k, k.mid, colX[5] + 200, T[1] - 40, 1.2, t + 0.95, 9);
      k.shake(t + 1, 12, 0.6);
    });
    k.on("fogo", (t) => k.tl.fromTo(fire, { opacity: 0 }, { opacity: 1, duration: 1.2 }, t));
    k.on("faixa", (t, e) => {
      const b = k.svg(k.mid, `<g><path d="M${T[0] - 220},${T[1] - 470} L${T[0] + 220},${T[1] - 470} L${T[0] + 200},${T[1] - 400} L${T[0] - 200},${T[1] - 400} Z" fill="#b8402f" ${ink(3)}/>${D.text(T[0], T[1] - 420, 54, e.text || "SPQR", { fill: "#f3d98a", font: "Georgia, serif" })}</g>`);
      k.tl.fromTo(b, { scaleY: 0, transformOrigin: "50% 0%" }, { scaleY: 1, duration: 0.5, ease: "back.out(2)" }, t);
    });
    k.on("multidao", (t) => {
      const Rn = k.rng(21); let s = "";
      for (let i = 0; i < 30; i++) { const x = 380 + i * 40 + Rn() * 20, sc = 1.1 + Rn() * 0.5, c = ["#6a4a3a", "#3a4a6a", "#7a3a3a", "#4a5a3a"][i % 4];
        const sc2 = sc * 1.5, y = 1100; s += `<g class="pp">${D.person(x, y, sc2, c)}<path class="arm" d="M${x - 12 * sc2},${y - 46 * sc2} l-14,-34 M${x + 12 * sc2},${y - 46 * sc2} l14,-34" stroke="${c}" stroke-width="${6 * sc2}" stroke-linecap="round"/></g>`; }
      const crowd = k.svg(k.front, `<g>${s}</g>`);
      k.tl.fromTo(crowd, { y: 160 }, { y: 0, duration: 0.6, ease: "power2.out" }, t - 0.2);
      k.frame((tt) => crowd.querySelectorAll(".pp").forEach((p, i) => p.setAttribute("transform", `translate(0,${tt > t ? -6 * Math.abs(Math.sin(tt * 7 + i)) : 0})`)));
    });
    k.svg(k.front, `<path d="M1440,1080 Q1460,990 1560,1000 Q1660,990 1680,1080 Z" fill="#d8ccb0" ${ink(4)}/>`);
  };

  // ── pirâmides: construção em blocos, tempestade de areia, pôr do sol, placa de hieróglifos ─────────────
  R.piramides = (k) => {
    k.sky(["#5aa6e0", "#fbe3b0"], "#e2bd7a", 820);
    grad(k, k.back, k.s.id + "-sky", "#5aa6e0", "#fde6b6", -300, 1150);
    const sun = k.svg(k.back, `<g>${D.sun(1480, 220, 64, "#fff0b0", "#ffcf4a")}</g>`);
    k.svg(k.back, `<path d="M1300,830 L1520,560 L1740,830Z" fill="#d9b06a" ${ink(3)}/><path d="M1520,560 L1600,830 L1740,830Z" fill="#c09050" opacity="0.6"/><path d="M200,830 L360,640 L520,830Z" fill="#dcb571" ${ink(3)}/>`);
    k.svg(k.mid, `<path d="M-200,830 Q300,790 800,820 T1700,810 T2200,830 L2200,1200 L-200,1200Z" fill="#e2bd7a" ${ink(3)}/>`);
    // pirâmide principal em fileiras de blocos (constrói de baixo para cima)
    const P = [1120, 850], N = 9, BW = 66, BH = 42, rows = [];
    for (let r = 0; r < N; r++) {
      const n = N - r, x0 = P[0] - (n * BW) / 2, y = P[1] - (r + 1) * BH;
      let s = ""; for (let i = 0; i < n; i++) s += `<rect x="${x0 + i * BW}" y="${y}" width="${BW}" height="${BH}" fill="${(i + r) % 2 ? "#e0b872" : "#d6aa62"}" ${ink(2.5)}/>`;
      rows.push(k.svg(k.mid, `<g>${s}</g>`));
    }
    rows.push(k.svg(k.mid, `<g><path d="M${P[0]},${P[1] - N * BH - 50} L${P[0] + BW / 2},${P[1] - N * BH} L${P[0] - BW / 2},${P[1] - N * BH}Z" fill="#f3d98a" ${ink(3)}/></g>`));
    k.on("construir", (t) => rows.forEach((g, r) => k.tl.fromTo(g, { y: -400, opacity: 0 }, { y: 0, opacity: 1, duration: 0.35, ease: "bounce.out" }, t + r * 0.28)));
    // camelo
    const camel = `<g transform="translate(560,830)"><path d="M0,0 L0,-60 Q10,-100 50,-90 Q70,-130 95,-95 Q120,-120 135,-90 L150,-90 Q165,-120 180,-125 L195,-118 L185,-100 L165,-80 L160,0 M30,-60 L30,0 M130,-70 L130,0" fill="#b07a3a" stroke="#1e1b26" stroke-width="3"/></g>`;
    k.svg(k.mid, camel);
    k.on("por-do-sol", (t) => { over(k, k.back, "#c0502a", t, 0.45, 3); k.back.appendChild(sun); k.tl.to(sun, { y: 420, duration: 3.5, ease: "power1.in" }, t); });
    k.on("tempestade-areia", (t) => {
      const veil = k.svg(k.front, `<rect x="-300" y="-300" width="2520" height="1700" fill="#d9a45a" opacity="0"/>`);
      k.tl.to(veil, { opacity: 0.55, duration: 0.8 }, t); k.tl.to(veil, { opacity: 0, duration: 1.2 }, t + 2.6);
      const Rn = k.rng(7); let s = "";
      for (let i = 0; i < 120; i++) s += `<path d="M${Rn() * 2000},${Rn() * 1100} l${60 + Rn() * 90},${-4 - Rn() * 8}" stroke="#f3d9a0" stroke-width="${2 + Rn() * 3}" opacity="${0.4 + Rn() * 0.5}" stroke-linecap="round"/>`;
      const g = k.svg(k.front, `<g opacity="0">${s}</g>`);
      k.tl.to(g, { opacity: 1, duration: 0.5 }, t); k.tl.to(g, { opacity: 0, duration: 1 }, t + 2.8);
      k.frame((tt) => g.setAttribute("transform", `translate(${((tt - k.t0) * 900) % 400 - 200},0)`));
    });
    k.on("hieroglifos", (t, e) => {
      const tb = k.svg(k.mid, `<g><rect x="660" y="420" width="380" height="250" rx="10" fill="#cdb48a" ${ink(4)}/><rect x="676" y="436" width="348" height="218" rx="6" fill="none" stroke="#a88a5a" stroke-width="3"/>` +
        `<path d="M700,480 h30 M700,500 q15,-20 30,0 M760,470 l10,20 l10,-20 M800,480 a10,10 0 1,0 0.1,0 M880,470 v30 M900,470 l20,30 M940,480 h40 M960,470 v20" stroke="#6a4a2a" stroke-width="4" fill="none"/>${D.text(850, 620, 66, e.text || "3.000 a.C.", { fill: "#c9902a", font: "Georgia, serif", extra: 'stroke="#5a3a1a" stroke-width="2"' })}</g>`);
      k.pop(tb, t, 0.5, 0.3);
    });
    k.svg(k.front, `<path d="M-100,1080 Q300,1000 700,1040 Q900,1060 960,1080Z" fill="#d6ad68" ${ink(3)}/>`);
  };

  // ── castelo medieval: ponte levadiça, catapulta, estandartes, coroa ─────────────────────────────────────
  R.castelo = (k) => {
    k.sky(["#7aa8d8", "#e8eef0"], "#6a8a48", 820);
    grad(k, k.back, k.s.id + "-sky", "#7aa8d8", "#eaf0f2", -300, 1130);
    k.svg(k.back, D.cloud(300, 180, 1.2, "#fff", 5) + D.cloud(1550, 140, 1, "#fff", 6) + D.hills(820, 150, 1920, "#88a868", 33, 5));
    // colina do castelo
    k.svg(k.mid, `<path d="M500,880 Q700,640 1120,620 Q1540,640 1740,880 Z" fill="#7a9a58" ${ink(4)}/>`);
    const C = [1120, 640], stone = "#b9b4a8";
    const tower = (x, h, w = 110) => `<rect x="${x - w / 2}" y="${C[1] - h}" width="${w}" height="${h}" fill="${stone}" ${ink(4)}/><path d="M${x - w / 2 - 14},${C[1] - h} L${x},${C[1] - h - 130} L${x + w / 2 + 14},${C[1] - h}Z" fill="#6a5aa0" ${ink(4)}/><rect x="${x - 14}" y="${C[1] - h + 50}" width="28" height="44" rx="14" fill="#3a3440" ${ink(3)}/>`;
    k.svg(k.mid, `<rect x="${C[0] - 300}" y="${C[1] - 220}" width="600" height="220" fill="${stone}" ${ink(4)}/>` + Array.from({ length: 11 }, (_, i) => `<rect x="${C[0] - 300 + i * 56}" y="${C[1] - 250}" width="34" height="32" fill="${stone}" ${ink(3)}/>`).join("") +
      `<path d="M${C[0] - 300},${C[1] - 150} h600 M${C[0] - 300},${C[1] - 80} h600" stroke="#9a958a" stroke-width="3"/>` + tower(C[0] - 330, 340) + tower(C[0] + 330, 340) + tower(C[0], 430, 140) +
      `<path d="M${C[0] - 70},${C[1]} L${C[0] - 70},${C[1] - 110} Q${C[0]},${C[1] - 170} ${C[0] + 70},${C[1] - 110} L${C[0] + 70},${C[1]} Z" fill="#2a2430" ${ink(4)}/>`);
    const crack = k.svg(k.mid, `<path d="M${C[0] - 200},${C[1] - 200} l20,40 l-16,30 l24,36 l-10,30" fill="none" ${ink(4)} opacity="0"/>`);
    const bridge = k.svg(k.mid, `<g><rect x="${C[0] - 70}" y="${C[1] - 150}" width="140" height="150" fill="#8a5a33" ${ink(4)}/>${[1, 2, 3, 4].map((i) => `<path d="M${C[0] - 70},${C[1] - 150 + i * 30} h140" stroke="#6a4226" stroke-width="4"/>`).join("")}</g>`);
    // estandartes (enrolados até a ação)
    const bc = k.texts[0] || "#c8402f";
    const banners = [C[0] - 330, C[0], C[0] + 330].map((x, i) => k.svg(k.mid, `<g><path d="M${x - 30},${C[1] - (i === 1 ? 300 : 230)} h60 v110 l-30,-22 l-30,22Z" fill="${bc}" ${ink(3)}/><path d="M${x - 12},${C[1] - (i === 1 ? 270 : 200)} l12,-14 l12,14 l-12,14Z" fill="#f3d98a"/></g>`));
    if (k.has("estandarte")) banners.forEach((b) => k.tl.set(b, { scaleY: 0, transformOrigin: "50% 0%" }, 0));
    k.on("estandarte", (t) => banners.forEach((b, i) => k.tl.to(b, { scaleY: 1, duration: 0.6, ease: "back.out(2)" }, t + i * 0.15)));
    k.on("ponte", (t) => k.tl.fromTo(bridge, { scaleY: 1, svgOrigin: `${C[0]} ${C[1]}` }, { scaleY: -0.42, duration: 1.4, ease: "bounce.out" }, t));
    k.svg(k.mid, `<path d="M-200,880 L2120,880 L2120,1200 L-200,1200Z" fill="#6a8a48"/><path d="M-200,880 L2120,880" ${ink(3)}/><path d="M${C[0] - 60},880 L${C[0] - 260},1080 L${C[0] + 160},1080 L${C[0] + 60},880Z" fill="#b8a27a" opacity="0.7"/>`);
    k.on("catapulta", (t) => {
      const st = k.svg(k.back, `<circle r="20" fill="#6a6460" ${ink(3)} opacity="0"/>`);
      k.tl.set(st, { opacity: 1, x: -100, y: 600 }, t - 0.3);
      k.tl.to(st, { x: C[0] - 200, duration: 1.1, ease: "none" }, t - 0.3);
      k.tl.to(st, { y: 150, duration: 0.55, ease: "power2.out" }, t - 0.3);
      k.tl.to(st, { y: C[1] - 180, duration: 0.55, ease: "power2.in" }, t + 0.25);
      k.tl.set(st, { opacity: 0 }, t + 0.8);
      k.mid.appendChild(st);
      dust(k, k.mid, C[0] - 200, C[1] - 150, 0.9, t + 0.8, 12, "#c9c4b8");
      k.tl.to(crack, { opacity: 1, duration: 0.1 }, t + 0.8);
      k.shake(t + 0.8, 12, 0.6);
    });
    k.on("coroa", (t) => {
      const cr = k.svg(k.mid, `<g><circle cx="${C[0]}" cy="${C[1] - 640}" r="120" fill="#ffe27a" opacity="0.4"/><path d="M${C[0] - 90},${C[1] - 590} L${C[0] - 100},${C[1] - 690} L${C[0] - 45},${C[1] - 640} L${C[0]},${C[1] - 710} L${C[0] + 45},${C[1] - 640} L${C[0] + 100},${C[1] - 690} L${C[0] + 90},${C[1] - 590}Z" fill="#f3c42a" ${ink(4)}/><circle cx="${C[0]}" cy="${C[1] - 620}" r="12" fill="#c8402f" ${ink(2)}/></g>`);
      k.pop(cr, t, 0.6);
      k.frame((tt) => { if (tt > t + 0.6) cr.setAttribute("transform", `translate(0,${8 * Math.sin(tt * 2.5)})`); });
    });
    k.svg(k.front, D.bush(440, 1100, 1.6, "#4f7a3a", 3) + D.tuft(620, 1082, 1.2, "#4f7a3a") + D.tuft(1400, 1084, 1.3, "#4f7a3a"));
  };

  // ── mapa antigo na parede: rota tracejada, X do destino, bússola ────────────────────────────────────────
  R["mapa-tesouro"] = (k) => {
    k.sky(["#5a3a2a", "#4a2f22"], "#5a3826", 900);
    grad(k, k.back, k.s.id + "-w", "#6a4630", "#4a2f22");
    k.svg(k.back, Array.from({ length: 12 }, (_, i) => `<path d="M-200,${i * 80} L2120,${i * 80}" stroke="#5a3826" stroke-width="4" opacity="0.6"/>`).join(""));
    const M = [620, 110, 1660, 780], id = k.s.id, SX = k.view.W < k.view.H ? -140 : 0, CX = SX ? 1330 : 1520;
    k.svg(k.mid, `<path d="M${M[0]},${M[1] + 20} Q${M[0] + 40},${M[1] - 10} ${(M[0] + M[2]) / 2},${M[1] + 6} Q${M[2] - 40},${M[1] - 14} ${M[2]},${M[1] + 16} L${M[2] - 10},${M[3]} Q${(M[0] + M[2]) / 2},${M[3] + 20} ${M[0] + 6},${M[3] - 6} Z" fill="#ecd9a8" ${ink(5)}/>` +
      `<path d="${D.blob(880, 380, 170, 14, 41, 0.3)}" fill="#cfe0a0" ${ink(3)}/><path d="${D.blob(1380, 520, 150, 13, 42, 0.32)}" fill="#cfe0a0" ${ink(3)}/>` +
      [[820, 340], [900, 400], [960, 330]].map(([x, y]) => `<path d="M${x - 26},${y + 20} L${x},${y - 20} L${x + 26},${y + 20}" fill="#b8a070" ${ink(3)}/>`).join("") +
      [[1330, 500], [1400, 560]].map(([x, y]) => D.pine(x, y + 30, 0.35, "#5a8a4a")).join("") +
      `<path d="M1100,300 q30,-10 60,0 q30,10 60,0 M1080,640 q30,-10 60,0 q30,10 60,0" stroke="#6a8ab0" stroke-width="3" fill="none"/>` +
      `<g transform="translate(${CX},250)"><circle r="56" fill="none" ${ink(3)}/><path d="M0,-70 L12,0 L0,70 L-12,0Z" fill="#b8402f" ${ink(2)}/><path d="M-70,0 L0,12 L70,0 L0,-12Z" fill="#3a3440" ${ink(2)}/>${D.text(0, -78, 30, "N", { fill: "#1e1b26", font: "Georgia, serif" })}</g>` +
      [[640, 120], [1640, 120], [640, 770], [1640, 770]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="10" fill="#c9a24a" ${ink(2)}/>`).join(""));
    const pathD = `M800,470 C900,560 1000,600 1100,560 S1260,420 1330,480 S1400,560 1420,560`;
    const route = k.svg(k.mid, `<g transform="translate(${SX},0)"><defs><mask id="${id}-rm" maskUnits="userSpaceOnUse"><path class="rv" d="${pathD}" stroke="#fff" stroke-width="20" fill="none"/></mask></defs><path d="${pathD}" stroke="#b8402f" stroke-width="7" stroke-dasharray="18 14" fill="none" stroke-linecap="round" mask="url(#${id}-rm)"/></g>`);
    const rv = route.querySelector(".rv");
    if (k.has("rota")) k.on("rota", (t) => k.draw(rv, t, 2, "power1.inOut")); else rv.style.opacity = 0;
    k.on("x", (t, e) => {
      const g = k.svg(k.mid, `<g transform="translate(${SX},0)"><path class="a" d="M1395,535 L1445,585" stroke="#c8202f" stroke-width="14" stroke-linecap="round"/><path class="b" d="M1445,535 L1395,585" stroke="#c8202f" stroke-width="14" stroke-linecap="round"/>${e.text ? D.text(1420, 650, 48, e.text, { fill: "#8a1a1a" }) : ""}</g>`);
      k.draw(g.querySelector(".a"), t, 0.2); k.draw(g.querySelector(".b"), t + 0.22, 0.2);
      if (e.text) k.show(g.querySelector("text"), t + 0.4);
    });
    // mesa com bússola e vela
    k.svg(k.mid, `<rect x="-200" y="900" width="2320" height="300" fill="#5a3826"/><rect x="700" y="840" width="900" height="30" fill="#7a4e2b" ${ink(4)}/><rect x="720" y="870" width="860" height="230" fill="#6a4226" ${ink(4)}/>`);
    const B0 = [1200, 820];
    k.svg(k.mid, `<ellipse cx="${B0[0]}" cy="${B0[1]}" rx="70" ry="22" fill="#c9a24a" ${ink(3)}/><ellipse cx="${B0[0]}" cy="${B0[1] - 6}" rx="58" ry="16" fill="#f6efdc" ${ink(2)}/>` +
      `<rect x="1450" y="760" width="22" height="80" fill="#f3ead2" ${ink(3)}/><path d="M1461,760 q-12,-24 0,-44 q12,20 0,44Z" fill="#ffb53d"/><circle cx="1461" cy="740" r="60" fill="#ffd27a" opacity="0.2"/>`);
    const needle = k.svg(k.mid, `<path d="M${B0[0] - 48},${B0[1] - 6} L${B0[0]},${B0[1] - 12} L${B0[0] + 48},${B0[1] - 6} L${B0[0]},${B0[1]} Z" fill="#b8402f" ${ink(2)}/>`);
    const spins = k.events.filter((e) => e.do === "bussola").map((e) => e.t);
    k.frame((t) => { let a = 8 * Math.sin(t * 1.3); spins.forEach((b) => { const d = t - b; if (d > 0) a += 900 * (1 - Math.exp(-d * 1.4)) + 25 * Math.exp(-d * 2) * Math.sin(d * 12); });
      needle.setAttribute("transform", `translate(${B0[0]},${B0[1] - 6}) scale(1,0.3) rotate(${a}) scale(1,3.33) translate(${-B0[0]},${-B0[1] + 6})`); });
  };

  // ── aldeia no rio: ilustração, com lavoura, pesca e moradias aparecendo na fala ─────────────────────
  R["aldeia-rio"] = (k) => {
    k.sky(["#6e9b8f", "#f1d496"], "#65754a", 580);
    k.svg(k.back, D.sun(1220, 410, 76, "#fff0bc", "#eab16a")
      + D.hills(600, 135, 1920, "#52765a", 27, 6) + D.hills(670, 105, 1920, "#385b48", 51, 5));
    k.svg(k.mid, `<path d="M-180,765 Q420,665 780,765 T2090,710 L2090,1200 H-180Z" fill="#397485" ${ink(5)}/>
      <path d="M-150,925 Q390,825 690,955 T2060,925 L2060,1200 H-150Z" fill="#938752" ${ink(5)}/>`);
    const rows = k.svg(k.mid, '<g opacity="0">' + [800, 850, 900].map((x) =>
      `<path d="M${x - 70},955q18-44 110-44" fill="none" stroke="#5a492d" stroke-width="13" stroke-linecap="round"/>
       <path d="M${x},925q1-35-28-48m28,48q9-32 32-42" fill="none" stroke="#abc661" stroke-width="11" stroke-linecap="round"/>`).join("") + '</g>');
    const boat = k.svg(k.mid, `<g opacity="0"><path d="M920,819q91,24 178,-3q-40,56-137,35z" fill="#ab6b3c" ${ink(5)}/>
      <path d="M1030,766l31,65" stroke="#ebc58b" stroke-width="10" stroke-linecap="round"/>
      <path d="M1035,812q38,47 13,84" fill="none" stroke="#f5ecd2" stroke-width="3"/></g>`);
    const huts = k.svg(k.mid, '<g opacity="0">' + [[1080, 700, 1], [1240, 670, 0.7]].map(([x, y, s]) =>
      `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-81,0v-50q0-63 81-101q81,38 81,101v50z" fill="#bf9255" ${ink(5)}/>
       <path d="M-82,-35q5-68 82-116q77,48 82,116z" fill="#e1b873" ${ink(5)}/>
       <path d="M-25,0v-47q25-36 50,0v47z" fill="#503b2f"/></g>`).join("") + '</g>');
    k.svg(k.front, D.tuft(540, 1048, 1.4, "#496748") + D.tuft(1295, 1080, 1.5, "#496748"));
    k.on("cultivar", (t) => k.pop(rows, t, 0.52, 0.8));
    k.on("pescar", (t) => k.tl.fromTo(boat, { opacity: 0, x: 90 }, { opacity: 1, x: -110, duration: 2, ease: "power2.out" }, t));
    k.on("habitar", (t) => k.pop(huts, t, 0.55, 0.82));
  };

  // ── estrada do tempo: placas com datas ao longo de uma estrada que vai ao horizonte ─────────────────────
  R["estrada-tempo"] = (k) => {
    k.sky(["#7fc0ef", "#fdf1d6"], "#7aa85a", 620);
    grad(k, k.back, k.s.id + "-sky", "#7fc0ef", "#fdf1d6", -300, 940);
    k.svg(k.back, D.sun(960, 520, 70, "#fff3c0", "#ffd25a") + D.cloud(400, 200, 1.1, "#fff", 9) + D.cloud(1500, 170, 1.3, "#fff", 10));
    k.svg(k.back, D.hills(640, 120, 1920, "#a6cf86", 61, 6));
    k.svg(k.mid, `<rect x="-200" y="620" width="2320" height="700" fill="#7aa85a"/><path d="M-200,620 L2120,620" ${ink(3)}/>` +
      `<path d="M940,620 L980,620 L1420,1080 L500,1080 Z" fill="#c9b38a" ${ink(4)}/><path d="M960,620 L960,1080" stroke="#f6efdc" stroke-width="10" stroke-dasharray="40 40" opacity="0.8"/>` +
      [[300, 700, 0.6], [1600, 690, 0.7], [180, 800, 1], [1760, 820, 1.1]].map(([x, y, s]) => D.tree(x, y, s, { seed: x })).join(""));
    const dash = k.mid.querySelector("path[stroke-dasharray]");
    k.frame((t) => dash.setAttribute("stroke-dashoffset", (-(t - k.t0) * 40).toFixed(1)));
    // placas ao lado de cada marco
    const marks = ["marco1", "marco2", "marco3"].map((n) => k.spot(n));
    let idx = 0;
    k.events.filter((e) => e.do === "placa").sort((a, b) => a.t - b.t).forEach((e) => {
      const sp = marks[Math.min(idx, marks.length - 1)], s = sp[2], side = idx % 2 ? -1 : 1;
      const txt0 = e.text || String(idx + 1), w0 = Math.max(150, txt0.length * 34) * s;
      const vis = k.fmt === "vertical" ? [520, 1400] : [0, 1920];   // o vertical mostra só o miolo do mundo
      const half = 20 + ((sp[1] - 620) / 460) * 440, y = sp[1];
      const x = idx >= 2 ? sp[0] + 40 * s   // a placa mais distante fica no fim da estrada, ao lado do boneco
        : Math.min(vis[1] - w0 / 2 - 10, Math.max(vis[0] + w0 / 2 + 10, 960 + side * (half + 70 * s)));
      const txt = e.text || String(idx + 1);
      const w = Math.max(150, txt.length * 34) * s;
      const sign = k.svg(k.mid, `<g data-depth="${y}"><path d="M${x},${y} L${x},${y - 170 * s}" ${ink(5 * s + 1)} stroke="#7a5233"/><rect x="${x - w / 2}" y="${y - 230 * s}" width="${w}" height="${80 * s}" rx="${8 * s}" fill="#f6efdc" ${ink(4)}/>${D.text(x, y - 172 * s, 60 * s, txt, { fill: "#1e1b26", font: "Georgia, serif" })}</g>`);
      const nearer = [...k.mid.querySelectorAll("g[data-depth]")].find((g) => g !== sign && +g.dataset.depth > y);
      if (nearer) k.mid.insertBefore(sign, nearer);
      k.tl.fromTo(sign, { scaleY: 0, transformOrigin: "50% 100%" }, { scaleY: 1, duration: 0.5, ease: "back.out(2.2)" }, e.t - 0.2);
      idx++;
    });
    k.svg(k.front, D.tuft(560, 1082, 1.4, "#5a8a40") + D.tuft(1360, 1082, 1.4, "#5a8a40") + D.bush(1500, 1110, 1.2, "#4f7a3a", 4));
  };
})();
