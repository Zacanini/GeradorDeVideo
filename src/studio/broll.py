"""Planejador de B-roll (`studio broll <slug>`): lê a narração e propõe o visual de cada coisa falada.

Para cada cena encontra:
- lugares, com coordenadas (Natural Earth: países com nome em PT; cidades em inglês + tabela de exônimos e lugares
  antigos), e propõe mapa dinâmico (cena `geo`), com rota quando há 2+ lugares em sequência;
- datas (anos, séculos, a.C.), que viram `say` `date` (a data sai da mão do boneco);
- números com unidade, que viram `say` `big` ou `stat`;
- pessoas (nomes próprios que não são lugares), que viram foto (consulta pronta para `images find`) com `at` no nome;
- cenários desenhados (cena `set`) cujas palavras-chave aparecem na fala (maçã -> macieira, canhão -> campo-batalha).

Marca o que o roteiro já cobre (foto/ênfase na mesma palavra). É sugestão para o agente decidir, não edição
automática: grava `plan/broll.json` e devolve um resumo curto.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from studio.project import Project, write_json

# exônimos PT -> nome no Natural Earth, ou "@lat,lon" para lugares antigos/pequenos que não estão lá
EXONYMS = {
    "banda oriental": "@-33,-56", "algarves": "@37.2,-8.0",
    "africa": "@2,20", "europa": "@50,15", "asia": "@35,90", "oceania": "@-25,135", "antartida": "@-80,0",
    "america do sul": "@-15,-60", "america do norte": "@45,-100", "america latina": "@-10,-65",
    "londres": "London", "roma": "Rome", "atenas": "Athens", "lisboa": "Lisbon", "madri": "Madrid", "moscou": "Moscow",
    "pequim": "Beijing", "toquio": "Tokyo", "cairo": "Cairo", "jerusalem": "Jerusalem", "constantinopla": "Istanbul",
    "istambul": "Istanbul", "bizancio": "Istanbul", "veneza": "Venice", "florenca": "Florence", "napoles": "Naples",
    "milao": "Milan", "viena": "Vienna", "berlim": "Berlin", "munique": "Munich", "varsovia": "Warsaw", "praga": "Prague",
    "bruxelas": "Brussels", "amsterda": "Amsterdam", "genebra": "Geneva", "nova york": "New York",
    "filadelfia": "Philadelphia", "cidade do mexico": "Mexico City", "havana": "Havana", "sao paulo": "Sao Paulo",
    "brasilia": "Brasilia", "edimburgo": "Edinburgh", "sevilha": "Seville", "marselha": "Marseille", "bagda": "Baghdad",
    "damasco": "Damascus", "teera": "Tehran", "nova delhi": "New Delhi", "calcuta": "Kolkata", "xangai": "Shanghai",
    "stalingrado": "Volgograd", "leningrado": "St. Petersburg", "sao petersburgo": "St. Petersburg", "kiev": "Kiev",
    "cartago": "@36.853,10.323", "troia": "@39.957,26.239", "esparta": "@37.081,22.423", "babilonia": "@32.536,44.421",
    "tebas": "@25.719,32.657", "menfis": "@29.845,31.25", "nínive": "@36.359,43.152", "ninive": "@36.359,43.152",
    "persepolis": "@29.935,52.891", "micenas": "@37.731,22.756", "pompeia": "@40.749,14.485",
    "macedonia": "@40.8,22.0", "galia": "@46.5,2.5", "normandia": "@49.18,-0.37", "waterloo": "@50.68,4.41",
    "woolsthorpe": "@52.809,-0.63", "alpes": "@46.0,8.0", "pireneus": "@42.7,0.5", "egito": "Egypt",
    "inglaterra": "@52.6,-1.5", "escocia": "@56.8,-4.2", "gales": "@52.3,-3.7", "irlanda": "Ireland",
    "mesopotamia": "@33.0,44.0", "anatolia": "@39.0,33.0", "siberia": "@60.0,100.0",
    "marajo": "@-0.99,-49.1", "alagoas": "@-9.57,-36.78", "minas gerais": "@-18.52,-44.56",
}
STOP = {"mas", "e", "o", "a", "os", "as", "em", "era", "ate", "no", "na", "de", "do", "da", "com", "como", "quando",
        "se", "foi", "ele", "ela", "eles", "elas", "isso", "esse", "essa", "este", "esta", "um", "uma", "durante",
        "depois", "antes", "conta", "detalhe", "enquanto", "assim", "entao", "hoje", "ninguem", "nas", "nos",
        "principia", "para", "segundo", "cristo", "sol", "lua", "terra", "deus", "rei", "rainha", "imperio", "natal", "pascoa", "senhor",
        "atlantico", "pacifico", "independencia", "republica", "cortes", "artico", "antartida", "antartico",
        "polo"}
PLACE_QUALIFIERS = {"antiga", "antigo", "medieval", "moderna", "moderno", "imperial", "central", "oriental",
                    "ocidental", "colonial", "classica", "classico"}
THINGS = {"imperio", "reino", "republica", "provincia", "dinastia", "marinha", "exercito", "coroa", "sultanato", "casa", "abadia", "igreja", "palacio", "torre", "universidade", "college", "catedral", "museu", "ponte",
          "batalha", "guerra", "tratado", "revolucao", "trinity", "academia", "sociedade", "banco", "companhia",
          "oceano", "mar", "ilha", "rio", "golfo", "baia", "lago", "monte", "deserto", "cabo", "estreito", "vulcao"}
NON_PERSON_NAMES = {"rockstar", "rockstar games", "gta", "gta vi", "ge te", "vice city", "leonida",
                    "leonida keys", "grassrivers", "port gellhorn", "ambrosia", "mount kalaga", "allied crystal",
                    "ibge", "inpa", "iphan", "icmbio", "unesco", "impressao regia"}
YEAR = re.compile(r"\b(?:(\d{1,4})\s*(a\.?\s?C\.?|d\.?\s?C\.?)|(1\d{3}|20\d{2}))\b")
CENTURY = re.compile(r"\bséculo\s+([IVXLC]+)\b", re.I)
NUMBER = re.compile(r"\b(\d[\d.,]*\s*(?:mil|milhões|milhão|bilhões|%|por cento|km|quilômetros|anos|mortos|soldados)"
                    r"|(?:cem|duzentos|trezentos|quinhentos|mil|dois mil|um milhão)\s+(?:mil\s+)?"
                    r"(?:pessoas|mortos|soldados|homens|km|quilômetros|anos))\b", re.I)
TRAVEL = re.compile(r"\b(?:volt(?:ou|aram)|retorn(?:ou|aram)|regress(?:ou|aram)|part(?:iu|iram)|sai(?:u|ram)|"
                    r"cheg(?:ou|aram|ava[m]?)|(?:des)?embarc\w*|atravess\w*|cruz(?:ou|aram|ava[m]?)|"
                    r"segui(?:u|ram)|foi para|foram para)\b")
MILITARY = re.compile(r"\b(?:invadi\w*|invasao|ocup(?:ou|aram)|cerc(?:ou|aram)|expuls\w*|"
                      r"(?:tropas?|exercito|soldados?|cavalaria|forcas?)\b.{0,70}\b(?:avanc\w*|march\w*|"
                      r"recu\w*|atac\w*|entr\w*|sa[ií]\w*))\b")


def movement_token(text: str) -> str | None:
    """Sugere a animação para deslocamentos falados. A rota precisa de lugares e direção no roteiro."""
    plain = _norm(text)
    military = MILITARY.search(plain)
    if not military and not TRAVEL.search(plain):
        return None
    if "cavalaria" in plain.split():
        return "cavalry"
    if re.search(r"\b(?:frota|esquadra|caravelas)\b", plain):
        return "fleet"
    if re.search(r"\b(?:navios?|embarc\w*|desembarc\w*)\b", plain):
        return "ship"
    if military:
        return "troops"
    return "ship" if re.search(r"\b(?:atlantico|oceano|mar)\b", plain) else "dot"


def token_matches(suggested: str, actual: str) -> bool:
    if actual and not actual.isascii():   # emoji escolhido pelo diretor (🪨, 🐋...): o objeto é o que se move
        return True
    return (suggested == "dot" or suggested == actual or
            ({suggested, actual} <= {"ship", "fleet"}) or
            (suggested == "troops" and actual == "cavalry"))


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip()


def _gazetteer() -> dict[str, tuple[str, float, float]]:
    """nome normalizado -> (rótulo, lat, lon). Países por NAME_PT; cidades por name/nameascii (as maiores ganham)."""
    from studio import geo

    gz: dict[str, tuple[str, float, float, float]] = {}
    try:
        for a, _ in geo.read_shapes("places"):
            pop = float(a.get("pop_max") or 0)
            for n in {a.get("name", ""), a.get("nameascii", "")}:
                k = _norm(str(n).strip("\x00"))
                if k and (k not in gz or pop > gz[k][3]):
                    gz[k] = (str(a.get("name")).strip("\x00"), float(a["latitude"]), float(a["longitude"]), pop)
        for a, _ in geo.read_shapes("countries"):
            pt = str(a.get("NAME_PT", "")).strip("\x00 ")
            for n in {pt, str(a.get("NAME", "")).strip("\x00 ")}:
                k = _norm(n)
                if k:
                    gz[k] = (pt or n, float(a.get("LABEL_Y") or 0), float(a.get("LABEL_X") or 0), 1e12)
    except Exception:   # sem Natural Earth: só a tabela de exônimos
        pass
    out = {k: v[:3] for k, v in gz.items()}
    for k, v in EXONYMS.items():
        if v.startswith("@"):
            lat, lon = (float(x) for x in v[1:].split(","))
            out[_norm(k)] = (k.title(), lat, lon)
        elif _norm(v) in out:
            out[_norm(k)] = (k.title(), *out[_norm(v)][1:])
    return out


def _proper_names(text: str) -> list[str]:
    """Sequências de palavras com inicial maiúscula (fora do começo de frase, ou de 2+ palavras)."""
    toks = re.findall(r"[\wÀ-ÿ'’-]+|[.!?:;,]", text)
    out, cur, start = [], [], True
    for tk in toks:
        if tk in ".!?:;":
            if cur:
                out.append(cur)
            cur, start = [], True
            continue
        if tk == ",":
            if cur:
                out.append(cur)
            cur = []
            continue
        cap = tk[:1].isupper() and not tk.isupper() or (tk.isupper() and len(tk) > 1 and not tk.isdigit())
        conn = tk.lower() in ("de", "da", "do", "dos", "das") and cur
        if cap or conn:
            cur.append((tk, start))
        else:
            if cur:
                out.append(cur)
            cur = []
        start = False
    if cur:
        out.append(cur)
    names = []
    for seq in out:
        while seq and seq[-1][0].lower() in ("de", "da", "do", "dos", "das"):
            seq = seq[:-1]
        if not seq:
            continue
        words = [w for w, _ in seq]
        if len(words) == 1 and (seq[0][1] or _norm(words[0]) in STOP):
            continue
        if _norm(words[0]) in STOP and len(words) > 1 and seq[0][1]:
            words = words[1:]
            if len(words) == 1 and _norm(words[0]) in STOP:
                continue
        if _norm(" ".join(words)) == "universo palito":   # nome do canal (assinatura do fim), não é pessoa
            continue
        names.append(" ".join(words))
    return names


def plan(script, gz: dict | None = None) -> dict:
    gz = gz if gz is not None else _gazetteer()
    aliases = {_norm(label): (p.label or key, p.lat, p.lon) for key, p in script.places.items()
               for label in (key, p.label or key)}
    gz = {**gz, **aliases}
    scenes, places, trips = [], {}, []
    for sc in script.scenes:
        text = sc.narration
        if not text.strip():
            continue
        v = sc.visual
        covered = {_norm(s.at) for s in getattr(v, "shots", []) if s.at} | {_norm(s.at) for s in sc.say}
        geo = getattr(v, "geo", None)
        if geo is not None and geo.card:
            covered |= set(_norm(geo.card_caption).split()) | set(_norm(Path(geo.card).stem.replace('-', ' ')).split())
        for ph in (geo.photos if geo is not None else []):   # foto presa ao lugar no mapa conta como rosto
            covered |= set(_norm(ph.label).split()) | {_norm(ph.at)} | set(
                re.findall(r"[a-z]+", ph.file.rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()))
        for sh in getattr(v, "shots", []):   # título e nome do arquivo da foto também contam como coberto
            covered |= set(_norm(sh.heading).split()) | set(re.findall(r"[a-z]+", sh.file.rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()))
        found_places, people = [], []
        for name in _proper_names(text):
            hit = None
            ws = name.split()
            cands = [name, ws[-1]] + ([ws[0]] if len(ws) == 2 and _norm(ws[1]) in PLACE_QUALIFIERS else [])
            for cand in cands:
                if _norm(cand) in gz:
                    hit = gz[_norm(cand)]
                    break
            if hit:
                key = _norm(hit[0]).replace(" ", "-")
                places[key] = {"label": hit[0], "lat": round(hit[1], 3), "lon": round(hit[2], 3)}
                if key not in [p["key"] for p in found_places]:
                    found_places.append({"key": key, "said": name})
            elif name not in people:
                people.append(name)
        dates = [m.group(0).strip() for m in YEAR.finditer(text)] + [m.group(0) for m in CENTURY.finditer(text)]
        numbers = [m.group(0) for m in NUMBER.finditer(text)]
        sug = []
        for d in dates:
            at = d.split()[0]
            sug.append({"tipo": "say date", "at": at, "texto": d, "coberto": _norm(at) in covered})
        for n in numbers:
            sug.append({"tipo": "say big ou stat", "at": n.split()[0], "texto": n, "coberto": _norm(n.split()[0]) in covered})
        for p in people:
            thing = _norm(p) in NON_PERSON_NAMES or bool(set(_norm(p).split()) & (THINGS | {"de", "da", "do"}))
            sug.append({"tipo": "foto (shot)", "at": p.split()[-1],
                        "consulta": f"{p} engraving" if thing else f"{p} portrait painting",
                        "coberto": any(_norm(w) in covered for w in p.split() if len(w) >= 3)})
        from studio.sets import suggest

        for st in suggest(text, 2):   # cenário desenhado onde o boneco atua (maçã caindo, canhão, quadro-negro...)
            sug.append({"tipo": "cenário (cena set)", "set": st["set"], "titulo": st["titulo"], "palavras": st["palavras"],
                        "acoes": st["acoes"], "receitas": st["receitas"], "coberto": v.kind == "set"})
        if found_places:
            keys = [p["key"] for p in found_places]
            token = movement_token(text)
            current = v.geo if v.kind == "geo" else None
            if token or not current:
                geo = {"pins": keys}
                if token and len(keys) > 1:
                    geo["route"] = keys
                if token:
                    geo["token"] = token
                covered_map = bool(current and (not token or (len(current.route) > 1 and
                                   token_matches(token, current.token or script.vehicle))))
                sug.append({"tipo": "mapa dinâmico (cena geo)", "lugares": keys, "geo": geo,
                            "coberto": covered_map})
                if token and not covered_map:
                    trips.append({"scene": sc.id, "lugares": keys, "token": token,
                                  "nota": "confirme origem, destino e sentido com as fontes antes de montar a rota"})
        scenes.append({"scene": sc.id, "sugestoes": sug})
    return {"places": places, "scenes": scenes, "viagem": trips}


def broll(slug: str) -> dict:
    from studio.brief import load_script

    project = Project(slug).require()
    script = load_script(project)
    data = plan(script)
    write_json(project.path("plan", "broll.json"), data)
    lines = []
    for s in data["scenes"]:
        todo = [x for x in s["sugestoes"] if not x.get("coberto")]
        if todo:
            lines.append(s["scene"] + ": " + "; ".join(
                f"{x['tipo']} '{x.get('texto') or x.get('consulta') or x.get('set') or ','.join(x.get('lugares', []))}'" for x in todo))
    return {"project": slug, "plan": "plan/broll.json", "places": len(data["places"]),
            "pendentes": lines, "viagem": data["viagem"]}
