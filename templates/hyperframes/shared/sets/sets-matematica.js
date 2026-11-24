/* Cenários de matemática: lousa de fórmulas (KaTeX), gráfico de funções, geometria (ver sets.js para o kit `k`). */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const ink = D.ink;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  // ── leitor de expressões em x (sem eval): números, x, pi, e, + - * / ^, ( ), funções; multiplicação implícita ──
  const FN = { sin: Math.sin, cos: Math.cos, tan: Math.tan, sqrt: Math.sqrt, exp: Math.exp, log: Math.log10, ln: Math.log,
               abs: Math.abs, sen: Math.sin, tg: Math.tan };
  function parseExpr(src) {
    const toks = String(src).toLowerCase().replace(/\s+/g, "").replace(/,/g, ".").match(/\d*\.?\d+|[a-z]+|[-+*/^()]/g) || [];
    const out = [];   // multiplicação implícita: 2x, 2(x), x(x), )(
    toks.forEach((t, i) => { const p = out[out.length - 1];
      if (p !== undefined && (/^[\d.]+$/.test(p) || p === ")" || p === "x" || p === "pi" || p === "e") && (t === "(" || /^[a-z]/.test(t) || /^[\d.]/.test(t)) && !(p in FN)) out.push("*");
      out.push(t); });
    let i = 0;
    const peek = () => out[i], next = () => out[i++];
    function prim() {
      const t = next();
      if (t === "(") { const v = add(); next(); return v; }
      if (t === "-") { const v = pow(); return (x) => -v(x); }
      if (t === "+") return pow();
      if (/^[\d.]+$/.test(t)) { const n = parseFloat(t); return () => n; }
      if (t === "x") return (x) => x;
      if (t === "pi") return () => Math.PI;
      if (t === "e") return () => Math.E;
      if (t in FN) { const f = FN[t], a = prim(); return (x) => f(a(x)); }
      throw new Error("expressão inválida: " + src);
    }
    function pow() { const b = prim(); if (peek() === "^") { next(); const e = pow(); return (x) => Math.pow(b(x), e(x)); } return b; }
    function mul() { let v = pow(); while (peek() === "*" || peek() === "/") { const o = next(), r = pow(), l = v; v = o === "*" ? (x) => l(x) * r(x) : (x) => l(x) / r(x); } return v; }
    function add() { let v = mul(); while (peek() === "+" || peek() === "-") { const o = next(), r = mul(), l = v; v = o === "+" ? (x) => l(x) + r(x) : (x) => l(x) - r(x); } return v; }
    const f = add();
    return (x) => { const y = f(x); return Number.isFinite(y) ? y : NaN; };
  }
  window.Sets.parseExpr = parseExpr;
  const fmt = (v, d = 2) => (Math.abs(v) < 1e-9 ? "0" : (+v.toFixed(d)).toString().replace(".", ","));
  const texOfExpr = (s) => String(s).replace(/\*\*/g, "^").replace(/\*/g, " \\cdot ").replace(/sqrt\(([^)]*)\)/g, "\\sqrt{$1}")
    .replace(/\bpi\b/g, "\\pi").replace(/\b(sin|cos|tan|exp|ln|log)\b/g, "\\$1").replace(/\^(\w+)/g, "^{$1}");

  // fundos
  function slate(k) {   // sala com lousa escura (fórmulas)
    k.sky(["#efe2c4", "#e2d2ae"], "#9a6b45", 860);
    k.svg(k.back, `<rect x="-300" y="-300" width="2520" height="1160" fill="#e9dcbd"/><rect x="-300" y="860" width="2520" height="500" fill="#9a6b45"/><path d="M-300,860 L2220,860" ${ink(3)}/>`);
    k.svg(k.mid, `<rect x="500" y="90" width="920" height="710" rx="10" fill="#7a4e2b" ${ink(5)}/><rect x="520" y="110" width="880" height="670" rx="6" fill="#1f3a34"/>` +
      `<path d="M560,160 l120,-30 M1200,740 l150,-24" stroke="#fff" opacity="0.06" stroke-width="40"/><rect x="520" y="790" width="880" height="16" fill="#6a4226" ${ink(3)}/>`);
  }
  function paper(k, X0, Y0, X1, Y1, step = 40) {   // folha quadriculada presa na parede (gráficos, geometria)
    k.sky(["#d9e6ec", "#c9d9e0"], "#7a8a92", 860);
    k.svg(k.back, `<rect x="-300" y="-300" width="2520" height="1160" fill="#cddde4"/><rect x="-300" y="860" width="2520" height="500" fill="#7a8a92"/><path d="M-300,860 L2220,860" ${ink(3)}/>`);
    let g = `<rect x="${X0 - 30}" y="${Y0 - 30}" width="${X1 - X0 + 60}" height="${Y1 - Y0 + 60}" rx="8" fill="#fbf8ef" ${ink(5)}/>`;
    for (let x = X0; x <= X1 + 1; x += step) g += `<path d="M${x},${Y0 - 20} L${x},${Y1 + 20}" stroke="#bcd3e6" stroke-width="2"/>`;
    for (let y = Y0; y <= Y1 + 1; y += step) g += `<path d="M${X0 - 20},${y} L${X1 + 20},${y}" stroke="#bcd3e6" stroke-width="2"/>`;
    g += `<circle cx="${X0 - 6}" cy="${Y0 - 14}" r="9" fill="#d8202f" ${ink(2)}/><circle cx="${X1 + 6}" cy="${Y0 - 14}" r="9" fill="#d8202f" ${ink(2)}/>`;
    k.svg(k.mid, g);
  }
  const sparkles = (k, layer, x, y, t, n = 10, seed = 3) => {
    const Rn = k.rng(seed);
    for (let i = 0; i < n; i++) {
      const s = k.svg(layer, `<path d="M0,-14 L4,-4 L14,0 L4,4 L0,14 L-4,4 L-14,0 L-4,-4Z" fill="#ffe27a" opacity="0"/>`);
      k.tl.fromTo(s, { x, y, opacity: 1, scale: 0.4 }, { x: x + (Rn() - 0.5) * 600, y: y + (Rn() - 0.7) * 300, opacity: 0, scale: 1.3, rotation: 180,
                                                      duration: 1.2, ease: "power2.out", immediateRender: false }, t + i * 0.04);
      k.tl.set(s, { opacity: 0 }, 0);
    }
  };

  // ── lousa de fórmulas: passos em LaTeX escritos termo a termo; destacar, riscar, resultado ───────────────────────
  R.formula = (k) => {
    slate(k);
    const P = k.P, steps = (Array.isArray(P.passos) ? P.passos : [P.passos]).filter(Boolean);
    if (P.titulo) k.svg(k.mid, D.text(960, 175, 52, P.titulo, { fill: "#ffe98a" }));
    const board = k.svg(k.mid, "<g></g>"), lines = k.svg(board, "<g></g>");
    const top = P.titulo ? 290 : 240, LH = 128, MAXL = 4;
    const fos = steps.map((s, i) => { const fo = k.tex(lines, 960, top + i * LH, s, { w: 860, h: 130, size: 82 }); fo.style.opacity = 0; return fo; });
    const evs = k.events.slice().sort((a, b) => a.t - b.t);
    let shown = 0;
    if (!evs.some((e) => e.do === "escrever")) { fos.forEach((fo, i) => k.writeTex(fo, k.t0 + 0.4 + i * 0.9)); shown = fos.length; }
    else if (fos[0]) { k.writeTex(fos[0], k.t0 + 0.2); shown = 1; }
    let box = null;
    evs.forEach((e) => {
      const t = e.t;
      if (e.do === "escrever") {
        const i = shown;
        if (i >= fos.length) return;
        if (i >= MAXL) k.tl.to(lines, { y: -(i - MAXL + 1) * LH, duration: 0.45, ease: "power2.inOut" }, t - 0.1);
        if (i > 0) k.tl.to(fos[i - 1], { opacity: 0.45, duration: 0.3 }, t);
        k.writeTex(fos[i], t);
        shown++;
      } else if (e.do === "destacar" || e.do === "riscar") {
        const fo = [...fos.slice(0, Math.max(1, shown))].reverse().find((f) => f.querySelector(".cl-" + e.text));
        if (fo) (e.do === "destacar" ? k.glowTex : k.strikeTex)(fo, e.text, t);
      } else if (e.do === "resultado") {
        const i = Math.max(0, shown - 1), y = top + i * LH - (i >= MAXL ? (i - MAXL + 1) * LH : 0);
        k.tl.to(fos[i], { opacity: 1, duration: 0.2 }, t);
        box = k.svg(k.mid, `<rect x="590" y="${y - 70}" width="740" height="140" rx="16" fill="none" stroke="#ffd64a" stroke-width="7"/>`);
        k.draw(box, t, 0.6);
        sparkles(k, k.mid, 960, y, t + 0.4, 12, 7);
      }
    });
    // giz na bandeja e apagador (detalhe)
    k.svg(k.mid, `<rect x="640" y="782" width="44" height="10" rx="4" fill="#fff"/><rect x="700" y="780" width="30" height="12" rx="4" fill="#ffe98a"/><rect x="1240" y="772" width="100" height="22" rx="5" fill="#c9a26a" ${ink(2)}/>`);
  };

  // ── gráfico de funções: eixos, curvas que se desenham, ponto que percorre, área, tangente, marcação ─────────
  R.grafico = (k) => {
    const X0 = 580, X1 = 1340, Y0 = 150, Y1 = 760;
    paper(k, X0, Y0, X1, Y1);
    const P = k.P, xr = P.x || [-4, 4], yr = P.y || [-2, 10];
    const sx = (x) => X0 + ((x - xr[0]) / (xr[1] - xr[0])) * (X1 - X0), sy = (y) => Y1 - ((y - yr[0]) / (yr[1] - yr[0])) * (Y1 - Y0);
    const ix = (px) => xr[0] + ((px - X0) / (X1 - X0)) * (xr[1] - xr[0]);
    const ax = k.svg(k.mid, "<g></g>");
    const x0 = clamp(sx(0), X0, X1), y0 = clamp(sy(0), Y0, Y1);
    k.svg(ax, `<path d="M${X0 - 10},${y0} L${X1 + 24},${y0} M${X1 + 24},${y0} l-16,-9 M${X1 + 24},${y0} l-16,9 M${x0},${Y1 + 10} L${x0},${Y0 - 24} M${x0},${Y0 - 24} l-9,16 M${x0},${Y0 - 24} l9,16" ${ink(4)} fill="none"/>` +
      D.text(X1 + 30, y0 + 40, 40, "x", { fill: "#1e1b26", font: "Georgia, serif", extra: 'font-style="italic"' }) + D.text(x0 - 30, Y0 - 10, 40, "y", { fill: "#1e1b26", font: "Georgia, serif", extra: 'font-style="italic"' }));
    const nice = (a, b) => { const r = b - a, st = r > 20 ? 5 : r > 10 ? 2 : 1; const o = []; for (let v = Math.ceil(a / st) * st; v <= b; v += st) if (v !== 0) o.push(v); return o; };
    nice(xr[0], xr[1]).forEach((v) => k.svg(ax, `<path d="M${sx(v)},${y0 - 8} L${sx(v)},${y0 + 8}" ${ink(3)}/>` + D.text(sx(v), y0 + 38, 28, String(v), { fill: "#3a3440", font: "Arial, sans-serif", weight: 400 })));
    nice(yr[0], yr[1]).forEach((v) => k.svg(ax, `<path d="M${x0 - 8},${sy(v)} L${x0 + 8},${sy(v)}" ${ink(3)}/>` + D.text(x0 - 16, sy(v) + 10, 28, String(v), { fill: "#3a3440", font: "Arial, sans-serif", weight: 400, anchor: "end" })));
    if (P.titulo) {   // plaquinha acima da folha (não encosta na borda)
      const tw = Math.min(X1 - X0, 60 + String(P.titulo).length * 25);
      k.svg(k.mid, `<rect x="${960 - tw / 2}" y="${Y0 - 112}" width="${tw}" height="64" rx="14" fill="#fff7d6" ${ink(4)}/>` + D.text(960, Y0 - 64, 42, P.titulo, { fill: "#1e1b26" }));
    }
    const cols = ["#d8402f", "#2f6fd0", "#2f9a5a", "#9a4ac9"];
    const fns = (P.funcoes || ["x^2"]).map((f, i) => {
      const src = typeof f === "string" ? f : f.f, name = typeof f === "string" ? "" : f.nome || "";
      let fn; try { fn = parseExpr(src); } catch (err) { fn = () => NaN; }
      return { src, name, fn, col: (typeof f === "object" && f.cor) || cols[i % cols.length] };
    });
    const curvePath = (fn) => { let d = "", pen = false;
      for (let i = 0; i <= 240; i++) { const x = xr[0] + (i / 240) * (xr[1] - xr[0]), y = fn(x);
        if (!Number.isFinite(y) || y < yr[0] - (yr[1] - yr[0]) || y > yr[1] + (yr[1] - yr[0])) { pen = false; continue; }
        d += (pen ? " L" : " M") + sx(x).toFixed(1) + "," + clamp(sy(y), Y0 - 400, Y1 + 400).toFixed(1); pen = true; }
      return d; };
    k.svg(k.mid, `<defs><clipPath id="${k.s.id}-pl"><rect x="${X0 - 20}" y="${Y0 - 20}" width="${X1 - X0 + 40}" height="${Y1 - Y0 + 40}"/></clipPath></defs>`);
    const plot = k.svg(k.mid, `<g clip-path="url(#${k.s.id}-pl)"></g>`);
    const draws = k.events.filter((e) => e.do === "desenhar").sort((a, b) => a.t - b.t);
    let cur = fns[0];
    const curveAt = (t) => { let c = fns[0]; draws.forEach((e, i) => { if (t >= e.t && fns[i]) c = fns[i]; }); return c; };
    fns.forEach((f, i) => {
      const p = k.svg(plot, `<path d="${curvePath(f.fn)}" fill="none" stroke="${f.col}" stroke-width="7" stroke-linecap="round"/>`);
      const at = draws[i] ? draws[i].t : (i === 0 && !draws.length ? k.t0 + 0.4 : null);
      if (at == null) { p.style.opacity = 0; return; }
      k.draw(p, at, 1.4, "power1.inOut");
      // rótulo perto da ponta direita visível
      let lx = xr[1], ly = f.fn(lx);
      for (let x = xr[1]; x > xr[0]; x -= (xr[1] - xr[0]) / 60) { const y = f.fn(x); if (Number.isFinite(y) && y <= yr[1] && y >= yr[0]) { lx = x; ly = y; break; } }
      // legenda num cartão, do lado do eixo y que tiver espaço (não se mistura com eixo e números)
      const ltx = (f.name ? f.name + " = " : "y = ") + texOfExpr(f.src), lw = Math.min(440, 70 + ltx.replace(/\\[a-zA-Z]+/g, "·").replace(/[{}^ ]/g, "").length * 34);
      const LX = x0 - X0 > lw + 60 ? X0 + 30 : x0 + 30, LY = Y0 + 50 + i * 70;
      const card = k.svg(k.mid, `<rect x="${LX - 12}" y="${LY - 31}" width="${lw}" height="62" rx="10" fill="#fffdf6" stroke="${f.col}" stroke-width="3" opacity="0"/>`);
      k.tl.to(card, { opacity: 0.95, duration: 0.2 }, at + 1.1);   // junto com o texto
      const lab = k.tex(k.mid, LX, LY, ltx, { w: 420, h: 80, size: 46, color: f.col, align: "left" });
      k.tl.set(lab, { opacity: 0 }, 0); k.writeTex(lab, at + 1.1, 0.5);
    });
    k.on("ponto", (t, e) => {
      const f = curveAt(t + 0.01), dot = k.svg(k.mid, `<g opacity="0"><circle r="14" fill="#ffd64a" ${ink(4)}/><text class="lb" x="22" y="-22" font-size="34" font-family="Arial, sans-serif" font-weight="700" fill="#1e1b26" stroke="#fbf8ef" stroke-width="6" paint-order="stroke"></text></g>`);
      const lb = dot.querySelector(".lb");
      k.frame((tt) => { if (tt < t || tt > t + 4.2) { dot.setAttribute("opacity", 0); return; }
        const u = clamp((tt - t) / 3.2, 0, 1), x = xr[0] + (0.08 + 0.84 * u) * (xr[1] - xr[0]), y = f.fn(x);
        if (!Number.isFinite(y)) return;
        dot.setAttribute("opacity", 1); dot.setAttribute("transform", `translate(${sx(x)},${clamp(sy(y), Y0, Y1)})`);
        lb.textContent = `(${fmt(x, 1)}; ${fmt(y, 1)})`; });
    });
    k.on("marcar", (t, e) => {
      const f = curveAt(t + 0.01), x = parseFloat(String(e.text || "1").replace(",", ".")), y = f.fn(x);
      if (!Number.isFinite(y)) return;
      const g = k.svg(k.mid, `<g><path class="dl" d="M${sx(x)},${y0} L${sx(x)},${sy(y)} L${x0},${sy(y)}" fill="none" stroke="#3a3440" stroke-width="4" stroke-dasharray="10 8"/><circle cx="${sx(x)}" cy="${sy(y)}" r="13" fill="${f.col}" ${ink(3)}/>${D.text(sx(x) + 20, sy(y) - 24, 36, `(${fmt(x)}; ${fmt(y)})`, { fill: "#1e1b26", font: "Arial, sans-serif", anchor: "start", extra: 'stroke="#fbf8ef" stroke-width="6"' })}</g>`);
      k.pop(g, t, 0.4, 0.6);
    });
    k.on("area", (t) => {
      const f = curveAt(t + 0.01), [a, b] = P.area || [0, 2];
      let d = `M${sx(a)},${y0}`; for (let i = 0; i <= 80; i++) { const x = a + (i / 80) * (b - a), y = f.fn(x); d += ` L${sx(x)},${clamp(sy(Number.isFinite(y) ? y : 0), Y0, Y1)}`; } d += ` L${sx(b)},${y0} Z`;
      const ar = k.svg(plot, `<path d="${d}" fill="${f.col}" opacity="0.3"/>`);
      plot.insertBefore(ar, plot.firstChild);
      k.write(ar, t, 1.2, sx(a) - 5, Y0 - 400, sx(b) - sx(a) + 10, Y1 - Y0 + 800);
      let s = 0; for (let i = 0; i < 400; i++) { const x = a + ((i + 0.5) / 400) * (b - a); s += (f.fn(x) || 0) * ((b - a) / 400); }
      const lab = k.tex(k.mid, (sx(a) + sx(b)) / 2, Math.min(Y1 - 40, y0 - 60), `\\int_{${fmt(a)}}^{${fmt(b)}} = ${fmt(s)}`, { w: 400, h: 90, size: 42, color: "#1e1b26" });
      k.tl.set(lab, { opacity: 0 }, 0); k.writeTex(lab, t + 1.1, 0.5);
    });
    k.on("tangente", (t) => {
      const f = curveAt(t + 0.01), g = k.svg(k.mid, `<g opacity="0"><path class="tl" stroke="#1e1b26" stroke-width="5" stroke-dasharray="14 8"/><circle class="tp" r="11" fill="#ffd64a" ${ink(3)}/><text class="tm" font-size="34" font-family="Arial, sans-serif" font-weight="700" fill="#1e1b26" stroke="#fbf8ef" stroke-width="6" paint-order="stroke"></text></g>`);
      k.frame((tt) => { if (tt < t || tt > t + 4.5) { g.setAttribute("opacity", 0); return; } g.setAttribute("opacity", 1);
        const u = clamp((tt - t) / 3.6, 0, 1), x = xr[0] + (0.15 + 0.7 * u) * (xr[1] - xr[0]), h = 1e-3 * (xr[1] - xr[0]);
        const y = f.fn(x), m = (f.fn(x + h) - f.fn(x - h)) / (2 * h); if (!Number.isFinite(y) || !Number.isFinite(m)) return;
        const dx = (xr[1] - xr[0]) * 0.22;
        g.querySelector(".tl").setAttribute("d", `M${sx(x - dx)},${sy(y - m * dx)} L${sx(x + dx)},${sy(y + m * dx)}`);
        g.querySelector(".tp").setAttribute("cx", sx(x)); g.querySelector(".tp").setAttribute("cy", sy(y));
        const tm = g.querySelector(".tm"); tm.setAttribute("x", sx(x) + 24); tm.setAttribute("y", clamp(sy(y) + 50, Y0 + 30, Y1)); tm.textContent = `inclinação ${fmt(m, 1)}`; });
    });
  };

  // ── geometria: Pitágoras (quadrados nos lados), círculo (π: a roda gira e mede), soma dos ângulos ───────────
  R.geometria = (k) => {
    paper(k, 560, 110, 1360, 790);
    const P = k.P, tipo = P.tipo || "pitagoras";
    const has = (n) => k.has(n), first = (n) => (k.events.find((e) => e.do === n) || {}).t;
    const tBuild = first("construir") ?? k.t0 + 0.4;
    if (tipo === "pitagoras") {
      const a = +P.a || 3, b = +P.b || 4, c = Math.hypot(a, b), u = Math.min(52, 300 / Math.max(a, b)), C = [930, 560];
      const A = [C[0], C[1] - a * u], B = [C[0] + b * u, C[1]];
      const tri = k.svg(k.mid, `<path d="M${A[0]},${A[1]} L${C[0]},${C[1]} L${B[0]},${B[1]} Z" fill="#fff3c8" stroke="#1e1b26" stroke-width="6" stroke-linejoin="round"/>`);
      k.draw(tri, tBuild, 1.2);
      const ra = k.svg(k.mid, `<path d="M${C[0]},${C[1] - 30} L${C[0] + 30},${C[1] - 30} L${C[0] + 30},${C[1]}" fill="none" ${ink(4)}/>`); k.show(ra, tBuild + 1.1);
      const lab = (x, y, s) => { const n = k.svg(k.mid, D.text(x, y, 52, s, { fill: "#1e1b26", font: "Georgia, serif", extra: 'font-style="italic"' })); k.show(n, tBuild + 1.2); };
      lab(C[0] + 24, (A[1] + C[1]) / 2 + 30, "a"); lab((C[0] + B[0]) / 2 - 10, C[1] - 14, "b"); lab((A[0] + B[0]) / 2 - 6, (A[1] + B[1]) / 2 + 40, "c");
      // quadrados: a à esquerda, b embaixo, c para fora da hipotenusa
      const nx = (B[1] - A[1]) / c / u, ny = -(B[0] - A[0]) / c / u;   // normal unitária para fora (cima-direita)
      const sq = [[[C[0], A[1]], [C[0], C[1]], [C[0] - a * u, C[1]], [C[0] - a * u, A[1]], "#f3a6a6", a * a],
                  [[C[0], C[1]], [B[0], C[1]], [B[0], C[1] + b * u], [C[0], C[1] + b * u], "#a6c8f3", b * b],
                  [A, B, [B[0] + nx * c * u, B[1] + ny * c * u], [A[0] + nx * c * u, A[1] + ny * c * u], "#b6e3a8", a * a + b * b]];
      const tq = first("quadrados");
      sq.forEach(([p, q, r2, s2, col, area], i) => {
        const g = k.svg(k.mid, `<g><path d="M${p.join(",")} L${q.join(",")} L${r2.join(",")} L${s2.join(",")}Z" fill="${col}" opacity="0.85" ${ink(4)}/>${D.text((p[0] + r2[0]) / 2, (p[1] + r2[1]) / 2 + 22, 64, String(Math.round(area * 100) / 100).replace(".", ","), { fill: "#1e1b26", font: "Georgia, serif" })}</g>`);
        k.mid.insertBefore(g, tri);
        if (tq != null) k.pop(g, tq + i * 0.45, 0.5, 0.2); else g.style.opacity = 0;
      });
      k.on("somar", (t) => { const fo = k.tex(k.mid, 960, 160, `${a}^2 + ${b}^2 = c^2 \\;\\Rightarrow\\; ${a * a} + ${b * b} = ${fmt(c * c)} \\;\\Rightarrow\\; c = ${fmt(c)}`, { w: 820, h: 100, size: 44, color: "#1e1b26" });
        k.tl.set(fo, { opacity: 0 }, 0); k.writeTex(fo, t); sparkles(k, k.mid, 960, 180, t + 1, 10, 5); });
    } else if (tipo === "circulo") {
      const r = 100, Cy = 560, X0 = 700, ground = Cy + r;
      k.svg(k.mid, `<path d="M590,${ground} L1340,${ground}" ${ink(4)}/>`);
      const rollT = first("pi");
      const wheel = k.svg(k.mid, `<g><circle cx="0" cy="0" r="${r}" fill="#ffe9a8" fill-opacity="0.6" stroke="#1e1b26" stroke-width="6"/><circle class="dot" cx="0" cy="${r}" r="11" fill="#d8202f" ${ink(2)}/><path class="dia" d="M${-r},0 L${r},0" stroke="#2f6fd0" stroke-width="6" opacity="0"/><circle cx="0" cy="0" r="6" fill="#1e1b26"/></g>`);
      const circ = wheel.querySelector("circle");
      k.draw(circ, tBuild, 1.2);
      const trace = k.svg(k.mid, `<path d="M${X0},${ground}" stroke="#d8202f" stroke-width="8" stroke-linecap="round" fill="none"/>`);
      const marks = k.svg(k.mid, "<g></g>");
      for (let i = 1; i <= 3; i++) { const m = k.svg(marks, `<g opacity="0"><path d="M${X0 + i * 2 * r},${ground - 16} L${X0 + i * 2 * r},${ground + 16}" ${ink(4)}/>${D.text(X0 + i * 2 * r - r, ground + 56, 40, i + "d", { fill: "#2f6fd0", font: "Georgia, serif" })}</g>`);
        if (rollT != null) k.tl.to(m, { opacity: 1, duration: 0.2 }, rollT + 0.2 + (i * 2 * r) / (Math.PI * 2 * r) * 3.2); }
      k.frame((tt) => { const u = rollT == null ? 0 : clamp((tt - rollT) / 3.2, 0, 1), dist = u * Math.PI * 2 * r;
        wheel.setAttribute("transform", `translate(${X0 + dist},${Cy}) rotate(${(dist / r) * 180 / Math.PI})`);
        trace.setAttribute("d", `M${X0},${ground} L${X0 + dist},${ground}`); });
      k.on("diametro", (t) => { const d = wheel.querySelector(".dia"); k.tl.to(d, { opacity: 1, duration: 0.3 }, t);
        const lb = k.svg(k.mid, D.text(X0, Cy - 20, 44, "d", { fill: "#2f6fd0", font: "Georgia, serif", extra: 'font-style="italic"' })); k.show(lb, t + 0.2); k.hide(lb, (rollT ?? t + 3) - 0.1); });
      k.on("pi", (t) => { const fo = k.tex(k.mid, 960, 200, "\\text{circunferência} = \\pi \\cdot d \\approx 3{,}14\\, d", { w: 820, h: 100, size: 50, color: "#1e1b26" });
        k.tl.set(fo, { opacity: 0 }, 0); k.writeTex(fo, t + 3.3); });
    } else {   // ângulos: os três cantos se juntam numa reta
      const T = [[700, 600], [1240, 600], [1010, 260]], cols = ["#d8402f", "#2f6fd0", "#2f9a5a"];
      const tri = k.svg(k.mid, `<path d="M${T.map((p) => p.join(",")).join(" L")} Z" fill="#fff3c8" stroke="#1e1b26" stroke-width="6" stroke-linejoin="round"/>`);
      k.draw(tri, tBuild, 1.2);
      const angAt = (i) => { const p = T[i], q = T[(i + 1) % 3], r2 = T[(i + 2) % 3]; return [Math.atan2(q[1] - p[1], q[0] - p[0]), Math.atan2(r2[1] - p[1], r2[0] - p[0])]; };
      const base = [960, 735], tA = first("angulos");
      k.svg(k.mid, `<path d="M640,${base[1]} L1280,${base[1]}" stroke="#1e1b26" stroke-width="5" stroke-dasharray="12 10" opacity="0.6"/>`);
      let acc = Math.PI;   // vão se encaixando da esquerda (π) para a direita (0)
      [0, 1, 2].forEach((i) => {
        let [a1, a2] = angAt(i); let sw = a2 - a1; while (sw > Math.PI) sw -= 2 * Math.PI; while (sw < -Math.PI) sw += 2 * Math.PI;
        const R2 = 110, lo = Math.min(0, sw), hi = Math.max(0, sw);
        const wedge = k.svg(k.mid, `<g><path d="M0,0 L${R2 * Math.cos(lo)},${R2 * Math.sin(lo)} A${R2},${R2} 0 0 1 ${R2 * Math.cos(hi)},${R2 * Math.sin(hi)} Z" fill="${cols[i]}" opacity="0.85" ${ink(3)}/></g>`);
        const rot0 = (a1 * 180) / Math.PI;
        const target = sw > 0 ? -acc : -acc + Math.abs(sw);   // ocupa [-acc, -acc + |sw|] no semicírculo de cima
        acc -= Math.abs(sw);
        k.tl.set(wedge, { x: T[i][0], y: T[i][1], rotation: rot0 }, 0);
        k.show(wedge, tBuild + 1.2, 0.3);
        if (tA != null) k.tl.to(wedge, { x: base[0], y: base[1], rotation: (target * 180) / Math.PI, duration: 1, ease: "power2.inOut" }, tA + i * 0.35);
      });
      if (tA != null) { const fo = k.tex(k.mid, 960, 175, "\\alpha + \\beta + \\gamma = 180^\\circ", { w: 700, h: 90, size: 52, color: "#1e1b26" }); k.tl.set(fo, { opacity: 0 }, 0); k.writeTex(fo, tA + 1.6); }
    }
  };
})();
