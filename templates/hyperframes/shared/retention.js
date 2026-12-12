/* Papéis de retenção (camada 3): o motor desenha sozinho o que o roteiro marca em `retention` e `scene.roles`.

   Uso:  const ret = Retention(root, V.retention, { W, H, stamp: {x, y}, list: {x, y, w}, hookY, midY, punch: el,
                                                    avoid: (t) => bool });   ...   ret.render(tAbs, fade)
   V.retention (src/studio/retention.py, ms ABSOLUTOS; o wide soma `offset`):
     { accent, total, hook: {lines, t1} | null, stamps: [{t, text}], checklist: {title, items: [{text, t}]} | null,
       cues: [{role, scene, t, end, text, react}] }
   Peças: cartão de conflito (quadro 0), carimbo de data/lugar no canto, lista com ✓ que se acumula, carimbo da finta,
   pergunta ao público (escurece + "?"), regancho (punch + cartão curto), plantio/pagamento (cartão pequeno que volta).
   Todo texto tem base de contraste (cartão claro/escuro) ou contorno: legível sobre clarões e fundos escuros.
   `ret.boxes(add)` entrega as caixas visíveis para a checagem de layout; `ret.stampOn(t)` diz se há carimbo. */
(function () {
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const win = (t, a, b) => clamp((t - a) / Math.max(1e-6, b - a), 0, 1);
  const out3 = (u) => 1 - Math.pow(1 - u, 3);
  const back = (u) => { const c = 1.7; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const mk = (parent, cls, html) => { const e = document.createElement("div"); e.className = cls; if (html != null) e.innerHTML = html; parent.appendChild(e); return e; };
  const vis = (e) => e && parseFloat(e.style.opacity || "0") > 0.5;

  window.Retention = function (parent, data, o = {}) {
    const none = { render() {}, boxes() {}, stampOn: () => false, areas: () => [], listRect: () => null, el: null };
    if (!data) return none;
    const W = o.W || 1080, H = o.H || 1920, k = o.scale || (W > H ? 0.8 : 1);
    const root = mk(parent, "ret");
    root.style.setProperty("--ret-accent", data.accent || "#ff8a1f");
    root.style.setProperty("--ret-k", k);
    const total = (data.total || 0) / 1000;

    // cartão de conflito: quadro 0, duas linhas em versais (branco + cor do canal), encaixado na largura
    let hook = null;
    if (data.hook && data.hook.lines && data.hook.lines.length) {
      const el = mk(root, "ret-hook");
      el.style.top = (o.hookY != null ? o.hookY : H * 0.36) + "px";
      const box = mk(el, "ret-hook-box");
      const lines = data.hook.lines.map((x, i) => mk(box, "ret-hook-l" + (i === data.hook.lines.length - 1 && i > 0 ? " acc" : ""), esc(x)));
      const maxW = W * 0.84;
      lines.forEach((l) => { let fs = 150 * k; l.style.fontSize = fs + "px";
        for (let n = 0; n < 12 && l.scrollWidth > maxW; n++) { fs *= 0.9; l.style.fontSize = fs + "px"; } });
      const f = Math.min(...lines.map((l) => parseFloat(l.style.fontSize)));
      lines.forEach((l) => { l.style.fontSize = f + "px"; });
      hook = { el, t1: data.hook.t1 / 1000 };
    }

    // carimbo de data/lugar no canto (fica até o próximo)
    const stamps = (data.stamps || []).map((s) => ({ t: s.t / 1000, text: s.text }));
    let stampEl = null;
    if (stamps.length) {
      stampEl = mk(root, "ret-stamp", '<span class="dot"></span><span class="tx"></span>');
      const sp = o.stamp || { x: 40, y: 240 };
      if (sp.right != null) stampEl.style.right = sp.right + "px"; else stampEl.style.left = sp.x + "px";
      stampEl.style.top = sp.y + "px";
    }

    // lista com ✓ que se acumula
    let list = null;
    const cl = data.checklist;
    if (cl && cl.items && cl.items.length) {
      const el = mk(root, "ret-list");
      const lp = o.list || { x: 40, y: 310, w: 440 };
      if (lp.right != null) el.style.right = lp.right + "px"; else el.style.left = lp.x + "px";
      el.style.top = lp.y + "px"; el.style.width = lp.w + "px";
      if (cl.title) mk(el, "ret-list-h", esc(cl.title));
      const rows = cl.items.map((it) => {
        const r = mk(el, "ret-row", '<svg viewBox="0 0 30 30"><rect x="2" y="2" width="26" height="26" rx="5"/>' +
          '<path d="M7 16 L13 22 L24 8" pathLength="1"/></svg><span>' + esc(it.text) + "</span>");
        return { el: r, t: it.t / 1000, path: r.querySelector("path") };
      });
      list = { el, rows, t0: rows[0].t - 0.6 };
    }

    // efeitos de cena
    const cues = (data.cues || []).map((c) => ({ ...c, t: c.t / 1000, end: c.end / 1000 }));
    const midY = o.midY != null ? o.midY : H * 0.33;
    cues.forEach((c) => {
      if (c.role === "finta") {
        c.el = mk(root, "ret-finta", '<span>' + esc(c.text || "ERRADO") + "</span>");
        c.el.style.top = midY + "px";
      } else if (c.role === "pergunta_publico") {
        c.dim = mk(root, "ret-dim");
        c.el = mk(root, "ret-ask", '<div class="q">?</div>' + (c.text ? '<div class="tx">' + esc(c.text) + "</div>" : ""));
        c.el.style.top = (o.askY != null ? o.askY : midY - 60 * k) + "px";
      } else if (c.role === "regancho") {
        c.flash = mk(root, "ret-flash");
        if (c.text) { c.el = mk(root, "ret-re", "<span>" + esc(c.text) + "</span>"); c.el.style.top = midY + "px"; }
      } else if (c.role === "plantio" || c.role === "pagamento") {
        c.el = mk(root, "ret-plant " + c.role, '<span class="pin"></span><span>' + esc(c.text) + "</span>");
        const pp = o.plant || { right: 170, y: 250 };
        c.el.style.right = pp.right + "px"; c.el.style.top = pp.y + "px";
      }
    });

    function render(t, fade = 0) {
      const live = 1 - clamp(fade, 0, 1);
      if (hook) {   // já cheio no quadro 0; assenta e sai para cima
        const u = win(t, hook.t1 - 0.28, hook.t1), s = 1.06 - 0.06 * out3(win(t, 0, 0.35));
        hook.el.style.opacity = 1 - u;
        hook.el.style.transform = `translate(-50%, ${-u * 60}px) scale(${s * (1 - 0.12 * u)})`;
      }
      if (stampEl) {
        let cur = null;
        stamps.forEach((s) => { if (s.t <= t + 1e-6) cur = s; });
        const u = cur ? win(t, cur.t + 0.1, cur.t + 0.45) : 0;
        if (cur) stampEl.querySelector(".tx").textContent = cur.text;
        let hide = o.hideStamp ? o.hideStamp(t) : false;
        if (!hide && cur && o.collides && o.collides(stampEl.getBoundingClientRect())) hide = true;   // texto do palco embaixo
        if (o.stampY) stampEl.style.top = o.stampY(t) + "px";   // o template pode mudar a altura (ex.: ano grande no topo)
        stampEl.style.opacity = cur && !hide ? Math.min(1, 0.15 + u) * live : 0;
        stampEl.style.transform = `perspective(600px) rotateX(${(1 - out3(u)) * 90}deg)`;
      }
      if (list) {
        const away = o.avoid ? o.avoid(t) : false;
        let a = win(t, list.t0, list.t0 + 0.35) * live * (away ? 0 : 1);
        if (a > 0 && o.collides && o.collides(list.el.getBoundingClientRect())) a = 0;   // texto do palco embaixo: sai
        if (o.listPulse) {   // tela apertada (vertical): a lista inteira aparece só em volta de cada ✓ novo
          const P = o.listPulse;
          a *= Math.max(0, ...list.rows.map((r) => Math.min(win(t, r.t - 0.75, r.t - 0.45), 1 - win(t, r.t + P, r.t + P + 0.35))));
        }   // sai de cena quando o palco precisa do canto
        list.el.style.opacity = a;
        list.rows.forEach((r, i) => {
          const ui = out3(win(t, r.t - 0.55, r.t - 0.2)), uc = win(t, r.t, r.t + 0.22);
          r.el.style.opacity = ui; r.el.style.display = ui > 0 ? "" : "none";
          r.el.style.transform = `translateX(${(1 - ui) * -40}px)`;
          r.path.style.strokeDashoffset = 1 - uc;
          r.el.classList.toggle("on", uc > 0);
          r.el.classList.toggle("now", t >= r.t && t < r.t + 1.3 && i === list.rows.filter((x) => x.t <= t).length - 1);
        });
      }
      let punch = 1;
      cues.forEach((c) => {
        const on = t >= c.t - 0.3 && t < c.end + 0.4;
        if (c.role === "finta") {
          const u = win(t, c.t, c.t + 0.16), out = win(t, c.end - 0.25, c.end);
          c.el.style.opacity = on ? Math.min(1, u * 3) * (1 - out) : 0;
          const sh = u < 1 ? 0 : Math.sin((t - c.t) * 70) * 6 * (1 - win(t, c.t + 0.16, c.t + 0.4));
          c.el.style.transform = `translate(calc(-50% + ${sh}px), -50%) rotate(-11deg) scale(${2.1 - 1.1 * out3(u)})`;
        } else if (c.role === "pergunta_publico") {
          const u = win(t, c.t, c.t + 0.3), out = win(t, c.end - 0.3, c.end);
          c.dim.style.opacity = on ? 0.42 * u * (1 - out) : 0;
          c.el.style.opacity = on ? u * (1 - out) : 0;
          const q = c.el.querySelector(".q");
          q.style.transform = `scale(${u > 0 ? back(win(t, c.t, c.t + 0.4)) : 0.3}) rotate(${Math.sin((t - c.t) * 3) * 4}deg)`;
        } else if (c.role === "regancho") {
          const p = win(t, c.t - 0.12, c.t + 0.1), r = win(t, c.t + 0.1, c.t + 0.7);
          if (on) punch = Math.max(punch, 1 + 0.10 * p - 0.06 * out3(r) - 0.04 * win(t, c.end - 0.3, c.end));
          c.flash.style.opacity = on ? 0.55 * (p - win(t, c.t + 0.05, c.t + 0.25)) : 0;
          if (c.el) {
            const u = out3(win(t, c.t, c.t + 0.25)), out = win(t, c.end - 0.25, c.end);
            c.el.style.opacity = on ? u * (1 - out) : 0;
            c.el.style.transform = `translate(-50%, -50%) translateX(${(1 - u) * 260}px) skewX(-6deg)`;
          }
        } else if (c.el) {   // plantio / pagamento: entra, fica até o fim da cena (no 1º canto livre de `plantSpots`)
          if (on && o.collides && o.plantSpots) {
            for (const sp of o.plantSpots) {
              c.el.style.right = sp.right + "px"; c.el.style.top = sp.y + "px";
              if (!o.collides(c.el.getBoundingClientRect())) break;
            }
          }
          const u = win(t, c.t, c.t + 0.3), out = win(t, c.end - 0.3, c.end);
          c.el.style.opacity = on ? u * (1 - out) * live : 0;
          const glow = c.role === "pagamento" ? Math.max(0, Math.sin(win(t, c.t, c.t + 1.2) * Math.PI)) : 0;
          c.el.style.transform = `scale(${back(u) * (1 + 0.12 * glow)})`;
          c.el.style.boxShadow = `0 8px 24px rgba(0,0,0,.5), 0 0 ${glow * 40}px var(--ret-accent)`;
        }
      });
      if (o.punch) o.punch.style.scale = punch === 1 ? "" : String(punch);
    }

    return {
      el: root, render,
      stampOn: (t) => stamps.some((s) => s.t <= t + 1e-6),
      listRect: () => (list ? list.el.getBoundingClientRect() : null),
      // retângulos que o carimbo e a lista ocupam em t (para rótulos do mapa desviarem), mesmo antes do render do quadro
      areas(t) {   // (sem pulso: a lista persistente reserva o canto)
        const r = [];
        if (stampEl && stamps.some((s) => s.t <= t + 1e-6) && +stampEl.style.opacity > 0.05) r.push(stampEl.getBoundingClientRect());
        if (list && t >= list.t0 && !(o.avoid && o.avoid(t))) r.push(list.el.getBoundingClientRect());
        return r;
      },
      boxes(add) {   // add(name, el): caixas visíveis para a checagem de sobreposição
        if (hook && vis(hook.el)) add("cartão de conflito", hook.el.querySelector(".ret-hook-box"));
        if (vis(stampEl)) add("carimbo de data", stampEl);
        if (list && vis(list.el)) add("lista de retenção", list.el);
        cues.forEach((c) => {
          if (c.el && vis(c.el)) add({ finta: "carimbo da finta", pergunta_publico: "pergunta ao público", regancho: "regancho",
                                       plantio: "plantio", pagamento: "pagamento" }[c.role], c.role === "finta" ? c.el.firstChild : c.el);
        });
      },
    };
  };
  // nome de caixa do componente: o cartão de conflito e o "?" cobrem o palco de propósito (base de contraste própria)
  window.Retention.overlay = (name) => name === "cartão de conflito" || name === "pergunta ao público" || name === "carimbo da finta" || name === "regancho";
})();
