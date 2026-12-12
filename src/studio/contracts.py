"""Contratos de dados entre etapas (pydantic v2).

Os JSON Schemas exportados ficam em `contracts/` (gerados por `studio schemas`) e são a
referência para qualquer ferramenta/agente que leia ou escreva esses arquivos.
Tempos: sempre inteiros em ms. fps: string racional "num/den".
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, model_validator

SCHEMA_VERSION = 1

Mode = Literal["long-to-shorts", "short-polish", "brief-to-video"]
Rights = Literal["confirmed", "test-only"]
JobStatus = Literal["created", "ingested", "transcribed", "candidates", "planned", "rendered", "done"]


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ── job.json ──────────────────────────────────────────────────────────────────
class Job(_Model):
    schema_version: int = SCHEMA_VERSION
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{0,62}$")
    mode: Mode
    language: str = "pt"
    source: str = Field("", description="Caminho relativo ao projeto, ex.: source/video.mp4 (vazio em brief-to-video)")
    references: list[str] = []
    output_profile: str = "vertical-1080"
    style_preset: str | None = None
    budget_usd: float = 0.0
    rights: Rights = Field(description="test-only: proibido publicar qualquer saída")
    status: JobStatus = "created"
    created_at: str = Field(default_factory=now_iso)
    notes: str = ""
    origin: dict | None = Field(None, description="de onde veio o original (studio fetch): url, canal, título, data")


# ── media.json ────────────────────────────────────────────────────────────────
class VideoStream(_Model):
    index: int
    codec: str
    width: int
    height: int
    fps: str = Field(description="nominal (r_frame_rate), racional, ex.: 30000/1001")
    avg_fps: str | None = Field(None, description="média real (avg_frame_rate)")
    vfr: bool = Field(False, description="taxa variável: média difere >0,5% da nominal")
    pix_fmt: str | None = None
    rotation: int = 0


class AudioStream(_Model):
    index: int
    codec: str
    sample_rate: int
    channels: int


class MediaInfo(_Model):
    schema_version: int = SCHEMA_VERSION
    path: str
    sha256: str
    size_bytes: int
    container: str
    duration_ms: int
    bit_rate: int | None = None
    video: list[VideoStream] = []
    audio: list[AudioStream] = []


# ── transcript.json ───────────────────────────────────────────────────────────
class Word(_Model):
    start_ms: int
    end_ms: int
    text: str
    prob: float | None = None


class Segment(_Model):
    id: int
    start_ms: int
    end_ms: int
    text: str
    avg_logprob: float | None = None
    no_speech_prob: float | None = None
    suspect: bool = Field(False, description="provável alucinação (silêncio/repetição)")
    words: list[Word] = []


class Transcript(_Model):
    schema_version: int = SCHEMA_VERSION
    engine: str
    model: str
    language: str
    language_probability: float | None = None
    source_sha256: str
    range_ms: tuple[int, int] | None = Field(None, description="trecho transcrito, se parcial")
    duration_ms: int
    params: dict
    segments: list[Segment]


# ── plan/edit_plan.json ───────────────────────────────────────────────────────
class Cut(_Model):
    """Trecho removido de dentro do clip (ms do original). Gerado por `studio polish`; editável."""
    start_ms: int = Field(ge=0)
    end_ms: int = Field(gt=0)
    reason: str = Field("", description="pausa | vicio:<palavra> | repeticao:<palavra> | manual")


class BRoll(_Model):
    """Inserção de B-roll licenciado. `file` relativo à raiz do repositório (ex.: library/broll/x.mp4),
    com licença em `<arquivo>.license.json`. `at_ms` em ms do ORIGINAL (como no transcript); o draft remapeia."""
    file: str
    at_ms: int = Field(ge=0)
    duration_ms: int = Field(gt=0, le=15_000)
    source_in_ms: int = Field(0, ge=0, description="de onde começar dentro do arquivo de B-roll")
    layout: Literal["full", "pip"] = "full"


class Callout(_Model):
    """Elemento animado (GSAP) sobre o vídeo. `at_ms` em ms do ORIGINAL (o draft remapeia pelos cortes).
    lower-third: `text` (nome) + `sub` (cargo); keyword: `text` grande com pop; counter: conta até `value`."""
    kind: Literal["lower-third", "keyword", "counter"]
    at_ms: int = Field(ge=0)
    duration_ms: int = Field(2500, ge=800, le=8000)
    text: str = ""
    sub: str = ""
    value: int | None = None
    suffix: str = ""


class ClipStamp(_Model):
    """Carimbo de data/lugar no canto do corte (fica até o próximo). `at_ms` em ms do ORIGINAL."""
    at_ms: int = Field(ge=0)
    text: str = Field(min_length=1, max_length=40)


class ClipBeat(_Model):
    """Efeito de retenção num momento do corte (mesmo componente do vídeo do zero, shared/retention.js).
    finta: carimbo torto "ERRADO"; regancho: soco de câmera + cartão curto; pergunta_publico: escurece + "?";
    plantio/pagamento: cartãozinho que planta e depois paga. `at_ms` em ms do ORIGINAL."""
    role: Literal["finta", "regancho", "pergunta_publico", "plantio", "pagamento"]
    at_ms: int = Field(ge=0)
    duration_ms: int = Field(1600, ge=600, le=6000)
    text: str = Field("", max_length=60)


class ClipRetention(_Model):
    """Papéis de retenção num corte de vídeo longo (camada 3 aplicada ao long-to-shorts)."""
    hook: list[str] = Field([], max_length=3, description="cartão de conflito no quadro 0: linhas curtas em versais, "
                                                          "a última na cor de destaque (ex.: ['3 PAÍSES', 'CONTRA 1'])")
    hook_ms: int = Field(1800, ge=800, le=4000, description="quanto tempo o cartão de conflito fica na tela")
    stamps: list[ClipStamp] = []
    beats: list[ClipBeat] = []


class Clip(_Model):
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{0,40}$")
    source_in_ms: int = Field(ge=0)
    source_out_ms: int = Field(gt=0)
    title: str = Field(description="texto do título na tela (curto, sem clickbait enganoso)")
    rationale: str = Field(description="por que este trecho foi escolhido")
    context_risk: str = Field("", description="risco de descontextualização, se houver")
    candidate_id: str | None = None
    status: Literal["planned", "approved", "rejected", "rendered"] = "planned"
    caption_style: Literal["word-highlight", "karaoke", "minimal"] | None = Field(
        None, description="sobrescreve o estilo de legenda do plano só neste clip")
    remove: list[Cut] = Field([], description="trechos cortados de dentro do clip (pausas, vícios, repetições)")
    broll: list[BRoll] = []
    callouts: list[Callout] = []
    retention: ClipRetention | None = Field(
        None, description="cartão de conflito, carimbos e efeitos de retenção (finta, regancho, pergunta, plantio)")
    cover_band: tuple[int, int] | None = Field(
        None, description="faixa [y0, y1] em px da saída (1080x1920) com legenda já gravada no original: "
                          "fica desfocada e a nossa legenda entra por cima. Sem isso, o draft tenta detectar sozinho")


class EditPlan(_Model):
    schema_version: int = SCHEMA_VERSION
    project: str
    output_profile: Literal["vertical-1080"] = "vertical-1080"
    framing: Literal["blur-fill", "face-auto"] = Field(
        "blur-fill", description="blur-fill: 16:9 sobre fundo desfocado; face-auto: recorte no rosto por cena, blur-fill nas cenas sem rosto (decisão em plan/clips/<id>/framing.json)")
    caption_style: Literal["word-highlight", "karaoke", "minimal"] = Field(
        "karaoke", description="padrão karaoke (escolhido pelo usuário em 2026-11-21); word-highlight: 3 palavras, falada em destaque; karaoke: 2 palavras em caixa alta com pílula; minimal: frase curta discreta")
    brand: str | None = Field(None, description="nome de brands/<nome>.json (cores, fonte, look, lut); None = padrão")
    zoom: Literal["off", "auto"] = Field(
        "off", description="auto: punch-in alternado a cada corte interno + zoom suave nas palavras de ênfase")
    color: Literal["off", "auto"] = Field(
        "auto", description="auto: correção leve de exposição/saturação medida no trecho + look/LUT da marca")
    audio_cleanup: Literal["off", "light"] = Field(
        "light", description="light: passa-alta 80 Hz + redução de ruído adaptativa (afftdn)")
    music: str | None = Field(None, description="trilha licenciada (ex.: library/music/x.mp3, com .license.json); abaixa sozinha sob a fala")
    music_db: float = Field(-20.0, ge=-40, le=-6, description="volume da trilha relativo à voz, em dB")
    loudness_target_lufs: float = -14.0
    true_peak_dbtp: float = -1.5
    pad_in_ms: int = 150
    pad_out_ms: int = 350
    clips: list[Clip]


# ── plan/script.json (brief-to-video) ────────────────────────────────────────
VisualKind = Literal["title", "kinetic", "bullets", "stat", "quote", "image", "compare",
                     "chapter", "timeline", "chart", "map", "geo", "set"]


class MapPoint(_Model):
    """Ponto no mapa: `x`/`y` em fração da imagem (0–1, origem no canto superior esquerdo) ou `lat`/`lon`
    quando o mapa é equirretangular e o visual informa `bbox`."""
    label: str
    x: float | None = Field(None, ge=0, le=1)
    y: float | None = Field(None, ge=0, le=1)
    lat: float | None = Field(None, ge=-90, le=90)
    lon: float | None = Field(None, ge=-180, le=180)


class Place(_Model):
    """Lugar do roteiro no formato map: coordenadas reais; o rótulo aparece em caixa alta com LAT/LON."""
    lat: float = Field(ge=-85, le=85)
    lon: float = Field(ge=-180, le=180)
    label: str = Field("", description="nome na tela (vazio = a chave do lugar)")
    side: Literal["auto", "left", "right"] = Field("auto", description="lado do rótulo em relação ao alfinete")
    kind: Literal["city", "battle", "region", "star"] = Field(
        "city", description="city = anel + nome + LAT/LON; battle = espadas cruzadas com explosão; "
                            "region = nome grande espaçado sem alfinete (país, mar, povo); star = destaque amarelo")


class MapPhoto(_Model):
    """Foto redonda presa a um lugar do mapa (retrato de quem estava ali, ou o próprio lugar)."""
    file: str = Field(description="imagem licenciada (projects/<slug>/assets/media/...) com .license.json")
    place: str = Field(description="lugar onde a foto fica presa (chave de `places` ou \"@lat,lon\")")
    at: str = Field("", description="palavra da narração em que a foto entra (vazio = quando o lugar é falado)")
    label: str = Field("", description="nome curto sob a foto (pessoa ou lugar)")
    dx: float = Field(0.0, ge=-1.5, le=1.5, description="desvio lateral (-1 esquerda .. 1 direita) para não cobrir outra foto")


MapColor = Literal["", "amarelo", "verde", "vermelho", "azul", "laranja", "roxo", "branco"]


class MapMarker(_Model):
    """map v2: marcador de destaque preso a um lugar (ranking, comparação, quem é quem): disco com imagem (logo,
    rosto ou recorte) ou emoji, pílula com o valor, coroa do 1º, caixa "?" que segura o suspense e X do que não vale."""
    place: str = Field(description="lugar do marcador (chave de `places` ou \"@lat,lon\")")
    image: str = Field("", description="imagem licenciada (logo, rosto, recorte PNG transparente); vazio = usa `icon`")
    icon: str = Field("", description="emoji ou 1–3 letras no disco quando não há imagem")
    value: str = Field("", description="valor na pílula sob o disco (ex.: '19,6 mi', '1º')")
    at: str = Field("", description="palavra em que o marcador entra, num círculo de luz (vazio = quando o lugar é falado)")
    crown: bool = Field(False, description="coroa dourada em cima (o 1º colocado, o vencedor)")
    mystery: bool = Field(False, description="entra como caixa \"?\" e só mostra a imagem/valor em `reveal_at`")
    reveal_at: str = Field("", description="palavra que revela a caixa \"?\" (vazio = 1,5 s depois de entrar)")
    cross_at: str = Field("", description="palavra em que ganha um X vermelho (descartado, não vale)")
    halo: MapColor = Field("", description="anel colorido sob o marcador: verde = normal/em casa, vermelho = problema")


class PodiumEntry(_Model):
    """map v2: um degrau do pódio fixo no topo (2º, 1º, 3º), preenchido quando `at` é falado."""
    rank: int = Field(ge=1, le=3, description="colocação: 1, 2 ou 3")
    label: str = Field(description="nome curto (país, estado, pessoa)")
    image: str = Field("", description="imagem licenciada (bandeira, logo, rosto); vazio = só o nome")
    value: str = Field("", description="valor curto sob o nome")
    at: str = Field("", description="palavra que preenche o degrau (vazio = em sequência no início da cena)")


class MapSpread(_Model):
    """map v2: mancha que se espalha a partir de um lugar (expansão, contágio, influência, ocupação)."""
    place: str = Field(description="lugar de origem da mancha")
    km: float = Field(ge=20, le=9000, description="raio final da mancha em km")
    toward: str = Field("", description="lugar para onde ela cresce mais (e a seta de velocidade aponta)")
    label: str = Field("", description="texto da seta de velocidade (ex.: '50 KM/ANO')")
    color: MapColor = Field("vermelho", description="cor da mancha")
    at: str = Field("", description="palavra em que começa a crescer (vazio = início da cena)")
    grow_s: float = Field(2.5, ge=0.6, le=10, description="segundos até o raio final")


class MapSwarm(_Model):
    """map v2: recortes que se clonam em volta de um lugar enquanto o número sobe (população, exército, invasores)."""
    place: str = Field(description="lugar central")
    image: str = Field("", description="recorte licenciado (PNG com fundo transparente; foto comum vira figurinha redonda)")
    emoji: str = Field("", description="emoji usado quando não há imagem (ex.: '🐇')")
    n: int = Field(12, ge=1, le=40, description="quantos clones aparecem")
    km: float = Field(250, ge=10, le=5000, description="raio em km da área que eles ocupam")
    at: str = Field("", description="palavra em que começam a aparecer (vazio = início da cena); acompanha o `counter`")
    halo: MapColor = Field("", description="anel sob cada clone: verde = em casa, vermelho = praga/problema")


class MapZone(_Model):
    """map v2: polígono livre desenhado como território em peça (mesma entrada animada, nome dentro): fronteira
    histórica, zona disputada (listrado), território de época. Use quando o país atual do Natural Earth mostraria a
    fronteira ERRADA para a época."""
    name: str = Field(min_length=1, description="identificador da zona (único na cena)")
    label: str = Field("", description="nome escrito dentro da zona (vazio = sem nome; `name` é só identificador)")
    coords: list[tuple[float, float]] = Field(min_length=3, description="polígono [[lon, lat], ...] (3+ pontos, "
                                                                        "sem repetir o primeiro no fim)")
    color: MapColor = Field("", description="cor da peça (vazio = `fill_color` da cena, senão amarelo)")
    style: Literal["solido", "listrado"] = Field("solido", description="listrado = território disputado")
    at: str = Field("", description="palavra em que a zona entra (vazio = no início da cena, em sequência)")
    flag: str = Field("", description="bandeira licenciada da zona (projects/<slug>/assets/media/...); vazio = cor")
    cross_at: str = Field("", description="palavra em que a zona é riscada com X vermelho e apaga (deixou de valer)")

    @model_validator(mode="after")
    def _valid_polygon(self) -> "MapZone":
        for lon, lat in self.coords:
            if not (-180 <= lon <= 180 and -85 <= lat <= 85):
                raise ValueError(f"zona '{self.name}': ponto [{lon}, {lat}] fora de lon -180..180 / lat -85..85 "
                                 "(a ordem é [lon, lat])")
        pts = list(self.coords)
        if len({(round(x, 6), round(y, 6)) for x, y in pts}) < 3:
            raise ValueError(f"zona '{self.name}': precisa de 3+ pontos distintos")
        area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])) / 2
        if abs(area) < 1e-4:
            raise ValueError(f"zona '{self.name}': polígono sem área (pontos alinhados?)")
        lons = [x for x, _ in pts]
        if max(lons) - min(lons) > 180:
            raise ValueError(f"zona '{self.name}': atravessa o antimeridiano; divida em duas zonas")
        return self


class GeoStep(_Model):
    """Uma cena do formato map (template map-v1): o que a câmera mostra e o que se desenha no mapa.
    Lugares são chaves de `Script.places` ou "@lat,lon" (ponto de passagem sem rótulo, p/ desviar de terra)."""
    region: tuple[float, float, float, float] | None = Field(
        None, description="cena geo dentro de wide/vertical: recorte oeste, sul, leste, norte (vazio = automático "
                          "pelos lugares citados)")
    look: list[str] = Field([], description="lugares a enquadrar; vazio = segue a rota/alfinetes da cena")
    span_km: float | None = Field(None, ge=20, le=20000, description="largura da vista em km (vazio = ajusta ao look)")
    follow: bool = Field(True, description="câmera acompanha a ponta da rota enquanto ela é desenhada")
    pins: list[str] = Field([], description="lugares marcados nesta cena (entram quando o nome é falado)")
    route: list[str] = Field([], description="trajeto desenhado nesta cena (tracejado + veículo na ponta)")
    route_at: str = Field("", description="palavra em que a viagem COMEÇA (vazio = automático: termina quando o destino "
                                          "é falado e começa ~2,5 s antes, ou no 1º lugar falado da rota)")
    link: list[str] = Field([], description="[a, b]: linha pontilhada reta entre dois lugares (distância/comparação)")
    link_at: str = Field("", description="palavra da narração que inicia a linha de comparação")
    tag: str = Field("", description="etiqueta amarela no meio do link (ou da rota); '{km}' = distância calculada")
    card: str | None = Field(None, description="imagem do cartão (arquivo com .license.json)")
    card_at: str | None = Field(None, description="lugar do cartão (vazio = último alfinete ou fim da rota)")
    card_word: str = Field('', description='palavra falada que abre o documento; independente do lugar card_at')
    card_layout: Literal['anchored', 'document'] = Field('anchored', description='document: documento grande e legível, em área reservada, sobre o mapa')
    counter: str = Field("", description="número grande no topo (ex.: '20 ANOS'); conta a partir do anterior")
    counter_sub: str = Field("", description="linha pequena sob o número (ex.: '10 na guerra · 10 no mar')")
    outline: list[str] = Field([], description="mares ou países destacados com contorno (nomes do Natural Earth)")
    outline_kind: Literal["sea", "country"] = "sea"
    fill: list[str] = Field([], description="países pintados com a cor de destaque (política, notícias)")
    clear: bool = Field(False, description="apaga as rotas anteriores")
    date: str = Field("", description="selo de data no canto (ex.: '218 a.C.'); fica até mudar")
    token: str = Field("", description="o que anda na ponta da rota nesta cena: troops, elephants, cavalry, ship, "
                                       "fleet, plane, people, caravan, car, train, rocket, storm, fire, guide "
                                       "(boneco correndo) ou um emoji; vazio = `vehicle` do roteiro")
    token_count: int | None = Field(None, ge=1, le=9, description="tamanho da formação (padrão do token)")
    weather: Literal["", "rain", "snow", "storm", "fog"] = Field("", description="clima na tela durante a cena")
    guide_action: Literal["", "point", "wave", "cheer", "think", "shrug", "surprise", "show", "count", "explain"] = Field(
        "", description="ação extra do boneco guia nesta cena (além das automáticas)")
    guide_show: str = Field("", description="texto/número/fórmula/emoji que sai da mão do boneco (com guide_action)")
    guide_at: str = Field("", description="palavra da narração em que a ação acontece (vazio = início da cena)")
    card_caption: str = Field("", description="legenda curta sob o cartão")
    photos: list[MapPhoto] = Field([], description="fotos redondas presas aos lugares (pessoas e lugares citados), entram na fala")
    tilt: int | None = Field(None, ge=0, le=50, description="câmera em perspectiva nesta cena (graus; vazio = `map_tilt` do roteiro)")
    # ── map v2 (map_engine: v2) ──
    states: list[str] = Field([], description="map v2: estados/províncias pintados, cada um com sua divisa (Natural Earth "
                                              "admin-1, nomes como 'Pará', 'Rio Grande do Sul'), do país `states_country`; [\"*\"] = todos")
    states_country: str = Field("BRA", description="map v2: país (ISO3) dos `states`")
    fill_color: Literal["", "amarelo", "verde", "vermelho", "azul", "laranja", "roxo", "branco"] = Field(
        "", description="map v2: cor de `fill`/`states`; cor tem significado e não muda de sentido no vídeo (vazio = amarelo)")
    fill_style: Literal["solido", "listrado"] = Field("solido", description="map v2: listrado = território disputado")
    fill_anim: Literal["pulo", "relogio"] = Field("pulo", description="map v2: entrada do território: pulo de mola ou varredura de relógio")
    fill_labels: bool = Field(True, description="map v2: escreve o nome dentro de cada território pintado (estados; países sem rótulo de região)")
    arrows: list[tuple[str, str]] = Field([], description="map v2: setas grossas e curvas de ação (invasão, tropas, influência): "
                                                          "[[de, para], ...] com lugares de `places` ou @lat,lon")
    arrow_at: str = Field("", description="map v2: palavra da narração em que as setas começam (vazio = início da cena)")
    arrow_color: Literal["azul", "vermelho", "amarelo", "verde", "laranja", "roxo", "branco"] = Field(
        "azul", description="map v2: cor das setas")
    arrow_style: Literal["seta", "tracejado"] = Field(
        "seta", description="map v2: seta = seta grossa de ação; tracejado = leque de rotas finas tracejadas "
                            "(exportação, migração, voos saindo de um lugar para vários)")
    fill_flag: bool = Field(False, description="map v2: cada território pintado com a PRÓPRIA bandeira, desbotada "
                                               "(baixada do Commons; sem rede cai na cor `fill_color`)")
    fill_at: str = Field("", description="map v2: palavra em que os territórios (fill/states) começam a entrar "
                                         "(vazio = início da cena)")
    fill_cascade: bool = Field(False, description="map v2: os territórios entram um após o outro; cada um quando o "
                                                  "nome é falado, os não falados em sequência rápida")
    focus: list[str] = Field([], description="map v2: territórios (de `fill`/`states`) em foco: ficam saturados e "
                                             "mais altos, os outros apagam")
    focus_at: str = Field("", description="map v2: palavra em que o foco acontece (vazio = 1 s após entrarem)")
    markers: list[MapMarker] = Field([], description="map v2: marcadores com imagem/valor/coroa/caixa \"?\"/X")
    podium: list[PodiumEntry] = Field([], description="map v2: pódio no topo (fica nas cenas seguintes até `clear`)")
    spread: MapSpread | None = Field(None, description="map v2: mancha que se espalha com seta de velocidade")
    swarm: MapSwarm | None = Field(None, description="map v2: recortes que se clonam junto com o `counter`")
    token_image: str = Field("", description="map v2: recorte licenciado (PNG transparente) que anda na ponta da rota "
                                             "no lugar do emoji do `token`")
    token_halo: MapColor = Field("", description="map v2: anel colorido sob o que anda na rota")
    zones: list[MapZone] = Field([], description="map v2: polígonos livres em peça (fronteira histórica, zona "
                                                 "disputada listrada, território de época), com nome dentro")

    @model_validator(mode="after")
    def _unique_zones(self) -> "GeoStep":
        names = [z.name for z in self.zones]
        dup = sorted({n for n in names if names.count(n) > 1})
        if dup:
            raise ValueError(f"zones: nome repetido na cena ({', '.join(dup)})")
        return self


class Shot(_Model):
    """Uma foto de uma cena image (vertical/wide) que entra na palavra `at`."""
    file: str = Field(description="imagem licenciada (projects/<slug>/assets/media/...)")
    at: str = Field("", description="palavra da narração da cena em que esta foto entra (vazio = divide o tempo)")
    heading: str = Field("", description="palavra-chave grande sobre esta foto (1–3 palavras)")
    focus: tuple[float, float] | None = None
    motion: Literal["auto", "in", "out", "left", "right", "up", "down"] = "auto"
    points: list[MapPoint] = Field([], description="rótulos de nome sobre esta foto (x/y em fração do quadro da foto)")


class Say(_Model):
    """Texto grande de ênfase no centro da tela, no instante em que a palavra `at` é falada (zoom de impacto + som)."""
    at: str = Field(description="palavra da narração que dispara (ex.: '1642', 'caneca')")
    text: str = Field(description="o que aparece (curto: 1–5 palavras; *palavra* = destaque dourado)")
    style: Literal["big", "date", "name", "cta"] = Field(
        "big", description="big: frase de impacto | date: data/número enorme | name: nome em versais | cta: chamada à ação")
    hold: float = Field(1.6, ge=0.5, le=6)


class SetEvent(_Model):
    """Algo que acontece no cenário quando a palavra `at` é falada (ações de cada cenário: `studio sets`)."""
    do: str = Field(description="ação do cenário (ex.: cair, disparar, escrever, destacar)")
    at: str = Field("", description="palavra da narração que dispara (vazio = início + offset_s)")
    offset_s: float = Field(0.6, ge=0, le=60, description="segundos depois do início da cena (quando `at` vazio)")
    offset_ms: StrictInt | None = Field(None, ge=0, description="tempo inteiro local; quando informado substitui offset_s")
    text: str = Field("", description="texto da ação, quando ela usa (frase no quadro, nome do planeta, placa, rótulo)")
    spot: str = Field("", description="onde o boneco fica nesta ação (vazio = o que o cenário pede)")


class SetCameraMove(_Model):
    """Alvo no mundo 1920×1080; começo por palavra ou ms locais à cena."""
    at: str = ""
    offset_ms: StrictInt = Field(0, ge=0)
    duration_ms: StrictInt = Field(900, ge=1, le=10000)
    focus: tuple[float, float] = (960, 500)
    zoom: float = Field(1.0, ge=0.75, le=2.5)

    @model_validator(mode="after")
    def valid_focus(self):
        if not (0 <= self.focus[0] <= 1920 and 0 <= self.focus[1] <= 1080):
            raise ValueError("camera_moves.focus fora do mundo 1920x1080")
        return self


class SetScene(_Model):
    """Cenário desenhado em camadas onde o boneco ATUA (templates/hyperframes/shared/sets/)."""
    name: str = Field(description="cenário do catálogo (`studio sets`): macieira, sistema-solar, quadro-negro...")
    events: list[SetEvent] = Field([], description="ações sincronizadas com a fala (1 a cada ~2–4 s)")
    texts: list[str] = Field([], description="textos fixos do cenário (linhas do quadro, cartões, rótulos)")
    start: str = Field("", description="ponto onde o boneco começa (vazio = padrão do cenário)")
    camera: Literal["auto", "static", "push", "pull", "pan-left", "pan-right"] = "auto"
    camera_moves: list[SetCameraMove] = Field([], description="alvos sequenciais do mundo, sincronizados por palavra; legenda fica fora da câmera")
    params: dict[str, Any] = Field({}, description="ajustes do cenário (ciências: fórmulas em LaTeX, função do gráfico, "
                                                   "ângulo, velocidade, equação química...); ver `studio sets`")


class Visual(_Model):
    """O que aparece na cena. Campos usados por tipo:
    title: heading, text | kinetic: text (use *palavra* p/ destaque) | bullets: heading, items |
    stat: value, prefix, suffix, text (rótulo) | quote: text, author | image: file, heading, text (legenda), credit,
    motion, focus, layout | compare: heading, left, right, items (esq.) e items_right (dir.) |
    chapter: heading (título do capítulo), text (subtítulo) | timeline: heading, items (eventos) + dates (um por item) |
    chart: heading, items (rótulos) + values (um por item), prefix, suffix, decimals |
    map: file (mapa licenciado), heading, points, bbox (se os pontos usam lat/lon), route."""
    kind: VisualKind
    heading: str = ""
    text: str = ""
    items: list[str] = []
    items_right: list[str] = []
    left: str = ""
    right: str = ""
    value: float | None = None
    decimals: int = Field(0, ge=0, le=2)
    prefix: str = ""
    suffix: str = ""
    author: str = ""
    file: str | None = Field(None, description="imagem/vídeo licenciado (library/... ou projects/<slug>/assets/media/...) com .license.json")
    credit: str = ""
    values: list[float] = Field([], description="chart: um valor por item")
    dates: list[str] = Field([], description="timeline: um rótulo de data por item (ex.: '1500', 'abr. 1792')")
    points: list[MapPoint] = Field([], description="map: pontos na ordem em que aparecem (e são falados); image (wide): "
                                   "rótulos de nome sobre a imagem com x/y em fração da TELA, entram quando o nome é falado")
    bbox: tuple[float, float, float, float] | None = Field(
        None, description="map equirretangular: lon_min, lat_min, lon_max, lat_max da imagem inteira")
    route: bool = Field(False, description="map: desenha uma rota ligando os pontos na ordem")
    motion: Literal["auto", "in", "out", "left", "right", "up", "down"] = Field(
        "auto", description="image: movimento de câmera (Ken Burns); auto alterna entre cenas")
    focus: tuple[float, float] | None = Field(None, description="image: ponto de interesse (x, y em 0–1) para o zoom")
    layout: Literal["full", "card"] = Field("full", description="image no formato wide: tela cheia ou cartão + texto")
    shots: list[Shot] = Field([], description="image full (vertical/wide): fotos da cena, cada uma entrando na palavra `at` "
                                               "(substitui file/images/heading; a 1ª foto vale também como `file`)")
    images: list[str] = Field([], description="image full (vertical/wide): fotos extras na mesma fala; a cena vira vários planos "
                                              "de ~3–4 s com fusão (ritmo de documentário)")
    backdrop: str | None = Field(None, description="wide, cenas de texto: foto de fundo escurecida (arquivo licenciado) "
                                                   "ou 'none'; vazio = automático (foto mais próxima do capítulo)")
    set: SetScene | None = Field(None, description="kind set: cenário desenhado com ações por palavra e o boneco dentro")
    geo: GeoStep | None = Field(None, description="kind geo (formato map): câmera, alfinetes, rota, cartão, número. "
                                                  "heading = título-gancho no topo (*palavra* em destaque); "
                                                  "text = nota de rodapé (fonte)")

    @model_validator(mode="after")
    def _check_kind(self) -> "Visual":
        if self.shots and not self.file:
            self.file = self.shots[0].file
        if self.kind == "chart" and (not self.items or len(self.values) != len(self.items)):
            raise ValueError("chart: `values` precisa ter um número por item de `items`")
        if self.kind == "timeline" and (not self.items or len(self.dates) != len(self.items)):
            raise ValueError("timeline: `dates` precisa ter uma data por item de `items`")
        if self.kind in ("image", "map") and not self.file:
            raise ValueError(f"{self.kind}: informe `file` (mídia licenciada)")
        if self.kind == "map":
            if not self.points:
                raise ValueError("map: informe `points`")
            for p in self.points:
                geo = p.lat is not None and p.lon is not None
                if geo and not self.bbox:
                    raise ValueError("map: pontos com lat/lon exigem `bbox` do mapa")
                if not geo and (p.x is None or p.y is None):
                    raise ValueError(f"map: ponto '{p.label}' sem x/y nem lat/lon")
        if self.kind == "set" and self.set is None:
            raise ValueError("set: informe `set` (name do cenário e events)")
        if self.kind == "geo" and self.geo is None:
            raise ValueError("geo: informe `geo` (câmera, alfinetes, rota...)")
        if self.geo and len(self.geo.link) not in (0, 2):
            raise ValueError("geo.link: exatamente dois lugares")
        if self.geo and self.geo.link_at and not self.geo.link:
            raise ValueError("geo.link_at exige dois lugares em geo.link")
        if self.kind == "chapter" and not self.heading:
            raise ValueError("chapter: informe `heading` (título do capítulo)")
        return self


GuideAct = Literal["talk", "idle", "point", "reach", "wave", "think", "shrug", "surprise", "cheer", "present", "hold2", "count",
                   "dance", "crouch", "kick", "run"]


class GuideBeat(_Model):
    """Uma ação do boneco apresentador (templates/hyperframes/shared/guide.js)."""
    act: GuideAct
    at: str = Field("", description="palavra da narração da cena que dispara a ação (vazio = início + offset_s)")
    offset_s: float = Field(0.2, ge=0, le=30, description="segundos depois do início da cena (quando `at` vazio)")
    hold: float = Field(1.6, ge=0.2, le=20, description="duração da ação antes de voltar a falar normalmente")
    prop: str = Field("", description="objeto NA mão (emoji/texto curto); em hold2, dois separados por espaço")
    show: str = Field("", description="objeto que sai da mão e voa até `to` (número, fórmula, palavra, emoji)")
    to: Literal["top", "center", "left", "right"] = "center"
    place: Literal["", "left", "center", "right"] = Field("", description="anda até essa posição (caminhada automática)")
    point_to: Literal["", "show", "left", "right", "up"] = Field("", description="point: para onde aponta")
    spot: str = Field("", description="cena set: anda até esse ponto do cenário (com profundidade)")
    sound: Literal["", "none", "appear", "poof", "boing", "bubble", "sparkle", "fly", "land"] = Field(
        "", description="som do boneco nesta ação: vazio = automático pela ação; none = mudo; ou um som específico")


RetentionRole = Literal["gancho", "em_jogo", "pergunta", "finta", "regancho", "pergunta_publico", "plantio",
                        "pagamento", "eco_final", "cta"]


class RetentionCue(_Model):
    """Detalhe visual do papel de retenção da cena (o motor desenha; ver engajamento-shorts)."""
    at: str = Field("", description="palavra da narração em que o efeito entra (vazio = início da cena)")
    text: str = Field("", max_length=40, description="finta: carimbo (padrão 'ERRADO'); pergunta_publico: texto da "
                                                     "pergunta curta; regancho: cartão curto; plantio/pagamento: o objeto")


class ChecklistItem(_Model):
    text: str = Field(max_length=40, description="item curto da lista (ex.: 'Tomar Humaitá')")
    scene: str = Field(description="id da cena em que o item é marcado com ✓")
    at: str = Field("", description="palavra da narração em que o item ganha o ✓ (vazio = início da cena)")


class Checklist(_Model):
    title: str = Field("", max_length=40, description="título curto da lista (opcional)")
    items: list[ChecklistItem] = Field(description="itens na ordem em que são marcados; a lista se acumula na tela")


class Retention(_Model):
    """Contrato de retenção (2026-12-11): embalagem + loop em cascata das referências. Ver
    agent-skills/engajamento-shorts/references/ganchos-referencias-2026-12.md."""
    hook_card: list[str] = Field([], max_length=2, description="cartão de conflito no quadro 0: 1–2 linhas curtas "
                                                               "(até ~5 palavras no total), ex.: ['3 PAÍSES', 'CONTRA 1']")
    big_question: str = Field("", description="a grande pergunta que o vídeo inteiro responde")
    checklist: Checklist | None = Field(None, description="lista com ✓ que se acumula na tela (progresso da história)")


class MusicCue(_Model):
    scene: str = Field(description="id da cena em que esta trilha começa")
    file: str = Field(description="trilha licenciada (library/music/x.mp3, com .license.json)")


class Scene(_Model):
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{0,40}$")
    roles: list[RetentionRole] = Field([], description="papéis de retenção desta cena (gancho, finta, regancho...); o "
                                                       "motor desenha o efeito e o `revisar` confere posição e presença")
    cue: RetentionCue | None = Field(None, description="detalhe do efeito do papel (palavra e texto curto)")
    stamp: str = Field("", max_length=32, description="carimbo de data/lugar no canto (ex.: '24/05/1866 · Tuiuti'); "
                                                      "fica até a próxima cena com stamp")
    narration: str = Field(description="texto falado nesta cena (PT-BR, frases curtas; números por extenso se a pronúncia importar)")
    visual: Visual
    sources: list[str] = Field([], description="ids de `sources` que sustentam os fatos desta cena")
    hold_ms: int = Field(350, ge=0, le=3000, description="respiro depois da fala antes da próxima cena")
    guide: list[GuideBeat] = Field([], description="ações do boneco apresentador nesta cena (formatos do zero)")
    say: list[Say] = Field([], description="textos grandes de ênfase sincronizados com a fala (abertura, revelações)")
    mood: Literal["neutral", "happy", "excited", "curious", "tense", "serious", "sad", "playful"] = Field(
        "neutral", description="clima da cena: ajusta ritmo, pausas e tom da voz e a expressão do boneco (sem exagero). "
                               "playful = piada/autoironia: mais viva, tom acima e pausa de comédia antes do arremate")


class Source(_Model):
    id: str
    title: str
    url: str = ""
    publisher: str = ""
    accessed: str = Field("", description="data de consulta AAAA-MM-DD")


class Cover(_Model):
    texto: str = Field("", description="texto grande da capa (2 a 6 palavras); vazio = título")
    destaque: str = Field("", description="palavra(s) do texto em amarelo")
    imagem: str = Field("", description="imagem de fundo (caminho no repositório); vazio = 1ª imagem do roteiro, "
                                         "ou cenário escuro na cor do canal")
    foco: tuple[float, float] = Field((0.5, 0.4), description="ponto da imagem que fica no centro da capa (0..1)")
    acao: str = Field("", description="gesto do boneco na capa (point, wave, think, present, cheer, surprise, shrug); "
                                       "vazio = o da persona")
    clima: str = Field("", description="rosto do boneco na capa (happy, excited, curious, playful...); vazio = excited")


class Publish(_Model):
    titulo: str = Field("", description="título para as redes (até 100 caracteres); vazio = title do roteiro")
    resumo: str = Field("", description="1 ou 2 frases sobre o vídeo, para a descrição e a legenda")
    tema: str = Field("", description="preenche o {tema} da descrição do canal; vazio = título")
    hashtags: list[str] = Field([], description="hashtags do assunto, além das do canal")
    capa: Cover = Field(default_factory=Cover)


class Script(_Model):
    schema_version: int = SCHEMA_VERSION
    project: str
    title: str
    hook: str = Field("", description="promessa dos primeiros 2 s (aparece na 1ª cena)")
    channel: str | None = Field(
        None, description="canal do Universo Palito (ciencia, historia, filosofia, tecnologia, curiosidades): define a "
                          "persona do boneco e os padrões de voz, ritmo, look e trilha (universo-palito/canais/<canal>.json; "
                          "personalidade em universo-palito/biblias.md). Obrigatório em vídeo novo do zero")
    voice: str = Field("pf_dora", description="voz Kokoro pt-br: pf_dora (fem.), pm_alex, pm_santa (masc.)")
    speed: float = Field(1.05, ge=0.7, le=1.4)
    intonation: float = Field(0.0, ge=0.0, le=2.0, description="entonação: quanto o tom de cada frase varia com o clima "
                              "e a pontuação (0 = voz como sai do Kokoro). O canal preenche (voz.entonacao)")
    brand: str | None = None
    format: Literal["vertical", "wide", "map", "stage"] = Field(
        "vertical", description="vertical 1080x1920 (shorts, explainer-v1), wide 1920x1080 (YouTube, documentary-v1) "
                                "ou map 1080x1920 (câmera sobre mapa de satélite, map-v1) ou stage 1080x1920 (só o boneco "
                                "apresentador num palco escuro, stage-v1: teste de animação e vídeos de fala)")
    region: tuple[float, float, float, float] | None = Field(
        None, description="map: oeste, sul, leste, norte (graus) do mapa base; cubra todos os lugares com folga")
    places: dict[str, Place] = Field({}, description="map: lugares citados pelas cenas geo")
    vehicle: Literal["ship", "plane", "army", "dot", "none"] = Field("ship", description="map: ícone na ponta da rota")
    map_tilt: int = Field(0, ge=0, le=50, description="formato map: câmera em perspectiva (graus, ~30–40): o mapa inclina e o boneco anda grande sobre ele")
    map_max_zoom: float = Field(1.6, ge=1, le=20, description="map: ampliação máxima do mapa base. Aumente para enquadrar cidades próximas em episódios com travessias continentais; a imagem de satélite fica mais suave no zoom")
    map_borders: list[str] = Field([], description="map v2: países (ISO3, ex. BRA) com as divisas dos estados sempre desenhadas, finas")
    map_engine: Literal["v1", "v2"] = Field("v2", description="map: v2 (PADRÃO desde 2026-12-08) = Terra inteira colorida: abre no "
                                                               "globo, mergulha na região, viagens longas pelo globo, territórios em peça com nome, bandeiras, setas, "
                                                               "marcadores, pódio, mancha e clones (campos 'map v2' das cenas geo; ficha: "
                                                               "`studio repertorio --id mapa:v2`); v1 = mapa plano escuro antigo, só para reproduzir vídeos antigos")
    map_motion_blur: bool = Field(True, description="map v2: borrão de movimento automático nos voos rápidos da câmera")
    flag_files: dict[str, str] = Field({}, description="map v2 (map e cenas geo): bandeira de ÉPOCA por território, "
                                                       "usada pelo `fill_flag` antes de baixar a atual do Commons: "
                                                       "{\"Brazil\": \"projects/<slug>/assets/media/bandeira-imperio.png\"} "
                                                       "(chave = nome do país/estado em inglês ou português)")
    publicacao: Publish = Field(default_factory=Publish, description="textos de publicação e capa (studio pacote); nada é postado")
    guide: bool = Field(True, description="boneco palito apresentador em todo vídeo do zero (fala, aponta, reage, solta objetos da mão)")
    outro: str = Field("", description="chamada final embaixo da última frase no fechamento (ex.: siga para mais)")
    cta_box: Literal["", "comentario", "seguir"] = Field(
        "", description="vertical: chamada para ação ENCENADA no fechamento (refs. de edição): comentario = caixa de "
                        "comentário digitando `cta_text` e respostas em cascata; seguir = botão SEGUIR clicado")
    cta_text: str = Field("", max_length=28, description="comentario: palavra-chave digitada na caixa (ex.: 'NUVEM')")
    cta_at: str = Field("", description="palavra da última cena em que a caixa entra (vazio = 0,8 s após o início dela)")
    caption_style: Literal["word-highlight", "karaoke", "minimal", "none"] = "karaoke"
    backdrops: Literal["auto", "off"] = Field("auto", description="wide: foto escurecida atrás das cenas de texto")
    sfx: bool = Field(True, description="wide: efeitos sonoros (whoosh, impacto, subida, tique) gerados pelo studio")
    sfx_db: float = Field(-16.0, ge=-40, le=0, description="volume base dos efeitos sonoros")
    sfx_theme: Literal["padrao", "documentario"] = Field(
        "padrao", description="paleta dos efeitos: padrao (shorts, inclui pop/boing/bolha/brilho) ou documentario "
                              "(história/guerra: troca os sons cartunescos por baque, vento e tique discretos)")
    look: Literal["classic", "cinema"] = Field(
        "classic", description="identidade visual: classic (sans, marca-texto, fundo azul) ou cinema (documentário "
                               "histórico: serifa elegante, cor quente/sépia, película, capítulos em itálico + versais)")
    guide_sfx: bool = Field(True, description="sons do boneco (passos, objeto surgindo da mão, susto...), canal próprio")
    guide_sfx_db: float = Field(-20.0, ge=-40, le=0, description="volume base dos sons do boneco (abaixo dos do vídeo)")
    music: str | None = None
    music_db: float = Field(-22.0, ge=-40, le=-6)
    music_cues: list[MusicCue] = Field([], description="wide: trilha por trecho — cada item troca a música a partir da "
                                                       "cena `scene` (fusão de ~2 s); a 1ª cena sem item usa `music`")
    loudness_target_lufs: float = -14.0
    true_peak_dbtp: float = -1.5
    retention: Retention = Field(default_factory=Retention, description="contrato de retenção: cartão de conflito, "
                                                                        "grande pergunta e lista com ✓")
    scenes: list[Scene]
    sources: list[Source] = []

    @model_validator(mode="after")
    def _check_music_cues(self) -> "Script":
        ids = [sc.id for sc in self.scenes]
        pos = []
        for cue in self.music_cues:
            if cue.scene not in ids:
                raise ValueError(f"music_cues: cena '{cue.scene}' não existe")
            pos.append(ids.index(cue.scene))
        if pos != sorted(pos) or len(set(pos)) != len(pos):
            raise ValueError("music_cues: cenas fora de ordem ou repetidas")
        if self.music_cues and self.format != "wide":
            raise ValueError("music_cues: só no formato wide")
        return self

    @model_validator(mode="after")
    def _check_checklist(self) -> "Script":
        if self.retention.checklist:
            ids = {sc.id for sc in self.scenes}
            for it in self.retention.checklist.items:
                if it.scene not in ids:
                    raise ValueError(f"retention.checklist: cena '{it.scene}' não existe")
        return self

    @model_validator(mode="after")
    def _check_cta_format(self) -> "Script":
        if self.format != "vertical" and any(say.style == "cta" for scene in self.scenes for say in scene.say):
            raise ValueError("say com estilo 'cta' exige formato vertical")
        return self


# ── manifest.json ─────────────────────────────────────────────────────────────
class StepRecord(_Model):
    name: str
    cache_key: str
    inputs: dict[str, str] = Field(description="caminho -> sha256")
    params: dict
    outputs: list[str]
    tool_versions: dict[str, str] = {}
    started_at: str
    duration_s: float
    peak_rss_mb: float | None = None
    notes: str = ""


class Manifest(_Model):
    schema_version: int = SCHEMA_VERSION
    project: str
    steps: dict[str, StepRecord] = {}
    external_costs_usd: float = 0.0


ALL_CONTRACTS: dict[str, type[BaseModel]] = {
    "job": Job,
    "media": MediaInfo,
    "transcript": Transcript,
    "edit_plan": EditPlan,
    "script": Script,
    "manifest": Manifest,
}
