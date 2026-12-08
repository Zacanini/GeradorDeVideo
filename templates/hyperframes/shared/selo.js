/* Selo do Universo Palito: assinatura fixa no fim de todo vídeo do zero do canal.

   Uso:  const selo = Selo(document.body, V.selo, { top: 230, width: 1080 });  ...  selo.render(t)
   V.selo = { t0, personas: [{canal, acessorios, cor, energia}, ...5], canal } (montado em mapform.selo_data).
   Entra em t0 (quando a fala diz "Universo Palito") e fica até o fim: cartão escuro com borda nas cores dos 5
   Palitos, "UNIVERSO PALITO" e os 5 bonecos pequenos; o Palito do vídeo fica um pouco maior e acena.
   Precisa de guide.js carregado antes. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const back = (u) => { const c = 1.9; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };
  const ACT = { ciencia: "point", historia: "wave", filosofia: "think", tecnologia: "cheer", curiosidades: "present" };

  window.Selo = function (parent, data, o = {}) {
    if (!data || !data.personas || !data.personas.length) return { render() {}, el: null };
    const W = o.width || 1080, top = o.top == null ? 230 : o.top;
    const el = document.createElement("div");
    el.className = "selo-pu";
    const grad = data.personas.map((p) => p.cor).join(", ");
    el.style.cssText = `position:absolute;left:50%;top:${top}px;z-index:40;pointer-events:none;opacity:0;
      transform:translateX(-50%);padding:4px;border-radius:44px;background:linear-gradient(90deg, ${grad});
      box-shadow:0 14px 40px rgba(0,0,0,.55);font-family:"Noto Sans","DejaVu Sans",sans-serif`;
    const inner = document.createElement("div");
    inner.style.cssText = `display:flex;align-items:center;gap:22px;padding:14px 34px 14px 22px;border-radius:40px;
      background:linear-gradient(180deg,#151a3a,#0b0e22)`;
    const svg = document.createElementNS(NS, "svg");
    svg.setAttribute("width", 360); svg.setAttribute("height", 170); svg.setAttribute("viewBox", "0 0 360 170");
    const txt = document.createElement("div");
    txt.style.cssText = "color:#fff;line-height:.92;text-align:left;white-space:nowrap";
    txt.innerHTML = `<div style="font-weight:800;font-size:30px;letter-spacing:9px;color:#ffd84a">UNIVERSO</div>
      <div style="font-weight:900;font-size:78px;letter-spacing:1px;text-shadow:0 0 18px rgba(130,150,255,.5)">PALITO</div>`;
    inner.appendChild(svg); inner.appendChild(txt); el.appendChild(inner); parent.appendChild(el);

    // os 5 Palitos em fila, pés na base do cartão; o do vídeo um pouco maior
    const figs = data.personas.map((p, i) => {
      const lay = document.createElementNS(NS, "g"); svg.appendChild(lay);
      const main = p.canal === data.canal, s = main ? 1.0 : 0.82;
      const g = window.Guide(lay, { home: { x: 0, y: 0, s }, beats: [{ t: 0, act: main ? "wave" : (ACT[p.canal] || "idle"), hold: 999, fx: false }],
        persona: p, mouth: () => 0.3, mood: () => ({ name: "happy", prev: null, since: -9 }) });
      lay.setAttribute("transform", `translate(${40 + i * 70},${main ? 166 : 160})`);
      return { g, lay, main };
    });

    const t0 = data.t0 || 0;
    return {
      el,
      render(t) {
        const u = clamp((t - t0) / 0.55, 0, 1);
        el.style.opacity = u;
        const k = u > 0 ? back(u) : 0;
        el.style.transform = `translateX(-50%) translateY(${(1 - u) * -40}px) scale(${0.7 + 0.3 * k})`;
        if (u > 0) figs.forEach((f, i) => f.g.render(Math.max(0, t - t0 - i * 0.08)));
      },
    };
  };
})();
