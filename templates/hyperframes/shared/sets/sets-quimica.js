/* Cenários de química: tabela periódica, átomo de Bohr, molécula, reação balanceada, estados da matéria (ver sets.js). */
(function () {
  const R = window.Sets.REG, D = window.Sets.D;
  const ink = D.ink;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const first = (k, n) => (k.events.find((e) => e.do === n) || {}).t;

  // ── dados: símbolo | nome | massa | categoria (a alcalinos, t alcalino-terrosos, m transição, p outros metais,
  //    s semimetais, n não metais, h halogênios, g gases nobres, l lantanídeos, c actinídeos) ──────────────────────
  const EL = ("H|Hidrogênio|1.008|n,He|Hélio|4.003|g,Li|Lítio|6.94|a,Be|Berílio|9.012|t,B|Boro|10.81|s,C|Carbono|12.01|n,N|Nitrogênio|14.01|n," +
    "O|Oxigênio|16.00|n,F|Flúor|19.00|h,Ne|Neônio|20.18|g,Na|Sódio|22.99|a,Mg|Magnésio|24.31|t,Al|Alumínio|26.98|p,Si|Silício|28.09|s," +
    "P|Fósforo|30.97|n,S|Enxofre|32.06|n,Cl|Cloro|35.45|h,Ar|Argônio|39.95|g,K|Potássio|39.10|a,Ca|Cálcio|40.08|t,Sc|Escândio|44.96|m," +
    "Ti|Titânio|47.87|m,V|Vanádio|50.94|m,Cr|Cromo|52.00|m,Mn|Manganês|54.94|m,Fe|Ferro|55.85|m,Co|Cobalto|58.93|m,Ni|Níquel|58.69|m," +
    "Cu|Cobre|63.55|m,Zn|Zinco|65.38|m,Ga|Gálio|69.72|p,Ge|Germânio|72.63|s,As|Arsênio|74.92|s,Se|Selênio|78.97|n,Br|Bromo|79.90|h," +
    "Kr|Criptônio|83.80|g,Rb|Rubídio|85.47|a,Sr|Estrôncio|87.62|t,Y|Ítrio|88.91|m,Zr|Zircônio|91.22|m,Nb|Nióbio|92.91|m," +
    "Mo|Molibdênio|95.95|m,Tc|Tecnécio|98|m,Ru|Rutênio|101.1|m,Rh|Ródio|102.9|m,Pd|Paládio|106.4|m,Ag|Prata|107.9|m,Cd|Cádmio|112.4|m," +
    "In|Índio|114.8|p,Sn|Estanho|118.7|p,Sb|Antimônio|121.8|s,Te|Telúrio|127.6|s,I|Iodo|126.9|h,Xe|Xenônio|131.3|g,Cs|Césio|132.9|a," +
    "Ba|Bário|137.3|t,La|Lantânio|138.9|l,Ce|Cério|140.1|l,Pr|Praseodímio|140.9|l,Nd|Neodímio|144.2|l,Pm|Promécio|145|l," +
    "Sm|Samário|150.4|l,Eu|Európio|152.0|l,Gd|Gadolínio|157.3|l,Tb|Térbio|158.9|l,Dy|Disprósio|162.5|l,Ho|Hólmio|164.9|l," +
    "Er|Érbio|167.3|l,Tm|Túlio|168.9|l,Yb|Itérbio|173.0|l,Lu|Lutécio|175.0|l,Hf|Háfnio|178.5|m,Ta|Tântalo|180.9|m,W|Tungstênio|183.8|m," +
    "Re|Rênio|186.2|m,Os|Ósmio|190.2|m,Ir|Irídio|192.2|m,Pt|Platina|195.1|m,Au|Ouro|197.0|m,Hg|Mercúrio|200.6|m,Tl|Tálio|204.4|p," +
    "Pb|Chumbo|207.2|p,Bi|Bismuto|209.0|p,Po|Polônio|209|p,At|Astato|210|h,Rn|Radônio|222|g,Fr|Frâncio|223|a,Ra|Rádio|226|t," +
    "Ac|Actínio|227|c,Th|Tório|232.0|c,Pa|Protactínio|231.0|c,U|Urânio|238.0|c,Np|Netúnio|237|c,Pu|Plutônio|244|c,Am|Amerício|243|c," +
    "Cm|Cúrio|247|c,Bk|Berquélio|247|c,Cf|Califórnio|251|c,Es|Einstênio|252|c,Fm|Férmio|257|c,Md|Mendelévio|258|c,No|Nobélio|259|c," +
    "Lr|Laurêncio|266|c,Rf|Rutherfórdio|267|m,Db|Dúbnio|268|m,Sg|Seabórgio|269|m,Bh|Bóhrio|270|m,Hs|Hássio|277|m,Mt|Meitnério|278|m," +
    "Ds|Darmstádtio|281|m,Rg|Roentgênio|282|m,Cn|Copernício|285|m,Nh|Nihônio|286|p,Fl|Fleróvio|289|p,Mc|Moscóvio|290|p," +
    "Lv|Livermório|293|p,Ts|Tenesso|294|h,Og|Oganessônio|294|g").split(",").map((r, i) => { const [s, n, m, c] = r.split("|"); return { z: i + 1, s, n, m, c }; });
  const BY = Object.fromEntries(EL.map((e) => [e.s, e]));
  const CAT = { a: ["#f3a46a", "alcalinos"], t: ["#f3d46a", "alcalino-terrosos"], m: ["#f3c0c0", "transicao"], p: ["#b8d8c8", "outros metais"],
                s: ["#c8d8a0", "semimetais"], n: ["#a8e0f0", "nao metais"], h: ["#c8f0a0", "halogenios"], g: ["#d8c0f0", "gases nobres"],
                l: ["#f0c8e8", "lantanideos"], c: ["#e8b8d0", "actinideos"] };
  function pos(z) {   // [coluna 1..18, linha 1..7; 9 = lantanídeos, 10 = actinídeos]
    if (z === 1) return [1, 1]; if (z === 2) return [18, 1];
    const per = [[3, 10, 2], [11, 18, 3], [19, 36, 4], [37, 54, 5], [55, 86, 6], [87, 118, 7]];
    for (const [a, b, row] of per) {
      if (z < a || z > b) continue;
      const i = z - a;
      if (row <= 3) return i < 2 ? [i + 1, row] : [i + 11, row];
      if (row <= 5) return [i + 1, row];
      if (i < 2) return [i + 1, row];
      if (i < 17 && z !== 71 && z !== 103 && i >= 2 && i <= 16) return [3 + (i - 2), row === 6 ? 9 : 10];
      return [i - 14 + 1, row];
    }
    return [1, 1];
  }
  window.Sets.elements = EL;
  const CPK = { H: "#f2f2f2", C: "#3a3a42", O: "#e8402f", N: "#3a6fd8", Cl: "#3fb84a", Na: "#9a5ad8", S: "#f3d43a", F: "#8fe06a", P: "#f39a3a", K: "#8a4ad8", Ca: "#7a7a80", Fe: "#c87a3a" };
  const RAD = (s) => (s === "H" ? 24 : s === "Na" || s === "K" ? 44 : s === "Cl" ? 40 : 34);
  const atomSvg = (s, r = RAD(s)) => `<circle r="${r}" fill="${CPK[s] || "#b0b0b8"}" ${ink(3)}/><circle cx="${-r * 0.35}" cy="${-r * 0.35}" r="${r * 0.3}" fill="#fff" opacity="0.45"/>` +
    D.text(0, r * 0.36, r * 0.95, s, { fill: s === "H" ? "#1e1b26" : "#fff", font: "Arial, sans-serif" });

  // moléculas em 2D: átomos [símbolo, x, y] (unidade ~ comprimento de ligação) e ligações [i, j, ordem]
  const MOL = {
    H2O: [[["O", 0, 0], ["H", -0.8, 0.6], ["H", 0.8, 0.6]], [[0, 1, 1], [0, 2, 1]], "água"],
    CO2: [[["C", 0, 0], ["O", -1.25, 0], ["O", 1.25, 0]], [[0, 1, 2], [0, 2, 2]], "gás carbônico"],
    CH4: [[["C", 0, 0], ["H", 0, -1.05], ["H", 1.05, 0], ["H", 0, 1.05], ["H", -1.05, 0]], [[0, 1, 1], [0, 2, 1], [0, 3, 1], [0, 4, 1]], "metano"],
    O2: [[["O", -0.62, 0], ["O", 0.62, 0]], [[0, 1, 2]], "oxigênio"],
    N2: [[["N", -0.6, 0], ["N", 0.6, 0]], [[0, 1, 3]], "nitrogênio"],
    H2: [[["H", -0.42, 0], ["H", 0.42, 0]], [[0, 1, 1]], "hidrogênio"],
    NH3: [[["N", 0, 0], ["H", -0.95, 0.55], ["H", 0.95, 0.55], ["H", 0, -1.05]], [[0, 1, 1], [0, 2, 1], [0, 3, 1]], "amônia"],
    HCl: [[["H", -0.7, 0], ["Cl", 0.55, 0]], [[0, 1, 1]], "ácido clorídrico"],
    NaCl: [[["Na", -0.75, 0], ["Cl", 0.75, 0]], [[0, 1, 0]], "cloreto de sódio (sal)"],
    O3: [[["O", 0, -0.45], ["O", -1.05, 0.4], ["O", 1.05, 0.4]], [[0, 1, 2], [0, 2, 1]], "ozônio"],
    C2H6O: [[["C", -1, 0], ["C", 0.4, 0], ["O", 1.6, 0], ["H", -1.9, 0.35], ["H", -1.15, -1], ["H", -1.15, 1], ["H", 0.4, 1.05], ["H", 0.4, -1.05], ["H", 2.3, -0.6]],
            [[0, 1, 1], [1, 2, 1], [0, 3, 1], [0, 4, 1], [0, 5, 1], [1, 6, 1], [1, 7, 1], [2, 8, 1]], "etanol"],
    C6H6: [[...Array.from({ length: 6 }, (_, i) => ["C", 1.2 * Math.cos((i * Math.PI) / 3), 1.2 * Math.sin((i * Math.PI) / 3)]),
             ...Array.from({ length: 6 }, (_, i) => ["H", 2.15 * Math.cos((i * Math.PI) / 3), 2.15 * Math.sin((i * Math.PI) / 3)])],
            [...Array.from({ length: 6 }, (_, i) => [i, (i + 1) % 6, i % 2 ? 1 : 2]), ...Array.from({ length: 6 }, (_, i) => [i, i + 6, 1])], "benzeno"],
  };
  window.Sets.molecules = MOL;
  const parseFormula = (f) => { const out = []; String(f).replace(/([A-Z][a-z]?)(\d*)/g, (_, s, n) => { for (let i = 0; i < (+n || 1); i++) out.push(s); }); return out; };
  const texFormula = (f) => String(f).replace(/([A-Za-z\)])(\d+)/g, "$1_{$2}");
  function lab(k, top = "#e6eef0", bot = "#d0dde2") {
    k.sky([top, bot], "#7a8a92", 860);
    k.svg(k.back, `<defs><linearGradient id="${k.s.id}-w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bot}"/></linearGradient></defs><rect x="-300" y="-300" width="2520" height="1160" fill="url(#${k.s.id}-w)"/><rect x="-300" y="860" width="2520" height="500" fill="#7a8a92"/><path d="M-300,860 L2220,860" ${ink(3)}/>` +
      [[300, 330], [1650, 300]].map(([x, y]) => `<rect x="${x - 120}" y="${y}" width="240" height="14" fill="#7a5233" ${ink(3)}/>` + [0, 1, 2].map((j) => `<path d="M${x - 90 + j * 70},${y} l-14,-56 h40 l-14,56Z" fill="${["#9fd8b0", "#f3c26a", "#c7a8f0"][j]}" opacity="0.85" ${ink(2)}/>`).join("")).join(""));
  }

  // ── tabela periódica: 118 elementos por família; destaca um elemento com cartão; acende famílias ──────────────
  R["tabela-periodica"] = (k) => {
    lab(k, "#22283a", "#1a1f2e");
    const CW = 46, CH = 54, X0 = 546, Y0 = 120, cells = {};
    const xy = (z) => { const [c, r] = pos(z); return [X0 + (c - 1) * CW, Y0 + (r > 7 ? r - 1.6 : r - 1) * CH]; };
    const grid = k.svg(k.mid, "<g></g>");
    EL.forEach((e) => { const [x, y] = xy(e.z), col = CAT[e.c][0];
      const g = k.svg(grid, `<g><rect x="${x + 2}" y="${y + 2}" width="${CW - 4}" height="${CH - 4}" rx="5" fill="${col}" stroke="#1e1b26" stroke-width="2"/>` +
        `<text x="${x + 6}" y="${y + 16}" font-size="11" font-family="Arial, sans-serif" fill="#1e1b26">${e.z}</text>` +
        `<text x="${x + CW / 2}" y="${y + 41}" font-size="22" font-weight="700" text-anchor="middle" font-family="Arial, sans-serif" fill="#1e1b26">${e.s}</text></g>`);
      cells[e.s] = { g, x: x + CW / 2, y: y + CH / 2, e }; });
    k.tl.fromTo(grid.children, { opacity: 0, scale: 0.4, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, duration: 0.25, stagger: 0.006, ease: "back.out(2)" }, k.t0 + 0.2);
    k.on("destacar", (t, e) => {
      const c = cells[(e.text || "C").trim()] || cells.C, el = c.e, col = CAT[el.c][0];
      k.tl.to(grid.children, { opacity: 0.35, duration: 0.3 }, t);
      k.tl.to(c.g, { opacity: 1, duration: 0.2 }, t);
      k.tl.fromTo(c.g, { scale: 1, transformOrigin: "50% 50%" }, { scale: 1.6, duration: 0.25, yoyo: true, repeat: 1, ease: "power2.out" }, t);
      const card = k.svg(k.mid, `<g><rect x="1110" y="600" width="270" height="230" rx="14" fill="${col}" stroke="#1e1b26" stroke-width="5"/>` +
        `<text x="1130" y="645" font-size="34" font-family="Arial, sans-serif" font-weight="700" fill="#1e1b26">${el.z}</text>` +
        `<text x="1245" y="735" font-size="96" text-anchor="middle" font-family="Arial, sans-serif" font-weight="700" fill="#1e1b26">${el.s}</text>` +
        `<text x="1245" y="785" font-size="34" text-anchor="middle" font-family="Arial, sans-serif" fill="#1e1b26">${el.n}</text>` +
        `<text x="1245" y="818" font-size="26" text-anchor="middle" font-family="Arial, sans-serif" fill="#3a3440">${String(el.m).replace(".", ",")} u</text></g>`);
      const line = k.svg(k.mid, `<path d="M${c.x},${c.y} L1245,600" stroke="#ffe27a" stroke-width="4" stroke-dasharray="8 6" fill="none"/>`);
      k.draw(line, t + 0.15, 0.4); k.pop(card, t + 0.3, 0.45, 0.3);
      k.hide(card, Math.min(k.t1 - 0.3, t + 3.2)); k.hide(line, Math.min(k.t1 - 0.3, t + 3.2));
      k.tl.to(grid.children, { opacity: 1, duration: 0.3 }, Math.min(k.t1 - 0.3, t + 3.2));
    });
    k.on("grupo", (t, e) => {
      const key = Object.keys(CAT).find((x) => (e.text || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").includes(CAT[x][1].split(" ")[0].slice(0, 6)));
      if (!key) return;
      const pick = Object.values(cells).filter((c) => c.e.c === key).map((c) => c.g), rest = Object.values(cells).filter((c) => c.e.c !== key).map((c) => c.g);
      k.tl.to(rest, { opacity: 0.25, duration: 0.3 }, t);
      k.tl.fromTo(pick, { scale: 1, transformOrigin: "50% 50%" }, { scale: 1.25, duration: 0.2, yoyo: true, repeat: 1, stagger: 0.03 }, t);
      const lb = k.svg(k.mid, D.text(960, 105, 44, (e.text || CAT[key][1]).toUpperCase(), { fill: "#ffe27a", font: "Arial, sans-serif" }));
      k.show(lb, t); k.hide(lb, Math.min(k.t1 - 0.3, t + 3)); k.tl.to(rest, { opacity: 1, duration: 0.3 }, Math.min(k.t1 - 0.3, t + 3));
    });
  };

  // ── átomo de Bohr: núcleo, camadas K L M N, elétrons entrando; salto quântico com fóton; íon ────────────────
  R["atomo-bohr"] = (k) => {
    lab(k, "#141a32", "#1d2546");
    k.svg(k.back, D.stars(60, 9, -200, -100, 2300, 900));
    const el = BY[(k.P.elemento || "C").trim()] || BY.C, Z = Math.min(36, el.z), C = [1110, 450];
    const shells = Z <= 2 ? [Z] : Z <= 10 ? [2, Z - 2] : Z <= 18 ? [2, 8, Z - 10] : Z <= 20 ? [2, 8, 8, Z - 18] : Z === 24 ? [2, 8, 13, 1] : Z === 29 ? [2, 8, 18, 1] : Z <= 30 ? [2, 8, Z - 20 + 8, 2] : [2, 8, 18, Z - 28];
    const RS = shells.map((_, i) => 110 + i * 85);
    const nuc = k.svg(k.mid, `<g>${Array.from({ length: Math.min(14, 2 + Z) }, (_, i) => { const r = k.rng(40 + i); const a = r() * 6.28, d = Math.sqrt(r()) * 34; return `<circle cx="${C[0] + Math.cos(a) * d}" cy="${C[1] + Math.sin(a) * d}" r="16" fill="${i % 2 ? "#e8564a" : "#a9b0c2"}" ${ink(2.5)}/>`; }).join("")}</g>`);
    k.svg(k.mid, D.text(C[0], C[1] + 120, 34, "", { fill: "#fff" }));
    const tC = first(k, "camadas") ?? k.t0 + 0.4;
    const rings = RS.map((r, i) => { const g = k.svg(k.mid, `<g><circle cx="${C[0]}" cy="${C[1]}" r="${r}" fill="none" stroke="#7f9cff" stroke-width="3" opacity="0.7"/>${D.text(C[0] + r + 8, C[1] - 6, 28, "KLMN"[i], { fill: "#9fb4ff", font: "Arial, sans-serif", anchor: "start" })}</g>`);
      k.show(g, tC + i * 0.3); return g; });
    const elec = [];
    shells.forEach((n, i) => { for (let j = 0; j < n; j++) { const e = k.svg(k.mid, `<g opacity="0"><circle r="20" fill="#5aa0ff" opacity="0.3"/><circle r="11" fill="#7fd0ff" ${ink(2.5)}/></g>`);
      elec.push({ e, shell: i, ph: (j / n) * 2 * Math.PI }); k.tl.to(e, { opacity: 1, duration: 0.12 }, tC + 0.4 + elec.length * Math.min(0.12, 2.2 / Z)); } });
    const lbl = k.svg(k.mid, D.text(960, 110, 44, `${el.n} (${el.s}) · Z = ${Z} · ${shells.join("-")}`, { fill: "#fff", font: "Arial, sans-serif" }));
    k.show(lbl, tC + 0.2);
    const outer = elec.filter((q) => q.shell === shells.length - 1).pop(), tJ = first(k, "saltar"), tI = first(k, "ion");
    k.frame((tt) => elec.forEach((q) => { let r = RS[q.shell], extra = 0;
      if (q === outer && tJ != null && tt > tJ) { const d = tt - tJ; extra = d < 0.4 ? (d / 0.4) * 85 : d < 1.3 ? 85 : d < 1.6 ? 85 * (1 - (d - 1.3) / 0.3) : 0; }
      if (q === outer && tI != null && tt > tI) extra += (tt - tI) * 700;
      const a = q.ph + (tt - k.t0) * (1.6 / (q.shell + 1)); q.e.setAttribute("transform", `translate(${C[0] + Math.cos(a) * (r + extra)},${C[1] + Math.sin(a) * (r + extra)})`); }));
    k.on("saltar", (t) => { const ph = k.svg(k.mid, `<path d="M0,0 q15,-20 30,0 t30,0 t30,0 t30,0" fill="none" stroke="#ffe27a" stroke-width="6" opacity="0"/>`);
      k.tl.fromTo(ph, { x: C[0] + RS[RS.length - 1], y: C[1] - 40, opacity: 1 }, { x: C[0] + 700, y: C[1] - 260, opacity: 0, duration: 1, ease: "power1.out", immediateRender: false }, t + 1.55); k.tl.set(ph, { opacity: 0 }, 0);
      const lb = k.svg(k.mid, D.text(C[0] + 320, C[1] - 260, 40, "fóton (luz)", { fill: "#ffe27a", font: "Arial, sans-serif" })); k.show(lb, t + 1.6); k.hide(lb, t + 3.2); });
    k.on("ion", (t) => { const ch = k.svg(k.mid, D.text(C[0] + 60, C[1] - 50, 56, "+", { fill: "#ffe27a", font: "Arial, sans-serif" })); k.pop(ch, t + 0.8);
      k.tl.to(lbl, { opacity: 0, duration: 0.2 }, t + 0.8); const l2 = k.svg(k.mid, D.text(960, 110, 44, `íon ${el.s}⁺ (perdeu um elétron)`, { fill: "#ffe27a", font: "Arial, sans-serif" })); k.show(l2, t + 0.9); });
  };

  // ── molécula: átomos voam e se ligam; ligações acendem; gira em 3D; rótulos ──────────────────────────────────
  R.molecula = (k) => {
    lab(k);
    const key = String(k.P.formula || "H2O").replace(/\s/g, ""), mol = MOL[key] || MOL.H2O, [atoms, bonds, nome] = mol, U = key === "C6H6" ? 105 : 130, C = [1080, 470];
    const tM = first(k, "montar"), tG = first(k, "girar");
    const P2 = atoms.map(([s, x, y]) => [C[0] + x * U, C[1] + y * U]);
    const proj = (i, tt) => { const [, x, y] = atoms[i]; const a = tG == null || tt < tG ? 0 : (tt - tG) * 1.6; return [C[0] + x * U * Math.cos(a), C[1] + y * U, Math.sin(a) * x]; };
    const bG = k.svg(k.mid, "<g></g>"), aG = k.svg(k.mid, "<g></g>");
    const bl = bonds.map(([i, j, o]) => k.svg(bG, `<g>${Array.from({ length: Math.max(1, o) }, () => `<path stroke="${o === 0 ? "#9a5ad8" : "#4a4a52"}" stroke-width="10" stroke-linecap="round" ${o === 0 ? 'stroke-dasharray="6 10"' : ""}/>`).join("")}</g>`));
    const an = atoms.map(([s]) => k.svg(aG, `<g>${atomSvg(s)}</g>`));
    k.frame((tt) => {
      const pts = atoms.map((_, i) => proj(i, tt));
      bl.forEach((g, b) => { const [i, j, o] = bonds[b], p = pts[i], q = pts[j], L = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, nx = -(q[1] - p[1]) / L, ny = (q[0] - p[0]) / L;
        [...g.children].forEach((ln, m) => { const off = (m - (g.children.length - 1) / 2) * 14; ln.setAttribute("d", `M${p[0] + nx * off},${p[1] + ny * off} L${q[0] + nx * off},${q[1] + ny * off}`); }); });
      an.forEach((g, i) => { g.setAttribute("transform", `translate(${pts[i][0]},${pts[i][1]}) scale(${(1 + 0.12 * pts[i][2]).toFixed(3)})`); });
      [...an].map((g, i) => [g, pts[i][2]]).sort((a, b) => a[1] - b[1]).forEach(([g]) => aG.appendChild(g));
    });
    if (tM != null) {   // montagem: cada átomo chega de longe; ligações aparecem depois
      const Rn = k.rng(5);
      an.forEach((g, i) => { const a = Rn() * 6.28; k.tl.fromTo(g.firstElementChild ? g : g, { opacity: 0 }, { opacity: 1, duration: 0.15 }, tM + i * 0.12);
        const inner = g.children; k.tl.fromTo(inner, { x: Math.cos(a) * 500, y: Math.sin(a) * 400 }, { x: 0, y: 0, duration: 0.7, ease: "power3.out" }, tM + i * 0.12); });
      bl.forEach((g, b) => k.tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: 0.25 }, tM + atoms.length * 0.12 + 0.4 + b * 0.05));
    }
    k.on("ligacoes", (t) => bl.forEach((g, b) => { k.tl.to(g.children, { attr: { stroke: "#ffd64a" }, duration: 0.2 }, t + b * 0.08); k.tl.to(g.children, { attr: { stroke: "#4a4a52" }, duration: 0.4 }, t + 1.6 + b * 0.05); }));
    k.on("rotular", (t) => { const fo = k.tex(k.mid, C[0], 140, `\\mathrm{${texFormula(key)}}\\;\\text{— ${nome}}`, { w: 760, h: 100, size: 54, color: "#1e1b26" }); k.tl.set(fo, { opacity: 0 }, 0); k.writeTex(fo, t); });
  };

  // ── reação: equação, átomos que se soltam e se rearranjam, contagem dos dois lados (balanceamento) ───────────
  R.reacao = (k) => {
    lab(k);
    const eq = String(k.P.equacao || "2 H2 + O2 -> 2 H2O"), [lhs, rhs] = eq.split(/->|→|=/).map((x) => x.trim());
    const terms = (side) => side.split("+").map((x) => x.trim()).filter(Boolean).map((x) => { const m = x.match(/^(\d*)\s*(.+)$/); return { n: +m[1] || 1, f: m[2].replace(/\s/g, "") }; });
    const L = terms(lhs), Rt = terms(rhs || "");
    const U = 56;
    const layout = (list, x0, x1) => {   // moléculas em colunas por termo; devolve átomos com destino
      const out = [], cols = list.length, wcol = (x1 - x0) / cols;
      list.forEach((tm, c) => { for (let j = 0; j < tm.n; j++) { const cx = x0 + wcol * (c + 0.5), cy = 470 + (j - (tm.n - 1) / 2) * 190;
        const m = MOL[tm.f]; const atoms = m ? m[0].map(([s, x, y]) => [s, cx + x * U, cy + y * U]) : parseFormula(tm.f).map((s, i, arr) => [s, cx + Math.cos((i / arr.length) * 6.28) * 50 * (arr.length > 1), cy + Math.sin((i / arr.length) * 6.28) * 50 * (arr.length > 1)]);
        atoms.forEach((a) => out.push({ s: a[0], x: a[1], y: a[2] })); } });
      return out;
    };
    const A = layout(L, 560, 900), B = layout(Rt, 1060, 1380);
    k.svg(k.mid, `<path d="M915,470 L1035,470 M1035,470 l-22,-14 M1035,470 l-22,14" ${ink(6)} fill="none"/>`);
    const tR = first(k, "reagir"), used = new Set();
    const target = A.map((a) => { const j = B.findIndex((b, i) => !used.has(i) && b.s === a.s); if (j >= 0) used.add(j); return j >= 0 ? B[j] : null; });
    const ghosts = k.svg(k.mid, "<g></g>");
    B.forEach((b) => k.svg(ghosts, `<circle cx="${b.x}" cy="${b.y}" r="${RAD(b.s) * 0.75}" fill="none" stroke="#9aa4ac" stroke-width="3" stroke-dasharray="5 6"/>`));
    A.forEach((a, i) => { const g = k.svg(k.mid, `<g>${atomSvg(a.s, RAD(a.s) * 0.75)}</g>`); k.tl.set(g, { x: a.x, y: a.y }, 0); k.pop(g, k.t0 + 0.3 + i * 0.05, 0.3);
      if (tR != null) { const tg = target[i];
        k.tl.to(g, { y: a.y - 40 - (i % 3) * 25, duration: 0.35, ease: "power2.out" }, tR + 0.4);
        if (tg) k.tl.to(g, { x: tg.x, y: tg.y, duration: 0.8, ease: "power2.inOut" }, tR + 0.8 + (i % 5) * 0.04); else k.tl.to(g, { opacity: 0, duration: 0.4 }, tR + 0.8); } });
    if (tR != null) { k.tl.to(ghosts, { opacity: 0, duration: 0.3 }, tR + 1.6); k.flash(tR + 0.4, "#fff3c0", 0.4, 0.4); }
    k.on("equacao", (t) => { const tx = (side) => side.map((x) => (x.n > 1 ? x.n + "\\," : "") + "\\mathrm{" + texFormula(x.f) + "}").join(" + ");
      const fo = k.tex(k.mid, 960, 150, `${tx(L)} \\;\\longrightarrow\\; ${tx(Rt)}`, { w: 860, h: 110, size: 56, color: "#1e1b26" }); k.tl.set(fo, { opacity: 0 }, 0); k.writeTex(fo, t); });
    k.on("balancear", (t) => {
      const cnt = (list) => list.reduce((m, a) => ((m[a.s] = (m[a.s] || 0) + 1), m), {}), cl = cnt(A), cr = cnt(B), els = [...new Set([...Object.keys(cl), ...Object.keys(cr)])];
      const rows = els.map((s, i) => `<g>${D.text(760, 760 + i * 48, 40, `${s}: ${cl[s] || 0}`, { fill: "#1e1b26", font: "Arial, sans-serif" })}${D.text(1200, 760 + i * 48, 40, `${s}: ${cr[s] || 0}`, { fill: "#1e1b26", font: "Arial, sans-serif" })}${D.text(980, 760 + i * 48, 40, (cl[s] || 0) === (cr[s] || 0) ? "✓" : "✗", { fill: (cl[s] || 0) === (cr[s] || 0) ? "#2f9a5a" : "#d8202f", font: "Arial, sans-serif" })}</g>`).join("");
      const g = k.svg(k.mid, `<g><rect x="660" y="712" width="640" height="${els.length * 48 + 30}" rx="12" fill="#fff" fill-opacity="0.85" ${ink(3)}/>${rows}</g>`);
      k.pop(g, t, 0.45, 0.6);
    });
  };

  // ── estados da matéria: sólido (rede vibrando), líquido, gás; termômetro; aquecer e resfriar ──────────────────
  R.estados = (k) => {
    lab(k, "#eaf0f3", "#d6e2e8");
    const P = k.P, BOX = [780, 260, 1240, 760], N = 36, ST = ["solido", "liquido", "gas"], NAMES = ["SÓLIDO", "LÍQUIDO", "GASOSO"];
    const s0 = Math.max(0, ST.indexOf(P.inicio || "solido"));
    k.svg(k.mid, `<rect x="${BOX[0] - 14}" y="${BOX[1] - 14}" width="${BOX[2] - BOX[0] + 28}" height="${BOX[3] - BOX[1] + 28}" rx="16" fill="#ffffff" fill-opacity="0.55" stroke="#1e1b26" stroke-width="6"/>`);
    const ev = k.events.filter((e) => e.do === "aquecer" || e.do === "resfriar").sort((a, b) => a.t - b.t);
    const stateAt = (tt) => { let s = s0, last = -99, prev = s0; ev.forEach((e) => { if (tt >= e.t) { prev = s; s = clamp(s + (e.do === "aquecer" ? 1 : -1), 0, 2); last = e.t; } }); return { s, prev, u: clamp((tt - last) / 1.4, 0, 1) }; };
    const agit = k.events.filter((e) => e.do === "agitar").map((e) => e.t);
    const pts = Array.from({ length: N }, (_, i) => { const r = k.rng(100 + i); return { i, a: r(), b: r(), c: r(), d: r(), e: k.svg(k.mid, `<circle r="17" fill="#3a86d8" ${ink(2.5)}/>`) }; });
    const W = BOX[2] - BOX[0], H = BOX[3] - BOX[1];
    const tri = (x) => { const m = ((x % 2) + 2) % 2; return m < 1 ? m : 2 - m; };
    const place = (p, s, tt) => {
      const T = tt - k.t0, amp = 1 + agit.filter((x) => tt > x).length * 1.2;
      if (s === 0) { const col = p.i % 6, row = Math.floor(p.i / 6); return [BOX[0] + 80 + col * 60 + 4 * amp * Math.sin(T * 17 + p.a * 9), BOX[3] - 60 - row * 52 + 4 * amp * Math.cos(T * 15 + p.b * 9)]; }
      if (s === 1) { const col = p.i % 9, row = Math.floor(p.i / 9); return [BOX[0] + 40 + col * 47 + 14 * amp * Math.sin(T * 2.4 + p.a * 9) + 10 * Math.sin(T * 0.7 + p.c * 6), BOX[3] - 30 - row * 40 + 8 * amp * Math.cos(T * 2 + p.b * 9)]; }
      return [BOX[0] + 20 + (W - 40) * tri(p.a * 2 + T * (0.35 + p.c * 0.5) * amp), BOX[1] + 20 + (H - 40) * tri(p.b * 2 + T * (0.3 + p.d * 0.5) * amp)];
    };
    const th = k.svg(k.mid, `<g><rect x="1330" y="250" width="44" height="420" rx="22" fill="#fff" ${ink(4)}/><circle cx="1352" cy="700" r="46" fill="#e8402f" ${ink(4)}/><rect class="mer" x="1340" width="24" fill="#e8402f"/></g>`);
    const name = k.svg(k.mid, `<text x="${(BOX[0] + BOX[2]) / 2}" y="220" font-size="56" text-anchor="middle" font-family="Arial, sans-serif" font-weight="700" fill="#1e1b26"></text>`);
    const sub = k.svg(k.mid, D.text((BOX[0] + BOX[2]) / 2, 820, 40, String(P.substancia || "água"), { fill: "#3a3440", font: "Arial, sans-serif" }));
    k.frame((tt) => { const { s, prev, u } = stateAt(tt), e = u * u * (3 - 2 * u);
      pts.forEach((p) => { const a = place(p, prev, tt), b = place(p, s, tt); p.e.setAttribute("cx", (a[0] + (b[0] - a[0]) * e).toFixed(1)); p.e.setAttribute("cy", (a[1] + (b[1] - a[1]) * e).toFixed(1));
        p.e.setAttribute("fill", ["#3a86d8", "#3aa0e8", "#7fc4ff"][s]); });
      const lv = 80 + (prev + (s - prev) * e) * 150, m = th.querySelector(".mer"); m.setAttribute("y", 680 - lv); m.setAttribute("height", lv);
      name.textContent = NAMES[s]; });
  };
})();
