/* earth.js — câmera sobre a Terra (map-v2): globo ortográfico que vira mapa regional sem corte.

   Uma projeção só (ortográfica) para todas as distâncias: com o raio pequeno é o globo no espaço;
   com o raio grande a curvatura some e vira o mapa da região. Assim o voo globo -> país é contínuo.

   Texturas equiretangulares (plate carrée) em níveis, como mipmaps:
     { id: "<img id>", lonW, latN, ppd }  // ppd = pixels por grau
   O mundo inteiro em níveis grossos e a região do vídeo em níveis finos. Para cada quadro escolhe-se, por
   pixel, o nível mais fino que cobre o ponto sem precisar reduzir mais que 2x (evita serrilhado no movimento).

   Câmera: { lon, lat, R, cx, cy, roll }  R = raio do globo na tela em px (1080 de largura).
   Tudo é função do quadro: nada de estado entre chamadas além do cache das texturas.
*/
(function () {
  const D2R = Math.PI / 180, R2D = 180 / Math.PI;
  const SPACE = [4, 6, 16];

  function makeEarth(levelsSpec, opts) {
    opts = opts || {};
    let levels = null, buf = null, img = null, stars = null;
    const OW = opts.width || 1080, OH = opts.height || 1920;     // tela de saída
    const Q = opts.scale || 1;                                   // fundo em resolução reduzida (0.5 = metade)
    const W = Math.round(OW * Q), H = Math.round(OH * Q);

    function load() {
      levels = levelsSpec.map((L) => {
        const el = document.getElementById(L.id);
        const c = document.createElement("canvas");
        c.width = el.naturalWidth; c.height = el.naturalHeight;
        const x = c.getContext("2d");
        x.drawImage(el, 0, 0);
        const d = x.getImageData(0, 0, c.width, c.height).data;
        return { ...L, w: c.width, h: c.height, d };
      });
      levels.sort((a, b) => b.ppd - a.ppd);          // do mais fino ao mais grosso
      img = new ImageData(W, H);
      buf = new Uint32Array(img.data.buffer);
      stars = new Uint32Array(W * H);
      let s = 1234567;
      const rnd = () => ((s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
      for (let i = 0; i < W * H; i++) {
        const y = (i / W) | 0;
        const g = 1 - y / H * 0.35;
        stars[i] = pack(SPACE[0] * g, SPACE[1] * g, SPACE[2] * g + 6 * (1 - g));
      }
      for (let k = 0; k < 900; k++) {
        const i = (rnd() * W * H) | 0, b = 60 + rnd() * 160;
        stars[i] = pack(b, b, b + 20);
      }
    }

    function pack(r, g, b) { return (255 << 24) | ((b & 255) << 16) | ((g & 255) << 8) | (r & 255); }

    // Escolhe, para a densidade de tela (px por grau), a lista de níveis utilizáveis em ordem.
    function usable(screenPpd) {
      const out = [];
      for (const L of levels) if (L.ppd <= screenPpd * 2 || L === levels[levels.length - 1]) out.push(L);
      // os mais finos que passam do limite de 2x ficam de fora; garante ao menos o mais grosso
      return out.length ? out : [levels[levels.length - 1]];
    }

    function ready() { return levelsSpec.every((L) => { const el = document.getElementById(L.id); return el && el.complete && el.naturalWidth > 0; }); }

    function draw(ctx, cam) {
      if (!levels) { if (!ready()) return; load(); }
      const { lon, lat } = cam, R = cam.R * Q, cx = (cam.cx ?? OW / 2) * Q, cy = (cam.cy ?? OH / 2) * Q;
      const roll = (cam.roll || 0) * D2R, cr = Math.cos(roll), sr = Math.sin(roll);
      const sp0 = Math.sin(lat * D2R), cp0 = Math.cos(lat * D2R);
      const screenPpd = R * D2R;                       // px de tela por grau no centro
      const cand = usable(screenPpd);
      const inv = 1 / R, light = opts.light ?? 0.35;
      for (let y = 0; y < H; y++) {
        const dy = (cy - y);
        for (let x = 0; x < W; x++) {
          const dx = (x - cx);
          const px = (dx * cr + dy * sr) * inv, py = (dy * cr - dx * sr) * inv;
          const rho2 = px * px + py * py, i = y * W + x;
          if (rho2 >= 1) { buf[i] = stars[i]; continue; }
          const z = Math.sqrt(1 - rho2);
          const la = Math.asin(z * sp0 + py * cp0) * R2D;
          let lo = lon + Math.atan2(px, z * cp0 - py * sp0) * R2D;
          if (lo < -180) lo += 360; else if (lo >= 180) lo -= 360;
          let L = null;
          for (let k = 0; k < cand.length; k++) {
            const c = cand[k];
            if (lo >= c.lonW && la <= c.latN && lo < c.lonW + c.w / c.ppd && la > c.latN - c.h / c.ppd) { L = c; break; }
          }
          if (!L) L = levels[levels.length - 1];
          const tx = ((lo - L.lonW) * L.ppd) | 0, ty = ((L.latN - la) * L.ppd) | 0;
          const o = (Math.min(L.h - 1, Math.max(0, ty)) * L.w + Math.min(L.w - 1, Math.max(0, tx))) * 4;
          const sh = 1 - light * (1 - z) * (1 - z);      // escurece a borda do globo (volume)
          buf[i] = pack(L.d[o] * sh, L.d[o + 1] * sh, L.d[o + 2] * sh);
        }
      }
      ctx.putImageData(img, 0, 0);
      // atmosfera: halo azul em volta do disco quando o globo aparece inteiro ou quase
      if (opts.atmosphere && R < Math.max(W, H) * 1.2) {   // halo azul opcional (desligado por padrão, pedido do usuário)
        const a = Math.max(0, Math.min(1, 1.2 - R / Math.max(W, H)));
        ctx.save(); ctx.scale(1 / Q, 1 / Q);
        const g = ctx.createRadialGradient(cx, cy, R * 0.97, cx, cy, R * 1.12);
        g.addColorStop(0, `rgba(110,170,255,${0.55 * a})`);
        g.addColorStop(0.35, `rgba(70,130,255,${0.25 * a})`);
        g.addColorStop(1, "rgba(40,80,200,0)");
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(cx, cy, R * 1.12, 0, Math.PI * 2); ctx.arc(cx, cy, R * 0.97, 0, Math.PI * 2, true); ctx.fill();
        ctx.restore();
      }
    }

    // Projeção direta: [x, y, visível] de um ponto (lon, lat) na câmera.
    function project(cam, lonP, latP) {
      const cx = cam.cx ?? OW / 2, cy = cam.cy ?? OH / 2, roll = (cam.roll || 0) * D2R;
      const p = latP * D2R, p0 = cam.lat * D2R, dl = (lonP - cam.lon) * D2R;
      const cosc = Math.sin(p0) * Math.sin(p) + Math.cos(p0) * Math.cos(p) * Math.cos(dl);
      const u = Math.cos(p) * Math.sin(dl), v = Math.cos(p0) * Math.sin(p) - Math.sin(p0) * Math.cos(p) * Math.cos(dl);
      const cr = Math.cos(roll), sr = Math.sin(roll);
      return [cx + cam.R * (u * cr - v * sr), cy - cam.R * (v * cr + u * sr), cosc >= 0];
    }

    // Desenha um polígono (anéis de [lon, lat]) já projetado. Pontos atrás do globo são presos à borda.
    function path(ctx, cam, rings) {
      ctx.beginPath();
      for (const ring of rings) {
        let first = true;
        for (const [lo, la] of ring) {
          const [x, y, vis] = project(cam, lo, la);
          let X = x, Y = y;
          if (!vis) { const cx = cam.cx ?? OW / 2, cy = cam.cy ?? OH / 2, k = cam.R / Math.hypot(x - cx, y - cy || 1e-9); X = cx + (x - cx) * k; Y = cy + (y - cy) * k; }
          if (first) { ctx.moveTo(X, Y); first = false; } else ctx.lineTo(X, Y);
        }
        ctx.closePath();
      }
    }

    // O mesmo polígono como Path2D (desenhado várias vezes no quadro: sombra, lateral, topo, contorno).
    function path2d(cam, rings) {
      const P = new Path2D();
      for (const ring of rings) {
        let first = true;
        for (const [lo, la] of ring) {
          const [x, y, vis] = project(cam, lo, la);
          let X = x, Y = y;
          if (!vis) { const cx = cam.cx ?? OW / 2, cy = cam.cy ?? OH / 2, k = cam.R / Math.hypot(x - cx, y - cy || 1e-9); X = cx + (x - cx) * k; Y = cy + (y - cy) * k; }
          if (first) { P.moveTo(X, Y); first = false; } else P.lineTo(X, Y);
        }
        P.closePath();
      }
      return P;
    }

    function preload() { if (!levels && ready()) load(); return !!levels; }

    return { draw, project, path, path2d, preload, W, H };
  }

  window.makeEarth = makeEarth;
})();
