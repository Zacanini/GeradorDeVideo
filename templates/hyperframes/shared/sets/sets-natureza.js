/* Cenários de natureza e espaço (ver sets.js para o kit `k`). */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const ink = D.ink;

  // céu com degradê (+ camada de crepúsculo que pode acender por cima)
  function skyRect(k, id, top, bot, h = 1080) {
    return k.svg(k.back, `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bot}"/></linearGradient></defs><rect x="-300" y="-300" width="2520" height="${h + 300}" fill="url(#${id})"/>`).nextElementSibling;
  }
  function drift(k, node, speed, span = 2400, x0 = 0) {   // nuvens/pássaros atravessando (função pura de t)
    k.frame((t) => { const x = ((x0 + (t - k.t0) * speed) % span + span) % span - 300; node.setAttribute("transform", `translate(${x},0)`); });
  }
  function birds(k, y, seed) {
    const g = k.svg(k.back, `<g>${[0, 1, 2].map((i) => `<path class="bd" d="M${i * 46},${y + (i % 2) * 18} q12,-12 24,0 q12,-12 24,0" fill="none" ${ink(3)}/>`).join("")}</g>`);
    drift(k, g, 70, 2600, seed);
    const ws = g.querySelectorAll(".bd");
    k.frame((t) => ws.forEach((w, i) => w.setAttribute("transform", `translate(0,${3 * Math.sin(t * 9 + i)}) scale(1,${0.7 + 0.3 * Math.sin(t * 9 + i)})`)));
  }
  function dusk(k, cols, t, dur = 2.5) {   // céu muda (crepúsculo/noite) por fusão
    const id = k.s.id + "-dusk";
    const r = k.svg(k.back, `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${cols[0]}"/><stop offset="1" stop-color="${cols[1]}"/></linearGradient></defs><rect x="-300" y="-300" width="2520" height="1500" fill="url(#${id})" opacity="0"/>`);
    const rect = r.nextElementSibling || r;
    k.back.insertBefore(rect, k.back.children[2] || null);
    k.tl.fromTo(rect, { opacity: 0 }, { opacity: 1, duration: dur, ease: "power1.inOut" }, t);
    return rect;
  }
  function rain(k, layer, n, seed, color = "#cfe3ff") {
    const Rn = k.rng(seed); let s = "";
    for (let i = 0; i < n; i++) s += `<path d="M${(Rn() * 2200 - 140).toFixed(0)},${(Rn() * 1100).toFixed(0)} l-14,40" stroke="${color}" stroke-width="3" stroke-linecap="round" opacity="${(0.4 + Rn() * 0.5).toFixed(2)}"/>`;
    const g = k.svg(layer, `<g opacity="0">${s}</g>`);
    k.frame((t) => { const y = ((t - k.t0) * 1500) % 1100; g.setAttribute("transform", `translate(${-y * 0.35},${y - 1100})`); });
    const g2 = k.svg(layer, `<g opacity="0">${s}</g>`);
    k.frame((t) => { const y = ((t - k.t0) * 1500) % 1100; g2.setAttribute("transform", `translate(${-y * 0.35},${y})`); });
    return [g, g2];
  }
  function bolt(k, x, y0, y1, seed) {
    const Rn = k.rng(seed); let p = [[x, y0]], cx = x;
    for (let yy = y0 + 60; yy < y1; yy += 50 + Rn() * 40) { cx += (Rn() - 0.5) * 90; p.push([cx, yy]); }
    p.push([cx + 20, y1]);
    return k.svg(k.back, `<g opacity="0"><path d="M${p.map((q) => q.join(",")).join(" L")}" stroke="#fff7c2" stroke-width="16" fill="none" opacity="0.35" stroke-linejoin="round"/><path d="M${p.map((q) => q.join(",")).join(" L")}" stroke="#fffbe6" stroke-width="6" fill="none" stroke-linejoin="round"/></g>`);
  }

  // ── macieira: a maçã cai na cabeça (Newton), lâmpada da ideia, vento, pôr do sol ──────────────────────
  R.macieira = (k) => {
    k.sky(["#79bdea", "#d8efff"], "#6aa84a", 700);
    skyRect(k, k.s.id + "-sky", "#79bdea", "#d8efff", 760);
    k.svg(k.back, D.sun(1330, 190, 52));
    const c1 = k.svg(k.back, `<g>${D.cloud(300, 210, 1.1, "#fff", 2)}</g>`); drift(k, c1, 14, 2400, 200);
    const c2 = k.svg(k.back, `<g>${D.cloud(900, 130, 0.8, "#fff", 4)}</g>`); drift(k, c2, 9, 2400, 1100);
    birds(k, 250, 600);
    k.svg(k.back, D.hills(760, 170, 1920, "#a9d38a", 11, 6) + D.hills(800, 90, 1920, "#8cc46c", 12, 5));
    k.svg(k.mid, D.ground(800, "#6aa84a", false) + `<path d="M-100,860 Q600,820 1300,870 T2100,850 L2100,1200 L-100,1200Z" fill="#5f9c42" opacity="0.6"/>`);
    k.svg(k.mid, D.pine(250, 800, 0.9, "#3f7a46") + D.pine(1700, 810, 1.1, "#3f7a46"));
    // árvore principal (copa num grupo para balançar)
    const TX = 1080, TY = 850, TS = 1.7;
    k.svg(k.mid, `<ellipse cx="${TX}" cy="${TY + 6}" rx="210" ry="26" fill="#000" opacity="0.15"/>`);
    const sway = k.svg(k.mid, `<g><g>${D.tree(TX, TY, TS, { seed: 17, leaf: "#4c9a45" })}</g></g>`), trunk = sway.firstElementChild;
    const appleAt = [[1150, 470], [1210, 380], [1020, 340], [1120, 300], [960, 420], [1240, 470]];
    k.svg(trunk, appleAt.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="15" fill="#d8392b" ${ink(3)}/><path d="M${x},${y - 14} q3,-9 8,-11" ${ink(3)} fill="none"/>`).join(""));
    k.frame((t) => sway.setAttribute("transform", `rotate(${0.5 * Math.sin(t * 1.3)} ${TX} ${TY})`));
    // a maçã que cai: pendurada sobre o ponto "sob"
    const sob = k.spot("sob"), head = k.head("sob");
    const apple = k.svg(k.mid, `<g><circle cx="0" cy="0" r="17" fill="#e0402f" ${ink(3)}/><path d="M0,-16 q3,-10 9,-12" ${ink(3)} fill="none"/><path d="M4,-18 q12,-8 18,0 q-10,6 -18,0Z" fill="#5aa64a" ${ink(2)}/><circle cx="-6" cy="-5" r="4" fill="#fff" opacity="0.5"/></g>`);
    const hang = [sob[0] + 6, head[1] - 190];
    k.tl.set(apple, { x: hang[0], y: hang[1] }, 0);
    k.on("cair", (t) => {
      k.tl.to(apple, { rotation: 18, duration: 0.08, yoyo: true, repeat: 3, ease: "sine.inOut", transformOrigin: "50% 0%" }, t - 0.2);
      k.tl.to(apple, { y: head[1] - 14, duration: 0.55, ease: "power2.in" }, t + 0.15);
      k.tl.to(apple, { x: hang[0] + 70, y: head[1] - 80, rotation: 120, duration: 0.28, ease: "power1.out" }, t + 0.7);
      k.tl.to(apple, { x: hang[0] + 170, y: sob[1] - 14, rotation: 300, duration: 0.6, ease: "bounce.out" }, t + 0.98);
      const bang = k.svg(k.front, `<g opacity="0">${D.rays(head[0], head[1] - 10, 30, 62, 8, "#ffd23d", 6)}</g>`);
      k.tl.fromTo(bang, { opacity: 0, scale: 0.4, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1.1, duration: 0.12 }, t + 0.7);
      k.tl.to(bang, { opacity: 0, duration: 0.35 }, t + 0.95);
      k.shake(t + 0.7, 5, 0.3);
    });
    k.on("balancar", (t) => {
      k.tl.to(trunk, { rotation: 3, transformOrigin: "50% 100%", duration: 0.25, yoyo: true, repeat: 5, ease: "sine.inOut" }, t);
      const Rn = k.rng(31);
      for (let i = 0; i < 7; i++) {
        const lx = 900 + Rn() * 380, ly = 330 + Rn() * 200;
        const lf = k.svg(k.mid, `<ellipse cx="0" cy="0" rx="11" ry="6" fill="#6db35a" ${ink(2)} opacity="0"/>`);
        k.tl.set(lf, { x: lx, y: ly }, 0);
        k.tl.to(lf, { opacity: 1, duration: 0.1 }, t + i * 0.12);
        k.tl.to(lf, { y: 830 + Rn() * 60, x: lx + 80 + Rn() * 120, rotation: 300, duration: 2.2, ease: "sine.in" }, t + i * 0.12);
      }
    });
    k.on("ideia", (t) => {
      const h = k.head("sob");
      const b = k.svg(k.front, D.bulb(h[0], h[1] - 70, 1));
      k.pop(b, t);
      k.tl.fromTo(b.querySelector(".glow"), { opacity: 0.1 }, { opacity: 0.55, duration: 0.3, yoyo: true, repeat: 5, ease: "sine.inOut" }, t + 0.4);
      k.hide(b, Math.min(k.t1 - 0.3, t + 2.6));
    });
    k.on("por-do-sol", (t) => dusk(k, ["#3b3a7a", "#ff9a52"], t, 3));
    k.svg(k.front, D.tuft(560, 1080, 1.4) + D.tuft(640, 1085, 1) + D.tuft(1360, 1082, 1.3) + D.bush(420, 1090, 1.5, "#4a8b40", 9) + D.bush(1500, 1100, 1.3, "#4a8b40", 12));
  };

  // ── sistema solar: Sol, 8 planetas em órbita com perspectiva; destaque, cometa, gravidade ─────────────
  R["sistema-solar"] = (k) => {
    k.sky(["#05060f", "#0b0d22"], "#3a3440", 1080);
    k.svg(k.back, `<rect x="-300" y="-300" width="2520" height="1700" fill="#070818"/><defs><radialGradient id="${k.s.id}-neb"><stop offset="0" stop-color="#5a3a9a" stop-opacity="0.55"/><stop offset="1" stop-color="#070818" stop-opacity="0"/></radialGradient></defs><ellipse cx="1300" cy="300" rx="800" ry="380" fill="url(#${k.s.id}-neb)"/><ellipse cx="400" cy="700" rx="600" ry="300" fill="url(#${k.s.id}-neb)" opacity="0.6"/>`);
    const stars = k.svg(k.back, `<g>${D.stars(260, 77, -200, -200, 2300, 1500)}</g>`);
    const tw = stars.querySelectorAll("circle");
    k.frame((t) => tw.forEach((c, i) => { if (i % 5 === 0) c.setAttribute("opacity", (0.35 + 0.35 * (1 + Math.sin(t * 2.3 + i))).toFixed(2)); }));
    const C = [1060, 470], TILT = 0.34;
    const P = [["Mercúrio", 120, 9, "#b9aea2", 4.1], ["Vênus", 165, 14, "#e8c27a", 1.6], ["Terra", 215, 15, "#3d86d8", 1.0], ["Marte", 262, 11, "#d0623b", 0.53],
               ["Júpiter", 345, 34, "#d9a877", 0.084], ["Saturno", 430, 28, "#e6cf92", 0.034], ["Urano", 505, 20, "#8fd8e0", 0.012], ["Netuno", 570, 19, "#4a6fe0", 0.006]];
    const orbits = k.svg(k.mid, `<g opacity="0.35">${P.map((p) => `<ellipse cx="${C[0]}" cy="${C[1]}" rx="${p[1] * 1.35}" ry="${p[1] * 1.35 * TILT}" fill="none" stroke="#9fb4ff" stroke-width="2" stroke-dasharray="4 8"/>`).join("")}</g>`);
    const behind = k.svg(k.mid, "<g></g>");
    const sun = k.svg(k.mid, `<g><circle cx="${C[0]}" cy="${C[1]}" r="190" fill="#ffb020" opacity="0.12"/><circle cx="${C[0]}" cy="${C[1]}" r="120" fill="#ffc23d" opacity="0.25"/><circle cx="${C[0]}" cy="${C[1]}" r="78" fill="#ffcf4a" ${ink(3)}/><circle cx="${C[0] - 22}" cy="${C[1] - 24}" r="26" fill="#fff3b0" opacity="0.6"/></g>`);
    const front = k.svg(k.mid, "<g></g>");
    const pl = P.map((p, i) => {
      const ring = p[0] === "Saturno" ? `<ellipse cx="0" cy="0" rx="${p[2] * 2}" ry="${p[2] * 0.6}" fill="none" stroke="#cdb57e" stroke-width="6"/>` : "";
      const n = k.svg(front, `<g>${ring}<circle cx="0" cy="0" r="${p[2]}" fill="${p[3]}" ${ink(2.5)}/><path d="M${-p[2] * 0.2},${-p[2]} A${p[2]},${p[2]} 0 0 1 ${p[2]},0 A${p[2] * 0.7},${p[2] * 0.85} 0 0 0 ${-p[2] * 0.2},${-p[2]}Z" fill="#fff" opacity="0.25"/><path d="M${-p[2]},0 A${p[2]},${p[2]} 0 0 0 ${p[2]},0 A${p[2]},${p[2] * 0.6} 0 0 1 ${-p[2]},0Z" fill="#000" opacity="0.25"/></g>`);
      return { p, n, ph: i * 1.7 };
    });
    // velocidade: base + aceleração em "orbitar"
    const boosts = k.events.filter((e) => e.do === "orbitar").map((e) => e.t);
    const angle = (t, sp, ph) => {
      let a = ph + (t - k.t0) * sp * 0.9;
      boosts.forEach((b) => { if (t > b) a += sp * 4 * Math.min(t - b, 2.5) - (t - b > 2.5 ? 0 : 0); });
      return a;
    };
    k.frame((t) => pl.forEach(({ p, n, ph }) => {
      const a = angle(t, Math.min(1.6, 0.25 + p[4] * 0.6), ph), x = C[0] + Math.cos(a) * p[1] * 1.35, y = C[1] + Math.sin(a) * p[1] * 1.35 * TILT;
      const sc = 0.82 + 0.18 * Math.sin(a);
      n.setAttribute("transform", `translate(${x.toFixed(1)},${y.toFixed(1)}) scale(${sc.toFixed(3)})`);
      const par = Math.sin(a) < 0 ? behind : front;
      if (n.parentNode !== par) par.appendChild(n);
    }));
    k.frame((t) => sun.setAttribute("transform", `translate(${C[0]},${C[1]}) scale(${1 + 0.025 * Math.sin(t * 2.2)}) translate(${-C[0]},${-C[1]})`));
    k.on("destacar", (t, e) => {
      const name = (e.text || "Terra").toLowerCase();
      const it = pl.find((q) => q.p[0].toLowerCase().startsWith(name.slice(0, 4))) || pl[2];
      const mark = k.svg(k.mid, `<g opacity="0"><circle cx="0" cy="0" r="${it.p[2] + 22}" fill="none" stroke="#ffd23d" stroke-width="5" stroke-dasharray="10 8"/><path d="M${it.p[2] + 22},${-it.p[2] - 22} l46,-46 h120" fill="none" stroke="#ffd23d" stroke-width="4"/>${D.text(it.p[2] + 130, -it.p[2] - 80, 54, it.p[0], { fill: "#fff", extra: 'stroke="#05060f" stroke-width="8"' })}</g>`);
      k.frame((tt) => { const m = it.n.getAttribute("transform"); if (m) mark.setAttribute("transform", m.replace(/scale\([^)]*\)/, "")); });
      k.tl.fromTo(mark, { opacity: 0 }, { opacity: 1, duration: 0.3 }, t);
      k.tl.to(mark, { opacity: 0, duration: 0.4 }, Math.min(k.t1 - 0.4, t + 3));
    });
    k.on("gravidade", (t) => {
      k.tl.to(orbits, { opacity: 1, duration: 0.6, ease: "power2.out" }, t);
      k.tl.to(orbits, { opacity: 0.35, duration: 1, ease: "power2.inOut" }, t + 2.2);
      const rings = k.svg(k.mid, `<g>${[0, 1, 2].map((i) => `<circle class="gw" cx="${C[0]}" cy="${C[1]}" r="80" fill="none" stroke="#ffd98a" stroke-width="4" opacity="0"/>`).join("")}</g>`);
      rings.querySelectorAll(".gw").forEach((c, i) => {
        k.tl.fromTo(c, { attr: { r: 80 }, opacity: 0.8 }, { attr: { r: 700 }, opacity: 0, duration: 1.6, ease: "power1.out", immediateRender: false }, t + i * 0.45);
      });
    });
    k.on("cometa", (t) => {
      const cm = k.svg(k.back, `<g><path d="M0,0 L-260,-70 L-250,-40 Z" fill="#cfe9ff" opacity="0.5"/><circle cx="0" cy="0" r="12" fill="#fff" ${ink(2)}/></g>`);
      k.tl.fromTo(cm, { x: 2100, y: 80, rotation: 15 }, { x: -200, y: 520, duration: 2.4, ease: "none" }, t - 0.6);
    });
    // chão: pedra da lua onde o boneco fica
    k.svg(k.mid, `<path d="M-200,1040 Q300,950 820,985 T1500,1000 Q1800,960 2120,1010 L2120,1200 L-200,1200Z" fill="#5d5864" ${ink(4)}/><ellipse cx="420" cy="1050" rx="60" ry="14" fill="#47434e"/><ellipse cx="1050" cy="1040" rx="40" ry="10" fill="#47434e"/><ellipse cx="1500" cy="1060" rx="70" ry="16" fill="#47434e"/>`);
  };

  // ── planeta Terra: globo girando, noite com cidades, satélite, aquecimento ──────────────────────────
  R["planeta-terra"] = (k) => {
    k.sky(["#04050d", "#0a0c1e"], "#5d5864", 1080);
    k.svg(k.back, `<rect x="-300" y="-300" width="2520" height="1700" fill="#060716"/>` + D.stars(220, 91, -200, -200, 2300, 1500));
    const C = [1150, 470], RR = 300, id = k.s.id;
    k.svg(k.mid, `<defs><clipPath id="${id}-gc"><circle cx="${C[0]}" cy="${C[1]}" r="${RR}"/></clipPath><radialGradient id="${id}-oc" cx="0.38" cy="0.35"><stop offset="0" stop-color="#5fb2ff"/><stop offset="1" stop-color="#1b4e9e"/></radialGradient><linearGradient id="${id}-nt" x1="0" x2="1"><stop offset="0.45" stop-color="#020414" stop-opacity="0"/><stop offset="0.6" stop-color="#020414" stop-opacity="0.85"/></linearGradient></defs>` +
      `<circle cx="${C[0]}" cy="${C[1]}" r="${RR + 26}" fill="#7cc4ff" opacity="0.18"/><circle cx="${C[0]}" cy="${C[1]}" r="${RR}" fill="url(#${id}-oc)"/>`);
    const lands = k.svg(k.mid, `<g clip-path="url(#${id}-gc)"><g class="ld"></g></g>`).querySelector(".ld");
    const Rn = k.rng(5), conts = [];
    for (let i = 0; i < 7; i++) conts.push([i * 260 + Rn() * 80, C[1] - 220 + Rn() * 380, 70 + Rn() * 90]);
    const cs = conts.map(([x, y, r], i) => `<path d="${D.blob(x, y, r, 10, 40 + i, 0.32)}" fill="#5cae57" ${ink(3)}/><path d="${D.blob(x + r * 0.2, y - r * 0.1, r * 0.4, 7, 60 + i, 0.3)}" fill="#c9b678" opacity="0.7"/>`).join("");
    lands.innerHTML = `<g>${cs}</g><g transform="translate(1820,0)">${cs}</g>`;
    const ice = k.svg(k.mid, `<g clip-path="url(#${id}-gc)"><ellipse cx="${C[0]}" cy="${C[1] - RR}" rx="230" ry="60" fill="#f2f7ff"/><ellipse cx="${C[0]}" cy="${C[1] + RR}" rx="250" ry="66" fill="#f2f7ff"/></g>`);
    const clouds = k.svg(k.mid, `<g clip-path="url(#${id}-gc)"><g class="cl">${[0, 1, 2, 3, 4, 5].map((i) => `<path d="${D.blob(i * 330, C[1] - 160 + (i % 3) * 140, 60, 8, 90 + i, 0.4)}" fill="#fff" opacity="0.55"/>`).join("")}</g></g>`).querySelector(".cl");
    const spinB = k.events.filter((e) => e.do === "girar").map((e) => e.t);
    const off = (t) => { let x = (t - k.t0) * 38; spinB.forEach((b) => { if (t > b) x += Math.min(t - b, 3) * 260; }); return x; };
    k.frame((t) => { const x = off(t) % 1820; lands.setAttribute("transform", `translate(${C[0] - RR - 600 - x},0)`); clouds.setAttribute("transform", `translate(${C[0] - RR - 600 - ((x * 1.3) % 1980)},0)`); });
    k.svg(k.mid, `<circle cx="${C[0]}" cy="${C[1]}" r="${RR}" fill="none" ${ink(5)}/><path d="M${C[0] - RR * 0.7},${C[1] - RR * 0.45} A${RR * 0.9},${RR * 0.9} 0 0 1 ${C[0] - RR * 0.1},${C[1] - RR * 0.85}" stroke="#fff" stroke-width="10" opacity="0.35" fill="none" stroke-linecap="round"/>`);
    k.on("noite", (t) => {
      const n = k.svg(k.mid, `<g opacity="0"><circle cx="${C[0]}" cy="${C[1]}" r="${RR}" fill="url(#${id}-nt)"/>${Array.from({ length: 40 }, (_, i) => { const r2 = k.rng(200 + i); const a = r2() * Math.PI - Math.PI / 2, d = r2() * RR * 0.9; return `<circle cx="${C[0] + RR * 0.35 + Math.cos(a) * d * 0.6}" cy="${C[1] + Math.sin(a) * d}" r="${2 + r2() * 3}" fill="#ffd77a"/>`; }).join("")}</g>`);
      k.tl.fromTo(n, { opacity: 0 }, { opacity: 1, duration: 1.4, ease: "power1.inOut" }, t);
    });
    k.on("satelite", (t) => {
      const s = k.svg(k.mid, `<g><rect x="-34" y="-8" width="24" height="16" fill="#3b6fd0" ${ink(2)}/><rect x="10" y="-8" width="24" height="16" fill="#3b6fd0" ${ink(2)}/><rect x="-10" y="-12" width="20" height="24" fill="#c9ccd6" ${ink(2)}/><circle class="led" cx="0" cy="-16" r="5" fill="#ff5a4a"/></g>`);
      k.frame((tt) => { const a = (tt - t) * 1.2 - 2.4; const x = C[0] + Math.cos(a) * 470, y = C[1] + Math.sin(a) * 150; s.setAttribute("transform", `translate(${x},${y})`); s.style.opacity = tt < t - 0.2 ? 0 : 1; s.parentNode.appendChild(s); });
    });
    k.on("aquecer", (t) => {
      const h = k.svg(k.mid, `<circle cx="${C[0]}" cy="${C[1]}" r="${RR}" fill="#ff5a2a" opacity="0" style="mix-blend-mode:multiply"/>`);
      k.tl.to(h, { opacity: 0.55, duration: 2, ease: "power1.inOut" }, t);
      k.tl.to(ice, { opacity: 0.15, duration: 2.4, ease: "power1.in" }, t);
      const th = k.svg(k.front, `<g opacity="0"><rect x="1530" y="250" width="44" height="320" rx="22" fill="#fff" ${ink(4)}/><circle cx="1552" cy="600" r="46" fill="#e8402f" ${ink(4)}/><rect class="mer" x="1540" y="560" width="24" height="10" fill="#e8402f"/></g>`);
      k.tl.to(th, { opacity: 1, duration: 0.3 }, t);
      k.tl.fromTo(th.querySelector(".mer"), { attr: { y: 560, height: 10 } }, { attr: { y: 290, height: 280 }, duration: 2, ease: "power2.inOut" }, t + 0.2);
    });
    k.svg(k.mid, `<path d="M-200,1040 Q300,950 820,985 T1500,1000 Q1800,960 2120,1010 L2120,1200 L-200,1200Z" fill="#6d6874" ${ink(4)}/><ellipse cx="520" cy="1050" rx="60" ry="14" fill="#57525e"/><ellipse cx="1350" cy="1050" rx="50" ry="12" fill="#57525e"/>`);
  };

  // ── vulcão: fumaça, erupção (lava, pedras, tremor), rios de lava; vila na frente ───────────────────────
  R.vulcao = (k) => {
    k.sky(["#6f86a8", "#f2c9a0"], "#7c6a55", 800);
    const sky = skyRect(k, k.s.id + "-sky", "#6f86a8", "#f2c9a0", 820);
    const V0 = [1100, 250];
    k.svg(k.back, D.hills(800, 140, 1920, "#9a8d84", 21, 6));
    k.svg(k.mid, `<path d="M520,830 L${V0[0] - 90},${V0[1]} Q${V0[0]},${V0[1] - 18} ${V0[0] + 90},${V0[1]} L1720,830 Z" fill="#6c5a51" ${ink(4)}/><path d="M${V0[0] - 90},${V0[1]} Q${V0[0]},${V0[1] + 30} ${V0[0] + 90},${V0[1]}" fill="#3b2a26" ${ink(3)}/><path d="M760,700 L900,520 L960,560 L1000,470" fill="none" stroke="#5a4a43" stroke-width="6" opacity="0.6"/><path d="M1400,720 L1300,560 L1250,580" fill="none" stroke="#5a4a43" stroke-width="6" opacity="0.6"/>`);
    const lava = k.svg(k.mid, `<g opacity="0"><path d="M${V0[0] - 30},${V0[1] + 6} Q1010,420 960,560 T860,820" fill="none" stroke="#ff7a1a" stroke-width="22" stroke-linecap="round"/><path d="M${V0[0] + 30},${V0[1] + 6} Q1190,420 1270,580 T1380,830" fill="none" stroke="#ff7a1a" stroke-width="18" stroke-linecap="round"/><path d="M${V0[0] - 30},${V0[1] + 6} Q1010,420 960,560 T860,820" fill="none" stroke="#ffd04a" stroke-width="7" stroke-linecap="round"/></g>`);
    k.svg(k.mid, D.ground(830, "#7c6a55"));
    // vila (casas) na frente/meio
    const house = (x, y, s, c) => `<rect x="${x - 50 * s}" y="${y - 70 * s}" width="${100 * s}" height="${70 * s}" fill="${c}" ${ink(3)}/><path d="M${x - 62 * s},${y - 66 * s} L${x},${y - 120 * s} L${x + 62 * s},${y - 66 * s} Z" fill="#a4473a" ${ink(3)}/><rect x="${x - 12 * s}" y="${y - 38 * s}" width="${24 * s}" height="${38 * s}" fill="#5b3d2b" ${ink(2)}/>`;
    k.svg(k.mid, house(560, 900, 1, "#e9d9b8") + house(760, 880, 0.8, "#e6cfa6") + house(1350, 900, 0.9, "#ead7b0") + house(1560, 920, 1.1, "#e2cda4") + D.tree(1700, 930, 0.6, { seed: 4, leaf: "#5e8f48" }));
    const plume = k.svg(k.mid, `<g opacity="0">${D.smoke(V0[0], V0[1] - 90, 1.3, "#8b8580", 71)}${D.smoke(V0[0] + 40, V0[1] - 220, 1.8, "#77716d", 81)}${D.smoke(V0[0] - 30, V0[1] - 360, 2.2, "#69635f", 91)}</g>`);
    const idle = k.svg(k.mid, `<g>${D.smoke(V0[0], V0[1] - 50, 0.6, "#b8b2ac", 33)}</g>`);
    k.frame((t) => idle.setAttribute("transform", `translate(0,${-((t * 12) % 30)})`));
    const startPlume = (t) => { k.tl.fromTo(plume, { opacity: 0, scale: 0.4, transformOrigin: "50% 100%" }, { opacity: 1, scale: 1, duration: 2.2, ease: "power2.out" }, t); };
    k.on("fumaca", (t) => startPlume(t));
    k.on("erupcao", (t) => {
      if (!k.has("fumaca")) startPlume(t - 0.2);
      k.flash(t, "#ff9a3a", 0.8, 0.5);
      k.shake(t, 16, 1.6);
      const glow = k.svg(k.back, `<circle cx="${V0[0]}" cy="${V0[1]}" r="420" fill="#ff7a1a" opacity="0"/>`);
      k.tl.to(glow, { opacity: 0.35, duration: 0.3 }, t);
      k.tl.to(sky, { opacity: 0.5, duration: 1 }, t);
      const Rn = k.rng(13);
      for (let i = 0; i < 14; i++) {
        const r = k.svg(k.mid, `<circle cx="0" cy="0" r="${6 + Rn() * 10}" fill="${i % 3 ? "#ff8a2a" : "#3a2a26"}" ${ink(2)} opacity="0"/>`);
        const dx = (Rn() - 0.5) * 900, hgt = 260 + Rn() * 300, d = 1.3 + Rn() * 0.6, t1 = t + i * 0.07;
        k.tl.set(r, { x: V0[0], y: V0[1], opacity: 1 }, t1);
        k.tl.to(r, { x: V0[0] + dx, duration: d, ease: "none" }, t1);
        k.tl.to(r, { y: V0[1] - hgt, duration: d * 0.45, ease: "power2.out" }, t1);
        k.tl.to(r, { y: 840, duration: d * 0.55, ease: "power2.in" }, t1 + d * 0.45);
        k.tl.to(r, { opacity: 0, duration: 0.2 }, t1 + d);
      }
      const fount = k.svg(k.mid, `<g opacity="0"><path d="M${V0[0] - 40},${V0[1]} Q${V0[0]},${V0[1] - 260} ${V0[0] + 40},${V0[1]} Z" fill="#ffb02a" ${ink(3)}/></g>`), fin = fount.firstElementChild;
      k.tl.fromTo(fount, { opacity: 0, scaleY: 0, transformOrigin: "50% 100%" }, { opacity: 1, scaleY: 1, duration: 0.4, ease: "back.out(2)" }, t);
      k.frame((tt) => { if (tt > t) fin.setAttribute("transform", `translate(${V0[0]},${V0[1]}) scale(${1 + 0.08 * Math.sin(tt * 17)},${1 + 0.15 * Math.sin(tt * 11)}) translate(${-V0[0]},${-V0[1]})`); });
    });
    k.on("lava", (t) => {
      k.tl.set(lava, { opacity: 1 }, t);
      lava.querySelectorAll("path").forEach((p) => k.draw(p, t, 2.6, "power1.in"));
    });
    k.svg(k.front, D.tuft(540, 1082, 1.2, "#6a7a3e") + D.tuft(1380, 1080, 1.4, "#6a7a3e") + `<path d="M380,1080 Q420,1010 520,1030 Q600,1000 640,1080 Z" fill="#5d4c40" ${ink(3)}/>`);
  };

  // ── fundo do mar: raios de luz, algas, cardume, tubarão, baú do tesouro ─────────────────────────────────
  R["fundo-mar"] = (k) => {
    k.sky(["#0b5b8c", "#0a3a63"], "#d8c08a", 960);
    const id = k.s.id;
    k.svg(k.back, `<defs><linearGradient id="${id}-w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b8ac0"/><stop offset="1" stop-color="#08385f"/></linearGradient></defs><rect x="-300" y="-300" width="2520" height="1700" fill="url(#${id}-w)"/>`);
    const rays = k.svg(k.back, `<g opacity="0.22">${[0, 1, 2, 3, 4].map((i) => `<path d="M${400 + i * 300},-50 L${300 + i * 300},1000 L${420 + i * 300},1000 L${470 + i * 300},-50Z" fill="#dff6ff"/>`).join("")}</g>`);
    k.frame((t) => rays.setAttribute("opacity", (0.16 + 0.07 * Math.sin(t * 0.9)).toFixed(3)));
    k.svg(k.back, `<path d="M-200,880 Q300,820 700,860 T1500,840 T2120,860 L2120,1200 L-200,1200Z" fill="#2a5f7a" opacity="0.6"/>`);
    const shark = k.svg(k.back, `<g opacity="0"><path d="M0,0 Q120,-50 260,-10 L320,-40 L300,0 L320,40 L260,10 Q120,40 0,0Z M110,-30 L150,-80 L170,-25Z" fill="#1d4660"/></g>`);
    k.svg(k.mid, `<path d="M-200,960 Q400,920 900,950 T2120,940 L2120,1200 L-200,1200Z" fill="#d8c08a" ${ink(4)}/>` +
      [[560, 960], [1500, 950], [1380, 970]].map(([x, y]) => `<ellipse cx="${x}" cy="${y + 8}" rx="40" ry="12" fill="#c2a872"/>`).join(""));
    const weeds = [];
    [[480, 970, 1.2], [610, 965, 0.9], [1330, 955, 1.1], [1440, 960, 1.4], [1600, 960, 1]].forEach(([x, y, s], i) => {
      const w = k.svg(k.mid, `<path d="M${x},${y} q-20,-60 0,-120 q20,-60 0,-130" fill="none" stroke="#3f9a5a" stroke-width="${14 * s}" stroke-linecap="round"/>`);
      weeds.push([w, x, y, i]);
    });
    k.frame((t) => weeds.forEach(([w, x, y, i]) => w.setAttribute("transform", `rotate(${6 * Math.sin(t * 1.4 + i)} ${x} ${y})`)));
    // corais
    k.svg(k.mid, `<path d="M1180,955 q-30,-80 -10,-130 M1180,955 q20,-90 60,-110 M1180,955 q-60,-50 -90,-60" stroke="#ff7f6a" stroke-width="16" stroke-linecap="round" fill="none"/><circle cx="1260" cy="940" r="26" fill="#f6b94a" ${ink(3)}/>`);
    // baú
    const chest = k.svg(k.mid, `<g><rect x="860" y="900" width="150" height="70" fill="#8a5a2e" ${ink(4)}/><rect x="925" y="915" width="20" height="26" fill="#e3b44a" ${ink(2)}/></g>`);
    const lid = k.svg(k.mid, `<path d="M860,900 Q935,840 1010,900 Z" fill="#9b6a36" ${ink(4)}/>`);
    // peixinhos de fundo (sempre)
    const fishSvg = (c) => `<path d="M0,0 q22,-16 44,0 q-22,16 -44,0Z M44,0 l14,-10 v20Z" fill="${c}" ${ink(2)}/><circle cx="12" cy="-2" r="2.5" fill="#111"/>`;
    const amb = k.svg(k.mid, `<g>${[0, 1, 2].map((i) => `<g transform="translate(${i * 70},${i * 30})">${fishSvg("#ffcf4a")}</g>`).join("")}</g>`);
    k.frame((t) => { const x = 2100 - (((t - k.t0) * 90) % 2500); amb.setAttribute("transform", `translate(${x},${380 + 20 * Math.sin(t)}) scale(-1,1)`); });
    k.on("peixes", (t) => {
      const sc = k.svg(k.mid, `<g>${Array.from({ length: 18 }, (_, i) => { const r = k.rng(300 + i); return `<g transform="translate(${r() * 360},${r() * 180})">${fishSvg(i % 2 ? "#7fd0ff" : "#b8e8ff")}</g>`; }).join("")}</g>`);
      k.tl.fromTo(sc, { x: -500, y: 500 }, { x: 2200, y: 420, duration: 4, ease: "none" }, t - 0.6);
    });
    k.on("tubarao", (t) => {
      k.tl.set(shark, { opacity: 0.85 }, t - 0.8);
      k.tl.fromTo(shark, { x: 2100, y: 300, scaleX: -1 }, { x: -500, y: 340, scaleX: -1, duration: 4.2, ease: "none" }, t - 0.8);
    });
    k.on("tesouro", (t) => {
      k.tl.to(lid, { rotation: -32, transformOrigin: "0% 100%", duration: 0.45, ease: "back.out(2)" }, t);
      const g = k.svg(k.mid, `<g opacity="0"><circle cx="935" cy="890" r="110" fill="#ffe27a" opacity="0.5"/>${D.rays(935, 880, 60, 130, 10, "#ffe27a", 7)}</g>`);
      k.mid.insertBefore(g, chest);
      k.tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: 0.4 }, t + 0.1);
      k.frame((tt) => { if (tt > t) g.setAttribute("transform", `rotate(${(tt - t) * 20} 935 880)`); });
    });
    const bub = (x0, seed) => { const g = k.svg(k.mid, `<g>${Array.from({ length: 8 }, (_, i) => `<circle cx="${x0 + (i % 2) * 10}" cy="0" r="${5 + (i % 3) * 3}" fill="none" stroke="#e8fbff" stroke-width="3"/>`).join("")}</g>`); return g; };
    const b1 = bub(620, 1);
    k.frame((t) => b1.querySelectorAll("circle").forEach((c, i) => { const y = 940 - (((t - k.t0) * 120 + i * 120) % 950); c.setAttribute("cy", y); c.setAttribute("cx", 620 + 12 * Math.sin(y / 40 + i)); }));
    k.on("bolhas", (t) => {
      const g = bub(1250, 2);
      k.frame((tt) => g.querySelectorAll("circle").forEach((c, i) => { const y = 930 - (tt - t) * 380 - i * 50 + (tt < t ? 2000 : 0); c.setAttribute("cy", y); c.setAttribute("cx", 1250 + 14 * Math.sin(y / 30 + i)); }));
    });
    k.svg(k.front, `<path d="M1480,1080 q-10,-90 20,-160 q30,-60 10,-110" fill="none" stroke="#2f7a46" stroke-width="22" stroke-linecap="round"/><path d="M520,1080 q-30,-70 0,-130" fill="none" stroke="#2f7a46" stroke-width="18" stroke-linecap="round"/>`);
  };

  // ── acampamento à noite: fogueira viva, estrela cadente, olhos na mata ─────────────────────────────────
  R.acampamento = (k) => {
    k.sky(["#0b1030", "#2a2f5a"], "#22301f", 780);
    skyRect(k, k.s.id + "-sky", "#0b1030", "#2d3463", 800);
    const st = k.svg(k.back, `<g>${D.stars(200, 17, -200, -100, 2300, 700)}</g>`).querySelectorAll("circle");
    k.frame((t) => st.forEach((c, i) => { if (i % 4 === 0) c.setAttribute("opacity", (0.3 + 0.35 * (1 + Math.sin(t * 3 + i))).toFixed(2)); }));
    k.svg(k.back, `<circle cx="1420" cy="190" r="70" fill="#f4f0d8" ${ink(3)}/><circle cx="1446" cy="176" r="62" fill="#2a2f5a" opacity="0.15"/><circle cx="1400" cy="210" r="10" fill="#d8d2b8"/>`);
    k.svg(k.back, D.hills(800, 160, 1920, "#1a2340", 23, 5));
    k.svg(k.mid, D.ground(800, "#22301f") + [180, 330, 1540, 1700, 1830].map((x, i) => D.pine(x, 820, 1.8 + (i % 2) * 0.4, "#13241a")).join(""));
    // barraca
    k.svg(k.mid, `<path d="M1180,900 L1330,690 L1480,900 Z" fill="#c8693a" ${ink(4)}/><path d="M1330,690 L1300,900 L1360,900 Z" fill="#7a3a1e" ${ink(3)}/>`);
    const eyes = k.svg(k.mid, `<g opacity="0"><ellipse cx="1650" cy="740" rx="9" ry="5" fill="#ffe86a"/><ellipse cx="1680" cy="740" rx="9" ry="5" fill="#ffe86a"/></g>`);
    // fogueira
    const F = [960, 930];
    k.svg(k.mid, `<path d="M${F[0] - 70},${F[1] + 10} L${F[0] + 70},${F[1] - 10} M${F[0] - 70},${F[1] - 10} L${F[0] + 70},${F[1] + 10}" stroke="#6b4228" stroke-width="18" stroke-linecap="round"/>` +
      [[-80, 14], [-40, 22], [0, 24], [40, 22], [80, 14]].map(([dx, r]) => `<ellipse cx="${F[0] + dx}" cy="${F[1] + 16}" rx="${r}" ry="12" fill="#6c6870" ${ink(2)}/>`).join(""));
    const glow = k.svg(k.back, `<circle cx="${F[0]}" cy="${F[1] - 40}" r="420" fill="#ff9a3a" opacity="0.18"/>`);
    const fire = k.svg(k.mid, `<g><path class="f1" fill="#ff7a1a" ${ink(3)}/><path class="f2" fill="#ffd04a"/></g>`);
    const fp = (t, s, w) => { const a = Math.sin(t * 9) * 8, b = Math.sin(t * 13 + 1) * 10; return `M${F[0] - w},${F[1]} Q${F[0] - w - 10},${F[1] - 60 * s} ${F[0] - 14 + a},${F[1] - 110 * s} Q${F[0] - 4},${F[1] - 70 * s} ${F[0] + 6 + b},${F[1] - 150 * s} Q${F[0] + 20},${F[1] - 80 * s} ${F[0] + 28 - a},${F[1] - 100 * s} Q${F[0] + w + 10},${F[1] - 50 * s} ${F[0] + w},${F[1]} Z`; };
    const big = k.events.filter((e) => e.do === "fogueira").map((e) => e.t);
    const size = (t) => 1 + big.reduce((m, b) => m + (t > b ? 0.7 * Math.exp(-Math.max(0, t - b - 1.2) * 0.8) * Math.min(1, (t - b) * 3) : 0), 0);
    k.frame((t) => { const s = size(t); fire.querySelector(".f1").setAttribute("d", fp(t, s, 46)); fire.querySelector(".f2").setAttribute("d", fp(t + 0.3, s * 0.55, 22));
                     glow.setAttribute("opacity", (0.14 + 0.05 * Math.sin(t * 11) + 0.1 * (s - 1)).toFixed(3)); });
    k.on("fogueira", (t) => {
      const Rn = k.rng(8);
      for (let i = 0; i < 12; i++) { const sp = k.svg(k.mid, `<circle r="4" fill="#ffd04a" opacity="0"/>`); const dx = (Rn() - 0.5) * 160;
        k.tl.set(sp, { x: F[0], y: F[1] - 60, opacity: 1 }, t + i * 0.08); k.tl.to(sp, { x: F[0] + dx, y: F[1] - 300 - Rn() * 200, opacity: 0, duration: 1.4, ease: "power1.out" }, t + i * 0.08); }
    });
    k.on("estrela-cadente", (t) => {
      const s = k.svg(k.back, `<g opacity="0"><path d="M0,0 L-220,-90" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="0.7"/><circle r="7" fill="#fff"/></g>`);
      k.tl.fromTo(s, { x: 700, y: 120, opacity: 1 }, { x: 1300, y: 360, duration: 0.9, ease: "power1.in" }, t);
      k.tl.to(s, { opacity: 0, duration: 0.2 }, t + 0.8);
    });
    k.on("sombra", (t) => {
      k.tl.fromTo(eyes, { opacity: 0 }, { opacity: 1, duration: 0.15 }, t);
      k.tl.to(eyes, { scaleY: 0.1, transformOrigin: "50% 50%", duration: 0.08, yoyo: true, repeat: 1 }, t + 1.2);
      k.tl.to(eyes, { opacity: 0, duration: 0.3 }, t + 2.6);
    });
    k.svg(k.front, D.tuft(560, 1082, 1.3, "#1c2a18") + D.tuft(1360, 1082, 1.5, "#1c2a18") + D.bush(1500, 1110, 1.4, "#18261a", 5));
  };

  // ── tempestade: chuva, raios com clarão, pipa com faíscas (Franklin), arco-íris ─────────────────────────
  R.tempestade = (k) => {
    k.sky(["#2e3446", "#6c7488"], "#4d6a3f", 800);
    skyRect(k, k.s.id + "-sky", "#2e3446", "#6c7488", 820);
    const clouds = k.svg(k.back, `<g>${[0, 1, 2, 3, 4].map((i) => D.cloud(250 + i * 380, 140 + (i % 2) * 60, 2, i % 2 ? "#4a5164" : "#3c4254", 30 + i)).join("")}</g>`);
    k.frame((t) => clouds.setAttribute("transform", `translate(${18 * Math.sin(t * 0.3)},0)`));
    k.svg(k.back, D.hills(800, 120, 1920, "#3e5536", 41, 6));
    k.svg(k.mid, D.ground(820, "#4d6a3f") + D.tree(1580, 860, 0.9, { seed: 3, leaf: "#3d6a3a" }) + D.pine(330, 850, 1.2, "#2f4d34"));
    const [r1, r2] = rain(k, k.mid, 160, 7);
    k.tl.set([r1, r2], { opacity: 0.55 }, 0);
    k.on("chuva", (t) => k.tl.to([r1, r2], { opacity: 1, duration: 0.8 }, t));
    k.on("raio", (t, e, i) => {
      const b = bolt(k, 1150 + (i % 2) * 260, 120, 800, 50 + i);
      k.tl.set(b, { opacity: 1 }, t); k.tl.set(b, { opacity: 0 }, t + 0.12); k.tl.set(b, { opacity: 1 }, t + 0.2); k.tl.to(b, { opacity: 0, duration: 0.4 }, t + 0.3);
      k.flash(t, "#eef3ff", 0.6, 0.8); k.shake(t + 0.1, 9, 0.6);
    });
    k.on("pipa", (t) => {
      const sp = k.spot("campo"), hd = k.head("campo");
      const kite = k.svg(k.mid, `<g><path d="M0,-50 L36,0 L0,60 L-36,0 Z" fill="#e8c34a" ${ink(3)}/><path d="M0,-50 L0,60 M-36,0 L36,0" ${ink(2)}/><path d="M0,60 q10,20 -6,40 q-14,20 4,40" fill="none" ${ink(2)}/></g>`);
      const line = k.svg(k.mid, `<path fill="none" stroke="#f0ead8" stroke-width="2"/>`);
      const key = k.svg(k.mid, `<g opacity="0"><rect x="-8" y="-14" width="16" height="22" rx="3" fill="#c9a23a" ${ink(2)}/>${D.rays(0, 0, 14, 30, 6, "#bfe7ff", 4)}</g>`);
      const pos = (tt) => { const u = Math.min(1, Math.max(0, (tt - t) / 2)); return [sp[0] + 80 + 520 * u + 20 * Math.sin(tt * 2), hd[1] - 40 - 420 * u + 15 * Math.sin(tt * 3)]; };
      k.frame((tt) => { const p = pos(tt); kite.setAttribute("transform", `translate(${p[0]},${p[1]}) rotate(${10 * Math.sin(tt * 2)})`); kite.style.opacity = tt < t ? 0 : 1;
                        const hx = sp[0] + 60, hy = hd[1] + 110, mx = (hx + p[0]) / 2, my = (hy + p[1]) / 2 + 60;
                        line.setAttribute("d", `M${hx},${hy} Q${mx},${my} ${p[0]},${p[1] + 50}`); line.style.opacity = tt < t ? 0 : 1;
                        const kx = hx + (p[0] - hx) * 0.35, ky = hy + (p[1] - hy) * 0.35 + 25; key.setAttribute("transform", `translate(${kx},${ky}) rotate(${(tt * 400) % 360})`); });
      k.tl.to(key, { opacity: 1, duration: 0.1, yoyo: true, repeat: 7 }, t + 2.1);
    });
    k.on("arco-iris", (t) => {
      k.tl.to([r1, r2], { opacity: 0, duration: 1.2 }, t);
      k.tl.to(clouds, { opacity: 0.35, duration: 2 }, t);
      const lit = dusk(k, ["#7fb7e6", "#e8f2ff"], t, 2);
      const rb = k.svg(k.back, `<g opacity="0" fill="none" stroke-width="22">${["#e8402f", "#f39a2a", "#f3d33a", "#4caf50", "#2f86d8", "#6a4ac9"].map((c, i) => `<path d="M520,840 A${520 - i * 22},${440 - i * 22} 0 0 1 ${1560 - i * 44},840" stroke="${c}" transform="translate(${i * 22},0)"/>`).join("")}</g>`);
      k.back.appendChild(rb);
      k.tl.fromTo(rb, { opacity: 0 }, { opacity: 0.8, duration: 1.4 }, t + 0.6);
    });
    k.svg(k.front, D.tuft(560, 1082, 1.3, "#3a5a30") + D.tuft(1350, 1080, 1.5, "#3a5a30") + D.bush(1560, 1110, 1.3, "#304d2a", 8));
  };

  // ── fazenda: lavoura que brota, nuvem que rega, colheita dourada, moinho ────────────────────────────────
  R.fazenda = (k) => {
    k.sky(["#8ccaf0", "#f3f7e6"], "#8c6a3e", 690);
    skyRect(k, k.s.id + "-sky", "#8ccaf0", "#f3f7e6", 720);
    k.svg(k.back, D.sun(560, 170, 50));
    const cl = k.svg(k.back, `<g>${D.cloud(400, 200, 1, "#fff", 9)}${D.cloud(1500, 150, 1.2, "#fff", 10)}</g>`); drift(k, cl, 10, 2400, 0);
    k.svg(k.back, D.hills(720, 120, 1920, "#b5d68e", 51, 5) + D.hills(760, 70, 1920, "#9bc673", 52, 6));
    // moinho
    const M = [1520, 520];
    k.svg(k.back, `<path d="M${M[0] - 40},760 L${M[0] - 22},${M[1]} L${M[0] + 22},${M[1]} L${M[0] + 40},760 Z" fill="#efe6d0" ${ink(3)}/>`);
    const blades = k.svg(k.back, `<g>${[0, 1, 2, 3].map((i) => `<path d="M${M[0]},${M[1]} L${M[0] + 10},${M[1] - 150} L${M[0] - 26},${M[1] - 150} L${M[0] - 10},${M[1] - 20}Z" fill="#fff" ${ink(2.5)} transform="rotate(${i * 90} ${M[0]} ${M[1]})"/>`).join("")}<circle cx="${M[0]}" cy="${M[1]}" r="10" fill="#7a5233" ${ink(2)}/></g>`);
    const boost = k.events.filter((e) => e.do === "moinho").map((e) => e.t);
    k.frame((t) => { let a = (t - k.t0) * 40; boost.forEach((b) => { if (t > b) a += (t - b) * 260; }); blades.setAttribute("transform", `rotate(${a} ${M[0]} ${M[1]})`); });
    // celeiro
    k.svg(k.mid, `<rect x="1230" y="690" width="230" height="160" fill="#b8402f" ${ink(4)}/><path d="M1210,700 L1345,600 L1480,700 Z" fill="#8f2f22" ${ink(4)}/><path d="M1300,850 L1300,750 L1390,750 L1390,850 M1300,750 L1390,850 M1390,750 L1300,850" fill="none" stroke="#f3e9d6" stroke-width="6"/>`);
    k.svg(k.mid, D.ground(800, "#8c6a3e", false));
    // fileiras da lavoura (terra em perspectiva)
    const rows = 6, plants = [];
    for (let r = 0; r < rows; r++) {
      const y = 840 + r * 38, sc = 0.55 + r * 0.12;
      k.svg(k.mid, `<path d="M${520 - r * 40},${y} L${1500 + r * 40},${y}" stroke="#6e5230" stroke-width="${8 + r * 2}" stroke-linecap="round"/>`);
      for (let c = 0; c < 9 + r; c++) {
        const x = 560 - r * 40 + c * ((940 + r * 80) / (8 + r));
        const p = k.svg(k.mid, `<g><g><path class="st" d="M${x},${y} L${x},${y - 46 * sc}" stroke="#4f8f3a" stroke-width="${4 * sc + 2}" stroke-linecap="round"/><path class="lf" d="M${x},${y - 20 * sc} q-18,-6 -22,-22 q16,0 22,14 M${x},${y - 30 * sc} q18,-6 22,-22 q-16,0 -22,14" fill="#5fa645" ${ink(1.5)}/><ellipse class="hd" cx="${x}" cy="${y - 52 * sc}" rx="${6 * sc + 2}" ry="${14 * sc + 3}" fill="#d8b04a" ${ink(1.5)} opacity="0"/></g></g>`);
        plants.push([p, x, y, r, c]);
      }
    }
    const grow = k.events.find((e) => e.do === "crescer");
    plants.forEach(([p, x, y, r, c]) => {
      if (grow) k.tl.fromTo(p, { scaleY: 0.05, transformOrigin: "50% 100%" }, { scaleY: 1, duration: 0.6, ease: "back.out(2)" }, grow.t + (c * 0.06 + (rows - r) * 0.05));
    });
    k.frame((t) => plants.forEach(([p, x, y, r, c]) => { p.firstElementChild.setAttribute("transform", `rotate(${2.5 * Math.sin(t * 2 + c * 0.5 + r)} ${x} ${y})`); }));
    k.on("chuva", (t) => {
      const cloud = k.svg(k.mid, `<g>${D.cloud(0, 0, 1.4, "#8b93a6", 21)}<g class="rd">${Array.from({ length: 12 }, (_, i) => `<path d="M${-110 + i * 20},30 l-6,26" stroke="#8fc3ff" stroke-width="4" stroke-linecap="round"/>`).join("")}</g></g>`);
      const drops = cloud.querySelector(".rd");
      k.tl.fromTo(cloud, { x: 300, y: 560 }, { x: 1700, y: 560, duration: 5, ease: "none" }, t - 1);
      k.frame((tt) => drops.setAttribute("transform", `translate(0,${((tt * 220) % 120)})`));
    });
    k.on("colheita", (t) => {
      plants.forEach(([p]) => { k.tl.to(p.querySelector(".hd"), { opacity: 1, duration: 0.6 }, t); k.tl.to(p.querySelector(".st"), { attr: { stroke: "#c9a33a" }, duration: 1 }, t); k.tl.to(p.querySelector(".lf"), { attr: { fill: "#d9b74e" }, duration: 1 }, t); });
    });
    k.svg(k.front, `<path d="M420,1080 L420,960 M560,1080 L560,960 M380,990 L640,975 M380,1040 L640,1030" stroke="#8a6438" stroke-width="12" stroke-linecap="round" ${''}/>` + D.tuft(1360, 1082, 1.4, "#5f9c42") + D.tuft(700, 1084, 1, "#5f9c42"));
  };

  // ── pré-história: samambaias, vulcões ao fundo, pescoçudo, T-rex, meteoro ──────────────────────────────
  R["pre-historia"] = (k) => {
    k.sky(["#d9895a", "#f6d6a0"], "#7a7a44", 790);
    const sky = skyRect(k, k.s.id + "-sky", "#d9895a", "#f6d6a0", 820);
    k.svg(k.back, D.sun(1450, 230, 70, "#fff1b0", "#ffcf6a"));
    k.svg(k.back, `<path d="M200,800 L420,520 L460,530 L700,800Z M1400,800 L1600,560 L1640,570 L1900,800Z" fill="#8a6f63" ${ink(3)}/>` + D.smoke(440, 470, 0.8, "#b9a79c", 5) + D.hills(800, 100, 1920, "#9aa060", 61, 6));
    const neck = k.svg(k.back, `<g opacity="0"><path d="M0,0 Q20,-60 120,-60 Q200,-60 230,0 L220,40 L200,40 L195,10 L130,10 L125,40 L105,40 L100,10 Q60,20 0,0Z M200,-50 Q260,-200 320,-230 Q350,-240 360,-220 Q340,-210 300,-180 Q250,-110 225,-40Z" fill="#5e6a4a" ${ink(3)}/></g>`);
    k.svg(k.mid, D.ground(820, "#7a7a44"));
    const fern = (x, y, s, c = "#3f7a3a") => `<g>${[-60, -30, 0, 30, 60].map((a) => `<path d="M${x},${y} q${a * 1.2 * s},${-120 * s} ${a * 2.6 * s},${-170 * s}" fill="none" stroke="${c}" stroke-width="${10 * s}" stroke-linecap="round"/>`).join("")}</g>`;
    k.svg(k.mid, fern(1200, 860, 1.1) + fern(1340, 870, 1.3) + fern(420, 860, 1) + `<path d="M1500,860 Q1520,600 1540,540" stroke="#7a5a3a" stroke-width="22" fill="none"/>` + [0, 1, 2, 3, 4, 5].map((i) => `<path d="M1540,540 q${Math.cos(i) * 140},${-30 + Math.sin(i * 2) * 40} ${Math.cos(i) * 220},${40}" stroke="#3f7a3a" stroke-width="16" fill="none" stroke-linecap="round"/>`).join(""));
    const rex = k.svg(k.mid, `<g><path d="M0,0 Q-30,-110 40,-150 Q120,-190 190,-170 L230,-160 Q250,-150 240,-130 L200,-128 L238,-115 Q236,-100 200,-104 Q150,-100 120,-110 Q90,-60 100,0Z" fill="#6f7f3e" ${ink(4)}/><circle cx="170" cy="-152" r="7" fill="#fff" ${ink(2)}/><circle cx="172" cy="-151" r="3" fill="#111"/><path class="jaw" d="M200,-128 L238,-115" fill="none" ${ink(3)}/><path d="M205,-126 l5,8 l5,-8 l5,8 l5,-8" fill="#fff" ${ink(1.5)}/></g>`);
    k.tl.set(rex, { x: 1180, y: 1000 }, 0);
    k.svg(k.mid, fern(1290, 880, 1.5, "#356c32"));
    k.on("dino", (t) => {
      k.tl.fromTo(rex, { y: 1000 }, { y: 800, duration: 0.5, ease: "back.out(1.6)" }, t - 0.1);
      k.tl.to(rex, { rotation: -8, transformOrigin: "30% 100%", duration: 0.18, yoyo: true, repeat: 5 }, t + 0.4);
      k.shake(t + 0.4, 10, 1);
      k.tl.to(rex, { y: 1000, duration: 0.6, ease: "power2.in" }, Math.min(k.t1 - 0.6, t + 3));
    });
    k.on("pescoco", (t) => { k.tl.set(neck, { opacity: 1 }, t - 0.5); k.tl.fromTo(neck, { x: -400, y: 790 }, { x: 2100, y: 790, duration: 9, ease: "none" }, t - 0.5); });
    k.on("meteoro", (t) => {
      const m = k.svg(k.back, `<g><path d="M0,0 L-300,-160 L-280,-120 Z" fill="#ffd27a" opacity="0.7"/><path d="M0,0 L-200,-110" stroke="#fff" stroke-width="6" opacity="0.8"/><circle r="22" fill="#5a3a2a" ${ink(3)}/><circle r="34" fill="#ff8a3a" opacity="0.4"/></g>`);
      k.tl.fromTo(m, { x: 300, y: -100, opacity: 1 }, { x: 1260, y: 760, duration: 1.1, ease: "power1.in" }, t);
      k.tl.set(m, { opacity: 0 }, t + 1.1);
      const boom = k.svg(k.back, `<g opacity="0"><circle cx="1260" cy="760" r="160" fill="#fff3c0"/><circle cx="1260" cy="760" r="80" fill="#fff"/></g>`);
      k.tl.fromTo(boom, { opacity: 1, scale: 0.2, transformOrigin: "50% 50%" }, { scale: 3, opacity: 0, duration: 1.6, ease: "power2.out", immediateRender: false }, t + 1.1);
      const wave = k.svg(k.back, `<ellipse cx="1260" cy="790" rx="40" ry="10" fill="none" stroke="#fff" stroke-width="8" opacity="0"/>`);
      k.tl.fromTo(wave, { attr: { rx: 40, ry: 10 }, opacity: 0.9 }, { attr: { rx: 1400, ry: 160 }, opacity: 0, duration: 1.8, ease: "power1.out", immediateRender: false }, t + 1.15);
      k.flash(t + 1.1, "#fff4d0", 1, 0.9); k.shake(t + 1.2, 18, 1.5);
      k.tl.to(sky, { opacity: 0.4, duration: 1.5 }, t + 1.2);
    });
    k.svg(k.front, fern(500, 1100, 1.6, "#2f5d2c") + fern(1400, 1110, 1.8, "#2f5d2c") + `<path d="M360,1080 Q380,990 520,1000 Q640,990 700,1080Z" fill="#7a6a5a" ${ink(4)}/>`);
  };
})();
