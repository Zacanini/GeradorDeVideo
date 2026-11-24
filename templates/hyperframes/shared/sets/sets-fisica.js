/* Cenários de física: simulações determinísticas (função de t) com vetores e rótulos calculados (ver sets.js). */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const ink = D.ink;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const fmt = (v, d = 1) => (+(+v).toFixed(d)).toString().replace(".", ",");
  const first = (k, n) => (k.events.find((e) => e.do === n) || {}).t;
  const times = (k, n) => k.events.filter((e) => e.do === n).map((e) => e.t).sort((a, b) => a - b);

  function lab(k, wall = "#dfe7ee", floorC = "#8a96a0", fy = 860) {   // sala de laboratório
    k.sky([wall, wall], floorC, fy);
    k.svg(k.back, `<rect x="-300" y="-300" width="2520" height="${fy + 300}" fill="${wall}"/><rect x="-300" y="${fy}" width="2520" height="600" fill="${floorC}"/><path d="M-300,${fy} L2220,${fy}" ${ink(3)}/>` +
      Array.from({ length: 12 }, (_, i) => `<path d="M${-200 + i * 190},${fy} L${-500 + i * 260},1080" stroke="#000" stroke-width="3" opacity="0.08"/>`).join(""));
  }
  function outdoor(k, gy = 860) {
    k.sky(["#79bdea", "#d8efff"], "#6aa84a", gy);
    k.svg(k.back, `<defs><linearGradient id="${k.s.id}-sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#79bdea"/><stop offset="1" stop-color="#e2f3ff"/></linearGradient></defs><rect x="-300" y="-300" width="2520" height="${gy + 300}" fill="url(#${k.s.id}-sk)"/>` +
      D.cloud(380, 180, 1, "#fff", 2) + D.cloud(1500, 140, 0.8, "#fff", 3) + D.hills(gy, 90, 1920, "#a9d38a", 11, 6));
    k.svg(k.mid, D.ground(gy, "#6aa84a"));
  }
  const label = (k, layer, x, y, txt, col = "#1e1b26", size = 38) => k.svg(layer, D.text(x, y, size, txt, { fill: col, font: "Arial, sans-serif", extra: 'stroke="#fff" stroke-width="7"' }));

  // ── queda livre: torre, objeto que cai com rastro estroboscópico, g, comparação pena × martelo ───────────────
  R["queda-livre"] = (k) => {
    outdoor(k, 900);
    const P = k.P, h = +P.altura || 45, g = +P.g || 9.8, T = Math.sqrt((2 * h) / g);
    const TX = 1260, TOP = 190, GY = 900;
    k.svg(k.mid, `<path d="M${TX - 70},${GY} L${TX - 60},${TOP} L${TX + 70},${TOP + 10} L${TX + 80},${GY} Z" fill="#efe6d0" ${ink(5)}/>` +
      Array.from({ length: 6 }, (_, i) => `<path d="M${TX - 68},${TOP + 120 * (i + 1)} L${TX + 78},${TOP + 10 + 120 * (i + 1)}" stroke="#cbbf9e" stroke-width="5"/>` + [0, 1, 2].map((j) => `<rect x="${TX - 46 + j * 42}" y="${TOP + 30 + 120 * i}" width="22" height="50" rx="11" fill="#8a7a5a"/>`).join("")).join("") +
      `<rect x="${TX - 150}" y="${TOP - 6}" width="100" height="16" fill="#cbbf9e" ${ink(3)}/>`);
    label(k, k.mid, TX, TOP - 40, `h = ${fmt(h, 0)} m`);
    const X = TX - 120, Y0 = TOP - 26, Y1 = GY - 22, VIS = 1.5;
    const obj = P.objeto === "maca" ? `<circle r="22" fill="#e0402f" ${ink(3)}/><path d="M0,-20 q3,-10 9,-12" ${ink(3)} fill="none"/>`
      : P.objeto === "pedra" ? `<path d="${D.blob(0, 0, 24, 8, 4, 0.25)}" fill="#8a8580" ${ink(3)}/>` : `<circle r="22" fill="#2f6fd0" ${ink(3)}/><path d="M-10,-8 a12,12 0 0 1 14,-6" stroke="#fff" stroke-width="5" fill="none" opacity="0.6"/>`;
    const ball = k.svg(k.mid, `<g>${obj}</g>`);
    const drop = first(k, "soltar");
    const yAt = (tt) => (drop == null || tt < drop ? Y0 : Y0 + (Y1 - Y0) * Math.pow(clamp((tt - drop) / VIS, 0, 1), 2));
    const ghosts = k.svg(k.mid, "<g></g>");
    if (drop != null) for (let i = 1; i < 7; i++) { const u = i / 7, gy = Y0 + (Y1 - Y0) * u * u;
      const gh = k.svg(ghosts, `<g opacity="0"><circle cx="${X}" cy="${gy}" r="20" fill="none" stroke="#2f6fd0" stroke-width="4" stroke-dasharray="6 5"/>${D.text(X - 50, gy + 10, 28, fmt(u * T) + " s", { fill: "#1e1b26", font: "Arial, sans-serif", anchor: "end", extra: 'stroke="#fff" stroke-width="6"' })}</g>`);
      k.tl.to(gh, { opacity: 0.85, duration: 0.1 }, drop + u * VIS); }
    const v = k.arrow(k.mid, "#d8402f", "v"), gA = k.arrow(k.mid, "#2f9a5a", "g");
    const showV = first(k, "vetor");
    k.frame((tt) => { const y = yAt(tt); ball.setAttribute("transform", `translate(${X},${y})`);
      const sp = drop != null && tt > drop ? clamp((tt - drop) / VIS, 0, 1) : 0, on = showV != null && tt >= showV;
      v.set(X + 34, y, X + 34, y + (on ? 20 + 160 * sp : 0)); gA.set(X - 40, y - 10, X - 40, y + (on ? 90 : 0)); });
    if (drop != null) k.tl.fromTo(ball, { scale: 1 }, { scale: 1.2, duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }, drop + VIS);
    k.on("tempo", (t) => { const fo = k.tex(k.mid, 800, 330, `t = \\sqrt{\\dfrac{2h}{g}} = \\sqrt{\\dfrac{2\\cdot ${fmt(h, 0)}}{${fmt(g)}}} \\approx ${fmt(T)}\\,\\text{s}`, { w: 640, h: 170, size: 44, color: "#1e1b26" });
      k.tl.set(fo, { opacity: 0 }, 0); k.writeTex(fo, t); });
    k.on("comparar", (t) => {
      const fx = TX - 250, items = [`<path d="M0,-40 Q22,-10 0,40 Q-22,-10 0,-40Z M0,-40 L0,46" fill="#f6f2e8" ${ink(3)}/>`, `<rect x="-8" y="-10" width="16" height="56" fill="#8a5a33" ${ink(3)}/><rect x="-30" y="-34" width="60" height="28" rx="4" fill="#6a6a74" ${ink(3)}/>`];
      items.forEach((s2, i) => { const n = k.svg(k.mid, `<g>${s2}</g>`), x = fx - i * 90;
        k.tl.set(n, { x, y: Y0, opacity: 0 }, 0); k.tl.set(n, { opacity: 1 }, t - 0.4);
        k.tl.fromTo(n, { y: Y0 }, { y: Y1 - 20, duration: VIS, ease: "power2.in", immediateRender: false }, t); });
      const lb = label(k, k.mid, fx - 45, Y0 - 50, "no vácuo", "#2f6fd0"); k.show(lb, t);
    });
  };

  // ── lançamento oblíquo: o boneco lança, trajetória tracejada, vx e vy, alcance e altura máxima ──────────────
  R.lancamento = (k) => {
    outdoor(k, 820);
    const P = k.P, v0 = +P.v0 || 20, th = ((+P.angulo || 45) * Math.PI) / 180, g = +P.g || 9.8;
    const Rr = (v0 * v0 * Math.sin(2 * th)) / g, H = (v0 * v0 * Math.sin(th) ** 2) / (2 * g), Tf = (2 * v0 * Math.sin(th)) / g;
    const S = [660, 812], sc = Math.min(700 / Math.max(1e-3, Rr), 560 / Math.max(1e-3, H)), VIS = clamp(Tf * 0.45, 1.6, 2.8);
    const pos = (u) => { const tt = u * Tf; return [S[0] + v0 * Math.cos(th) * tt * sc, S[1] - (v0 * Math.sin(th) * tt - 0.5 * g * tt * tt) * sc]; };
    const go = first(k, "lancar");
    const trace = k.svg(k.mid, `<path fill="none" stroke="#1e1b26" stroke-width="4" stroke-dasharray="12 10" opacity="0.7"/>`);
    const ball = k.svg(k.mid, `<g><circle r="18" fill="#f3c42a" ${ink(3)}/><path d="M-8,-6 a10,10 0 0 1 12,-5" stroke="#fff" stroke-width="4" fill="none" opacity="0.6"/></g>`);
    const vx = k.arrow(k.mid, "#2f6fd0", "vx"), vy = k.arrow(k.mid, "#d8402f", "vy");
    const vt = first(k, "vetores");
    k.frame((tt) => {
      const u = go == null || tt < go ? 0 : clamp((tt - go) / VIS, 0, 1), [x, y] = pos(u);
      ball.setAttribute("transform", `translate(${x},${y})`); ball.style.opacity = go == null || tt < go - 0.4 ? 0 : 1;
      let d = `M${S[0]},${S[1]}`; for (let i = 1; i <= 60; i++) { const q = pos((i / 60) * u); d += ` L${q[0].toFixed(1)},${q[1].toFixed(1)}`; } trace.setAttribute("d", u > 0 ? d : "");
      const on = vt != null && tt >= vt && u > 0 && u < 1, ty = u * Tf, vys = v0 * Math.sin(th) - g * ty, k2 = 90 / v0;
      vx.set(x, y, x + (on ? v0 * Math.cos(th) * k2 * 1.4 : 0), y); vy.set(x, y, x, y - (on ? vys * k2 * 1.4 : 0));
    });
    k.on("alcance", (t) => { const e = pos(1)[0];
      const g2 = k.svg(k.mid, `<g><path d="M${S[0]},${S[1] + 26} L${S[0]},${S[1] + 46} L${e},${S[1] + 46} L${e},${S[1] + 26}" fill="none" ${ink(4)}/>${D.text((S[0] + e) / 2, S[1] + 92, 40, `alcance R = ${fmt(Rr)} m`, { fill: "#1e1b26", font: "Arial, sans-serif", extra: 'stroke="#fff" stroke-width="7"' })}</g>`);
      k.pop(g2, t, 0.4, 0.8); });
    k.on("altura", (t) => { const [hx, hy] = pos(0.5);
      const g2 = k.svg(k.mid, `<g><path d="M${S[0]},${hy} L${hx + 120},${hy}" stroke="#d8402f" stroke-width="4" stroke-dasharray="10 8"/><path d="M${hx},${S[1]} L${hx},${hy}" stroke="#d8402f" stroke-width="3" stroke-dasharray="6 6"/>${D.text(hx + 130, hy + 12, 40, `H = ${fmt(H)} m`, { fill: "#d8402f", font: "Arial, sans-serif", anchor: "start", extra: 'stroke="#fff" stroke-width="7"' })}</g>`);
      k.pop(g2, t, 0.4, 0.8); });
    label(k, k.mid, 1180, 160, `v₀ = ${fmt(v0, 0)} m/s · θ = ${fmt((th * 180) / Math.PI, 0)}°`, "#1e1b26", 40);
  };

  // ── pêndulo: oscila com o período real (escalado), energia potencial × cinética, período e rastro ─────────────
  R.pendulo = (k) => {
    lab(k);
    const P = k.P, L = +P.comprimento || 1, th0 = ((+P.angulo || 35) * Math.PI) / 180, T = 2 * Math.PI * Math.sqrt(L / 9.8);
    const PV = [1080, 170], Lpx = clamp(260 + 200 * Math.sqrt(L), 300, 560), Tv = clamp(T, 1.3, 3.2);
    k.svg(k.mid, `<rect x="${PV[0] - 260}" y="${PV[1] - 30}" width="520" height="30" rx="6" fill="#6a6a74" ${ink(4)}/><path d="M${PV[0] + 220},${PV[1]} L${PV[0] + 220},860 M${PV[0] + 160},860 L${PV[0] + 280},860" ${ink(10)} stroke="#6a6a74"/><circle cx="${PV[0]}" cy="${PV[1]}" r="10" fill="#1e1b26"/>`);
    const go = first(k, "soltar");
    const ang = (tt) => (go == null || tt < go ? th0 : th0 * Math.cos(((tt - go) * 2 * Math.PI) / Tv) * Math.exp(-(tt - go) * 0.03));
    const trail = k.svg(k.mid, `<path fill="none" stroke="#ff8f6a" stroke-width="5" stroke-dasharray="4 8" opacity="0"/>`);
    const rod = k.svg(k.mid, `<g><path class="rd" ${ink(4)}/><circle class="bob" r="34" fill="#d8402f" ${ink(4)}/></g>`);
    k.frame((tt) => { const a = ang(tt), x = PV[0] + Lpx * Math.sin(a), y = PV[1] + Lpx * Math.cos(a);
      rod.querySelector(".rd").setAttribute("d", `M${PV[0]},${PV[1]} L${x},${y}`); const b = rod.querySelector(".bob"); b.setAttribute("cx", x); b.setAttribute("cy", y); });
    const rt = first(k, "rastro");
    if (rt != null) { let d = ""; for (let i = 0; i <= 40; i++) { const a = -th0 + (2 * th0 * i) / 40; d += (i ? " L" : "M") + (PV[0] + Lpx * Math.sin(a)).toFixed(1) + "," + (PV[1] + Lpx * Math.cos(a)).toFixed(1); }
      trail.setAttribute("d", d); k.tl.to(trail, { opacity: 1, duration: 0.6 }, rt); }
    k.on("energia", (t) => {
      if (k.view.W < k.view.H) {   // vertical: barras deitadas acima da trave, dentro de x 510..1410
        const X0 = 1010, Y0 = -10, BW = 330;
        const g = k.svg(k.mid, `<g><rect x="${X0 - 70}" y="${Y0 - 20}" width="${BW + 110}" height="140" rx="12" fill="#fff" ${ink(3)}/><rect class="ep" x="${X0}" y="${Y0}" height="42" fill="#d8402f"/><rect class="ec" x="${X0}" y="${Y0 + 58}" height="42" fill="#2f9a5a"/>${D.text(X0 - 36, Y0 + 32, 30, "Ep", { fill: "#d8402f", font: "Arial, sans-serif" })}${D.text(X0 - 36, Y0 + 90, 30, "Ec", { fill: "#2f9a5a", font: "Arial, sans-serif" })}</g>`);
        k.show(g, t);
        k.frame((tt) => { const a = ang(tt), ep = clamp((1 - Math.cos(a)) / Math.max(1e-6, 1 - Math.cos(th0)), 0, 1);
          g.querySelector(".ep").setAttribute("width", ep * BW); g.querySelector(".ec").setAttribute("width", (1 - ep) * BW); });
        return;
      }
      const BX = 1380, BY = 760, BH = 380;
      const g = k.svg(k.mid, `<g><rect x="${BX - 70}" y="${BY - BH - 70}" width="220" height="${BH + 120}" rx="12" fill="#fff" ${ink(3)}/><rect class="ep" x="${BX - 50}" width="70" fill="#d8402f"/><rect class="ec" x="${BX + 40}" width="70" fill="#2f9a5a"/>${D.text(BX - 15, BY + 40, 30, "Ep", { fill: "#d8402f", font: "Arial, sans-serif" })}${D.text(BX + 75, BY + 40, 30, "Ec", { fill: "#2f9a5a", font: "Arial, sans-serif" })}</g>`);
      k.show(g, t);
      k.frame((tt) => { const a = ang(tt), ep = (1 - Math.cos(a)) / Math.max(1e-6, 1 - Math.cos(th0)), e1 = clamp(ep, 0, 1) * BH, e2 = (1 - clamp(ep, 0, 1)) * BH;
        const a1 = g.querySelector(".ep"), a2 = g.querySelector(".ec"); a1.setAttribute("y", BY - e1); a1.setAttribute("height", e1); a2.setAttribute("y", BY - e2); a2.setAttribute("height", e2); });
    });
    k.on("periodo", (t) => { const fo = k.tex(k.mid, 790, 230, `T = 2\\pi\\sqrt{\\dfrac{L}{g}} \\approx ${fmt(T, 2)}\\,\\text{s}`, { w: 520, h: 160, size: 46, color: "#1e1b26" });
      k.tl.set(fo, { opacity: 0 }, 0); k.writeTex(fo, t);
      const sw = k.svg(k.mid, `<g opacity="0"><circle cx="760" cy="400" r="54" fill="#fff" ${ink(4)}/><path class="hd" stroke="#d8402f" stroke-width="6" stroke-linecap="round"/></g>`);
      k.show(sw, t + 0.3); k.frame((tt) => { const a = ((tt - (go ?? t)) / Tv) * 2 * Math.PI; sw.querySelector(".hd").setAttribute("d", `M760,400 L${760 + 44 * Math.sin(a)},${400 - 44 * Math.cos(a)}`); });
    });
  };

  // ── plano inclinado: peso, normal, atrito, decomposição; o bloco desliza com a aceleração calculada ───────────
  R["plano-inclinado"] = (k) => {
    lab(k);
    const P = k.P, th = ((+P.angulo || 30) * Math.PI) / 180, mu = +P.atrito || 0, g = 9.8, a = Math.max(0, g * (Math.sin(th) - mu * Math.cos(th)));
    const B0 = [1360, 840], W = Math.min(700, 520 / Math.tan(th)), Hh = W * Math.tan(th), A0 = [B0[0] - W, B0[1]], TOPp = [A0[0], B0[1] - Hh];
    k.svg(k.mid, `<path d="M${TOPp[0]},${TOPp[1]} L${A0[0]},${A0[1]} L${B0[0]},${B0[1]} Z" fill="#c9965a" ${ink(5)}/><path d="M${B0[0] - 90},${B0[1]} A90,90 0 0 0 ${B0[0] - 90 * Math.cos(th)},${B0[1] - 90 * Math.sin(th)}" fill="none" ${ink(3)}/>` +
      D.text(B0[0] - 130, B0[1] - 18, 36, `${fmt((th * 180) / Math.PI, 0)}°`, { fill: "#1e1b26", font: "Arial, sans-serif" }));
    const dir = [Math.cos(th), Math.sin(th)], nrm = [Math.sin(th), -Math.cos(th)], Lr = Math.hypot(W, Hh), S = 80;
    const go = first(k, "deslizar"), VIS = a > 0 ? clamp(Math.sqrt((2 * 6) / a), 1.4, 3) : 1;
    const sAt = (tt) => (go == null || tt < go || a <= 0 ? 0.12 : 0.12 + 0.72 * Math.pow(clamp((tt - go) / VIS, 0, 1), 2));
    const block = k.svg(k.mid, `<g><rect x="${-S / 2}" y="${-S}" width="${S}" height="${S}" rx="6" fill="#2f6fd0" ${ink(4)}/>${D.text(0, -S / 2 + 12, 34, "m", { fill: "#fff", font: "Georgia, serif", extra: 'font-style="italic"' })}</g>`);
    const Pv = k.arrow(k.mid, "#d8402f", "P"), Nv = k.arrow(k.mid, "#2f9a5a", "N"), Fv = k.arrow(k.mid, "#9a4ac9", "Fat");
    const Px = k.arrow(k.mid, "#d8402f", "P·sen θ", 5), Py = k.arrow(k.mid, "#d8402f", "P·cos θ", 5);
    [Px, Py].forEach((q) => q.g.setAttribute("stroke-dasharray", "10 8"));
    const tf = first(k, "forcas"), td = first(k, "decompor");
    k.frame((tt) => {
      const s = sAt(tt), x = TOPp[0] + dir[0] * Lr * s, y = TOPp[1] + dir[1] * Lr * s;
      block.setAttribute("transform", `translate(${x},${y}) rotate(${(th * 180) / Math.PI})`);
      const cx = x + nrm[0] * (S / 2), cy = y + nrm[1] * (S / 2), F = 170, on = tf != null && tt >= tf, dn = td != null && tt >= td;
      Pv.set(cx, cy, cx, cy + (on ? F : 0)); Nv.set(cx, cy, cx + nrm[0] * (on ? F * Math.cos(th) : 0), cy + nrm[1] * (on ? F * Math.cos(th) : 0));
      const fa = on && mu > 0 ? Math.max(95, F * mu * Math.cos(th) * 1.6) : 0;   // atrito: curto demais esconde o rótulo
      Fv.set(cx, cy, cx - dir[0] * fa, cy - dir[1] * fa);
      Px.set(cx, cy, cx + dir[0] * (dn ? F * Math.sin(th) : 0), cy + dir[1] * (dn ? F * Math.sin(th) : 0));
      Py.set(cx, cy, cx - nrm[0] * (dn ? F * Math.cos(th) : 0), cy - nrm[1] * (dn ? F * Math.cos(th) : 0));
    });
    k.on("deslizar", (t) => { const fo = k.tex(k.mid, 900, 200, `a = g\\,(\\sin\\theta - \\mu\\cos\\theta) \\approx ${fmt(a)}\\,\\text{m/s}^2`, { w: 760, h: 110, size: 44, color: "#1e1b26" });
      k.tl.set(fo, { opacity: 0 }, 0); k.writeTex(fo, t + 0.2); });
  };

  // ── colisão: carrinhos no trilho, velocidades depois do choque (elástica/inelástica), quantidade de movimento ─
  R.colisao = (k) => {
    lab(k);
    const P = k.P, m1 = +P.m1 || 2, m2 = +P.m2 || 1, v1 = +P.v1 || 3, el2 = (P.tipo || "elastica") !== "inelastica";
    const u1 = el2 ? ((m1 - m2) / (m1 + m2)) * v1 : (m1 * v1) / (m1 + m2), u2 = el2 ? ((2 * m1) / (m1 + m2)) * v1 : u1;
    const TY = 800, X1 = 830, X2 = 1170, W1 = 120 + 40 * Math.sqrt(m1), W2 = 120 + 40 * Math.sqrt(m2);
    k.svg(k.mid, `<rect x="700" y="${TY}" width="680" height="18" fill="#6a6a74" ${ink(3)}/><rect x="700" y="${TY - 60}" width="16" height="78" fill="#3a3a42"/><rect x="1364" y="${TY - 60}" width="16" height="78" fill="#3a3a42"/>`);
    const cart = (w, col, m) => k.svg(k.mid, `<g><rect x="${-w / 2}" y="-108" width="${w}" height="84" rx="14" fill="${col}" ${ink(5)}/><rect x="${-w / 2 + 14}" y="-98" width="${w - 28}" height="16" rx="8" fill="#fff" opacity="0.25"/><circle cx="${-w / 3}" cy="-14" r="20" fill="#2a2a30" ${ink(3)}/><circle cx="${w / 3}" cy="-14" r="20" fill="#2a2a30" ${ink(3)}/><circle cx="${-w / 3}" cy="-14" r="6" fill="#bbb"/><circle cx="${w / 3}" cy="-14" r="6" fill="#bbb"/>${D.text(0, -52, 40, m + " kg", { fill: "#fff", font: "Arial, sans-serif" })}</g>`);
    const c1 = cart(W1, "#d8402f", fmt(m1, 1)), c2 = cart(W2, "#2f6fd0", fmt(m2, 1));
    const go = first(k, "colidir"), gap = X2 - W2 / 2 - (X1 + W1 / 2), Ti = 0.9, sp = gap / Ti / v1;   // px por (m/s · s)
    const xs = (tt) => { if (go == null || tt < go) return [X1, X2]; const d = tt - go;
      if (d < Ti) return [X1 + v1 * sp * d, X2]; const e = d - Ti, hit1 = X1 + gap;
      return [clamp(hit1 + u1 * sp * e, 716 + W1 / 2, 1364 - W1 / 2 - W2), clamp(X2 + u2 * sp * e, 600, 1364 - W2 / 2)]; };
    const p1 = k.arrow(k.mid, "#d8402f", ""), p2 = k.arrow(k.mid, "#2f6fd0", "");
    const tm = first(k, "momento"), lb = k.svg(k.mid, `<text x="960" y="470" font-size="40" text-anchor="middle" font-family="Arial, sans-serif" font-weight="700" fill="#1e1b26" opacity="0"></text>`);
    k.frame((tt) => { const [a, b] = xs(tt); c1.setAttribute("transform", `translate(${a},${TY})`); c2.setAttribute("transform", `translate(${b},${TY})`);
      const after = go != null && tt >= go + Ti, on = tm != null && tt >= tm, s = 32;
      const q1 = on ? (after ? m1 * u1 : go != null && tt >= go ? m1 * v1 : m1 * v1) : 0, q2 = on ? (after ? m2 * u2 : 0) : 0;
      p1.set(a, TY - 150, a + q1 * s / Math.max(1, m1 * v1) * 4, TY - 150); p2.set(b, TY - 195, Math.min(1395, b + q2 * s / Math.max(1, m1 * v1) * 4), TY - 195);
      if (on) { lb.setAttribute("opacity", 1); lb.textContent = after ? `p = ${fmt(m1 * u1)} + ${fmt(m2 * u2)} = ${fmt(m1 * u1 + m2 * u2)} kg·m/s` : `p = ${fmt(m1 * v1)} kg·m/s`; } else lb.setAttribute("opacity", 0); });
    if (go != null) { const fl = k.svg(k.mid, `<g opacity="0">${D.rays(X1 + gap + W1 / 2, TY - 60, 20, 70, 9, "#ffd04a", 6)}</g>`);
      k.tl.fromTo(fl, { opacity: 1 }, { opacity: 0, duration: 0.4, immediateRender: false }, go + Ti); k.tl.set(fl, { opacity: 0 }, 0); k.shake(go + Ti, 6, 0.3);
      const vl = label(k, k.mid, 960, 545, `${el2 ? "elástica" : "inelástica"}: v₁' = ${fmt(u1)} m/s · v₂' = ${fmt(u2)} m/s`, "#1e1b26", 34); vl.style.opacity = 0; k.show(vl, go + Ti + 0.3); }
  };

  // ── ondas: corda presa na parede; nasce a onda, frequência dobra, amplitude cresce, λ marcado ────────────────
  R.ondas = (k) => {
    lab(k, "#e6e0f0");
    const P = k.P, A0 = 60 * (+P.amplitude || 1), f0 = +P.frequencia || 1, X0 = 640, X1 = 1360, Y = 500, V = 420;
    k.svg(k.mid, `<rect x="${X0 - 90}" y="${Y - 70}" width="90" height="140" rx="10" fill="#6a6a74" ${ink(4)}/><rect x="${X1}" y="${Y - 220}" width="40" height="440" fill="#9a8a7a" ${ink(4)}/>`);
    const rope = k.svg(k.mid, `<path fill="none" stroke="#d8402f" stroke-width="8" stroke-linecap="round"/>`);
    const on = first(k, "onda"), fT = times(k, "frequencia"), aT = times(k, "amplitude");
    const freq = (tt) => f0 * Math.pow(2, fT.filter((x) => tt >= x).length), amp = (tt) => A0 * Math.pow(1.7, aT.filter((x) => tt >= x).length);
    // fase acumulada (frequência muda em degraus): integra por trechos para não dar salto
    const phase = (tt) => { if (on == null || tt < on) return 0; let ph = 0, last = on; [...fT].filter((x) => x > on && x < tt).forEach((x) => { ph += freq(last) * (x - last); last = x; }); return ph + freq(last) * (tt - last); };
    k.frame((tt) => { const front = on == null || tt < on ? 0 : (tt - on) * V, A = amp(tt), f = freq(tt), lam = V / f, ph = phase(tt);
      let d = ""; for (let x = X0; x <= X1; x += 6) { const dx = x - X0, y = dx < front ? Y - A * Math.sin(2 * Math.PI * (ph - dx / lam)) : Y; d += (d ? " L" : "M") + x + "," + y.toFixed(1); }
      rope.setAttribute("d", d); });
    k.on("comprimento", (t) => { const f = freq(t + 0.01), lam = V / f, x0 = X0 + 60, g = k.svg(k.mid, `<g><path d="M${x0},${Y - 130} L${x0},${Y - 150} L${x0 + lam},${Y - 150} L${x0 + lam},${Y - 130}" fill="none" ${ink(4)}/>${D.text(x0 + lam / 2, Y - 170, 56, "λ", { fill: "#1e1b26", font: "Georgia, serif", extra: 'font-style="italic"' })}</g>`);
      k.pop(g, t, 0.4, 0.8); k.hide(g, Math.min(k.t1 - 0.3, t + 3)); });
    k.on("frequencia", (t) => { const l = label(k, k.mid, 1000, 220, `f = ${fmt(freq(t + 0.01), 0)} Hz`, "#2f6fd0", 48); l.style.opacity = 0; k.pop(l, t, 0.35); k.hide(l, t + 2); });
  };

  // ── circuito: bateria, interruptor, lâmpada e resistor; corrente em pontos, lâmpada acende, V, R e I ──────────
  R.circuito = (k) => {
    lab(k, "#e4dccb", "#7a6a5a");
    const P = k.P, V = +P.tensao || 9, Rr = +P.resistencia || 3, I = V / Rr;
    const L = 640, Rt = 1320, T = 240, Bt = 700;
    k.svg(k.mid, `<rect x="${L - 60}" y="${T - 60}" width="${Rt - L + 120}" height="${Bt - T + 120}" rx="14" fill="#c9a26a" ${ink(4)}/>`);
    k.svg(k.mid, `<path d="M${L},${T + 120} L${L},${T} L${(L + Rt) / 2 - 70},${T} M${(L + Rt) / 2 + 60},${T} L${Rt},${T} L${Rt},${(T + Bt) / 2 - 80} M${Rt},${(T + Bt) / 2 + 60} L${Rt},${Bt} L${(L + Rt) / 2 + 90},${Bt} M${(L + Rt) / 2 - 90},${Bt} L${L},${Bt} L${L},${T + 260}" fill="none" stroke="#b87333" stroke-width="10" stroke-linecap="round"/>`);
    // bateria (esquerda), resistor (baixo), lâmpada (direita), interruptor (cima)
    k.svg(k.mid, `<rect x="${L - 40}" y="${T + 120}" width="80" height="140" rx="10" fill="#2a2a30" ${ink(4)}/><rect x="${L - 40}" y="${T + 120}" width="80" height="50" fill="#e8b42a"/><rect x="${L - 14}" y="${T + 106}" width="28" height="14" fill="#9a9aa4" ${ink(2)}/>${D.text(L, T + 230, 30, V + " V", { fill: "#fff", font: "Arial, sans-serif" })}` +
      `<path d="M${(L + Rt) / 2 - 90},${Bt} l15,-24 l30,48 l30,-48 l30,48 l30,-48 l30,48 l15,-24" fill="none" stroke="#1e1b26" stroke-width="7" stroke-linejoin="round"/>${D.text((L + Rt) / 2, Bt + 70, 32, Rr + " Ω", { fill: "#1e1b26", font: "Arial, sans-serif" })}`);
    const glow = k.svg(k.mid, `<circle cx="${Rt}" cy="${(T + Bt) / 2 - 10}" r="140" fill="#ffe56b" opacity="0"/>`);
    const bulb = k.svg(k.mid, `<g><circle cx="${Rt}" cy="${(T + Bt) / 2 - 20}" r="54" fill="#f6f2e8" ${ink(4)}/><rect x="${Rt - 26}" y="${(T + Bt) / 2 + 30}" width="52" height="34" fill="#9a9aa4" ${ink(3)}/><path d="M${Rt - 16},${(T + Bt) / 2} q16,-40 32,0" fill="none" stroke="#8a6a2a" stroke-width="4"/></g>`);
    const lever = k.svg(k.mid, `<g><circle cx="${(L + Rt) / 2 - 70}" cy="${T}" r="10" fill="#1e1b26"/><circle cx="${(L + Rt) / 2 + 60}" cy="${T}" r="10" fill="#1e1b26"/><path class="lv" d="M${(L + Rt) / 2 - 70},${T} L${(L + Rt) / 2 + 60},${T}" stroke="#1e1b26" stroke-width="9" stroke-linecap="round"/></g>`);
    const lv = lever.querySelector(".lv");
    const ev = k.events.filter((e) => e.do === "ligar" || e.do === "desligar").sort((a, b) => a.t - b.t);
    const isOn = (tt) => { let s = false; ev.forEach((e) => { if (tt >= e.t + 0.25) s = e.do === "ligar"; }); return s; };
    k.tl.set(lv, { rotation: -32, svgOrigin: `${(L + Rt) / 2 - 70} ${T}` }, 0);
    ev.forEach((e) => k.tl.to(lv, { rotation: e.do === "ligar" ? 0 : -32, svgOrigin: `${(L + Rt) / 2 - 70} ${T}`, duration: 0.25, ease: "power2.in" }, e.t));
    const loop = [[L, Bt], [L, T], [Rt, T], [Rt, Bt], [L, Bt]], seg = loop.slice(1).map((p, i) => Math.hypot(p[0] - loop[i][0], p[1] - loop[i][1])), tot = seg.reduce((a, b) => a + b, 0);
    const at = (d) => { d = ((d % tot) + tot) % tot; for (let i = 0; i < seg.length; i++) { if (d <= seg[i]) { const u = d / seg[i]; return [loop[i][0] + (loop[i + 1][0] - loop[i][0]) * u, loop[i][1] + (loop[i + 1][1] - loop[i][1]) * u]; } d -= seg[i]; } return loop[0]; };
    const dots = Array.from({ length: 22 }, () => k.svg(k.mid, `<circle r="8" fill="#ffe56b" stroke="#8a6a00" stroke-width="2"/>`));
    k.frame((tt) => { const on = isOn(tt), sp = 90 * Math.min(3, I);
      // posição = velocidade × tempo ligado (somado por trechos: determinístico)
      let d = 0; let st = null; ev.forEach((e) => { if (e.t + 0.25 > tt) return; if (e.do === "ligar" && st == null) st = e.t + 0.25; else if (e.do === "desligar" && st != null) { d += e.t + 0.25 - st; st = null; } });
      if (st != null) d += tt - st;
      dots.forEach((c, i) => { const p = at(d * sp + (i * tot) / dots.length); c.setAttribute("cx", p[0]); c.setAttribute("cy", p[1]); c.setAttribute("opacity", on ? 1 : 0); });
      glow.setAttribute("opacity", on ? (0.45 + 0.05 * Math.sin(tt * 20)).toFixed(3) : 0); bulb.firstElementChild.setAttribute("fill", on ? "#fff3a0" : "#f6f2e8"); });
    k.on("medir", (t) => { const fo = k.tex(k.mid, 960, (T + Bt) / 2, `I = \\dfrac{V}{R} = \\dfrac{${fmt(V)}}{${fmt(Rr)}} = ${fmt(I, 2)}\\,\\text{A}`, { w: 560, h: 170, size: 54, color: "#1e1b26" });
      k.tl.set(fo, { opacity: 0 }, 0); k.writeTex(fo, t); });
  };

  // ── óptica: prisma (dispersão), lente (foco), espelho (reflexão) ─────────────────────────────────────────────
  R.optica = (k) => {
    lab(k, "#1a1d2e", "#2a2d3e");
    const tipo = k.P.tipo || "prisma", COL = ["#ff3a3a", "#ff8a2a", "#ffe03a", "#4ad86a", "#3aa0ff", "#5a5aff", "#a84aff"];
    const beam = (d, col, w = 10) => k.svg(k.mid, `<g><path d="${d}" stroke="${col}" stroke-width="${w * 2.4}" opacity="0.18" fill="none" stroke-linecap="round"/><path d="${d}" stroke="${col}" stroke-width="${w}" fill="none" stroke-linecap="round"/></g>`);
    const drawBeam = (g, t, dur) => g.querySelectorAll("path").forEach((p) => k.draw(p, t, dur, "none"));
    const tR = first(k, "raio") ?? k.t0 + 0.4;
    if (tipo === "prisma") {
      const C = [980, 500];
      k.svg(k.mid, `<path d="M${C[0]},${C[1] - 170} L${C[0] + 160},${C[1] + 110} L${C[0] - 160},${C[1] + 110} Z" fill="#bfe7ff" fill-opacity="0.25" stroke="#dff3ff" stroke-width="6"/>`);
      k.svg(k.mid, `<rect x="1330" y="250" width="40" height="500" fill="#f6f2e8" ${ink(3)}/>`);
      const w = beam(`M560,560 L${C[0] - 80},${C[1] - 20}`, "#ffffff"); drawBeam(w, tR, 0.7);
      const fan = COL.map((c, i) => beam(`M${C[0] - 80},${C[1] - 20} L${C[0] + 90},${C[1] + 10 + i * 6} L1330,${330 + i * 56}`, c, 7));
      const td = first(k, "dispersar"); fan.forEach((g, i) => (td != null ? drawBeam(g, td + i * 0.06, 0.8) : g.setAttribute("opacity", 0)));
    } else if (tipo === "lente") {
      const LX = 960, F = [1240, 500];
      k.svg(k.mid, `<path d="M${LX},300 Q${LX + 70},500 ${LX},700 Q${LX - 70},500 ${LX},300 Z" fill="#bfe7ff" fill-opacity="0.3" stroke="#dff3ff" stroke-width="6"/><path d="M560,500 L1380,500" stroke="#5a5d6e" stroke-width="3" stroke-dasharray="10 10"/>`);
      const ys = [380, 440, 500, 560, 620];
      const inn = ys.map((y) => beam(`M560,${y} L${LX},${y}`, "#fff3c0", 7)); inn.forEach((g, i) => drawBeam(g, tR + i * 0.05, 0.6));
      const tf = first(k, "focar");
      ys.forEach((y, i) => { const out = beam(`M${LX},${y} L${F[0]},${F[1]} L${F[0] + (F[0] - LX) * 0.4},${F[1] + (F[1] - y) * 0.4}`, "#fff3c0", 7); if (tf != null) drawBeam(out, tf + i * 0.05, 0.8); else out.setAttribute("opacity", 0); });
      const fl = label(k, k.mid, F[0], F[1] + 70, "foco F", "#ffe27a", 40); fl.style.opacity = 0; if (tf != null) k.show(fl, tf + 0.8);
    } else {
      const M = [1260, 500];
      k.svg(k.mid, `<rect x="${M[0]}" y="300" width="26" height="400" fill="#cfe8ff" ${ink(4)}/>`);
      const inc = beam(`M640,300 L${M[0]},${M[1]}`, "#fff3c0", 8); drawBeam(inc, tR, 0.7);
      const tr = first(k, "refletir");
      const out = beam(`M${M[0]},${M[1]} L640,700`, "#fff3c0", 8);
      const nl = k.svg(k.mid, `<g><path d="M${M[0]},${M[1]} L900,${M[1]}" stroke="#8a8da0" stroke-width="4" stroke-dasharray="10 8"/>${D.text(1150, M[1] - 60, 40, "θ", { fill: "#ffe27a", font: "Georgia, serif" })}${D.text(1150, M[1] + 90, 40, "θ", { fill: "#ffe27a", font: "Georgia, serif" })}</g>`);
      if (tr != null) { drawBeam(out, tr, 0.7); k.show(nl, tr + 0.4); } else { out.setAttribute("opacity", 0); nl.setAttribute("opacity", 0); }
    }
  };
})();
