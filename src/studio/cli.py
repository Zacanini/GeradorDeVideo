"""Ponto de entrada da CLI `studio`.

Saída padrão: JSON compacto (para agentes). Erros esperados: mensagem curta em stderr, exit 1.
Imports dos módulos pesados são tardios para o `doctor` funcionar mesmo com dependências quebradas.
"""

from __future__ import annotations

import argparse
import json
import sys

from studio import __version__, doctor


def _ms(value: str) -> int:
    """Aceita ms inteiros ('90000'), segundos ('90s') ou mm:ss / h:mm:ss."""
    v = value.strip()
    if v.endswith("ms"):
        return int(v[:-2])
    if v.endswith("s"):
        return int(round(float(v[:-1]) * 1000))
    if ":" in v:
        total = 0
        for part in v.split(":"):
            total = total * 60 + int(part)
        return total * 1000
    return int(v)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="studio", description="Estúdio de vídeo local operado por agentes.")
    parser.add_argument("--version", action="version", version=f"studio {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("doctor", help="Verifica ferramentas, versões, modelos e recursos.")
    p.add_argument("--json", action="store_true", help="Saída JSON (para agentes).")

    p = sub.add_parser("new", help="Cria projeto e copia o original para source/ (somente leitura).")
    p.add_argument("slug")
    p.add_argument("--source", required=True, help="arquivo dentro do repositório, ex.: inbox/video.mp4")
    p.add_argument("--mode", default="long-to-shorts", choices=["long-to-shorts", "short-polish", "brief-to-video"])
    p.add_argument("--rights", required=True, choices=["confirmed", "test-only"],
                   help="confirmed = direitos de uso confirmados; test-only = proibido publicar")
    p.add_argument("--language", default="pt")
    p.add_argument("--notes", default="")

    p = sub.add_parser("broll", help="Planejador de B-roll: lugares (mapa), datas, números e pessoas da narração")
    p.add_argument("slug")

    p = sub.add_parser("sync", help="Sincronia fala × visual: frase por frase o que entra na tela; alertas -> plan/sync.md")
    p.add_argument("slug")

    p = sub.add_parser("direcao", help="Valida plano editorial contra o roteiro; não renderiza nem aprova o vídeo")
    p.add_argument("slug")
    p.add_argument("--plano", help="JSON de direção relativo ao workspace (padrão: plan/direction.json do projeto)")

    p = sub.add_parser("repertorio", help="Consulta o acervo existente e novo pelo mesmo catálogo")
    p.add_argument("--receita")
    p.add_argument("--consulta", default="")
    p.add_argument("--formato", choices=["vertical", "wide", "map", "stage"])
    p.add_argument("--id", help="Ficha completa: set:pendulo, set:motion-fluxo etc.")

    p = sub.add_parser("evolucao", help="Estado verificável do plano audiovisual em andamento")
    p.add_argument("action", choices=["status","iniciar"], nargs="?", default="status")
    p.add_argument("--verificar-fechamento", action="store_true", help="Sai com erro enquanto etapas 1/2 tiverem cobertura pendente")

    p = sub.add_parser("motion", help="Receitas executáveis e galeria técnica isolada, sem alterar episódios")
    p.add_argument("action", choices=["demo", "list", "compare"], nargs="?", default="list")
    p.add_argument("--render", action="store_true", help="Renderiza a galeria técnica com cache")
    p.add_argument("--format", choices=["vertical", "wide"], default="vertical")
    p.add_argument("--fps", type=int, choices=[15, 30], default=15)
    p.add_argument("--workers", type=int, choices=[1, 2, 3, 4], default=2)
    p.add_argument("--source", default="curiosidades-encontro-aguas", help="compare: projeto com voz já existente")
    p.add_argument("--scene", default="correntes", help="compare: cena do cenário confluencia-rio")

    p = sub.add_parser("sets", help="Cenários desenhados (cena set): catálogo de ações/pontos; `gallery` renderiza a conferência")
    p.add_argument("action", nargs="?", choices=["list", "gallery"], default="list")
    p.add_argument("--names", default="", help="gallery: cenários separados por vírgula (vazio = todos)")
    p.add_argument("--fps", type=int, default=10)
    p.add_argument("--vertical", action="store_true", help="gallery: confere no formato vertical (9:16)")

    p = sub.add_parser("canais", help="Universo Palito: canais e personas (list | show <canal> | suggest \"tema\" | check <slug> | caderno <canal> | avatar | banner)")
    p.add_argument("action", nargs="?", choices=["list", "show", "suggest", "check", "caderno", "avatar", "banner"], default="list")
    p.add_argument("arg", nargs="?", default="", help="show/caderno: canal; suggest: texto do tema; check: projeto")

    p = sub.add_parser("revisar", help="Setor de qualidade: relatório curto da prévia (ou --final) + folha de quadros suspeitos.")
    p.add_argument("slug")
    p.add_argument("--final", action="store_true", help="revisa output/<slug>.mp4 em vez da prévia")

    p = sub.add_parser("fila", help="Fila de produção: add <slug> [--etapas ...] | run [--esperar s] | status | cancel <id>")
    p.add_argument("action", choices=["add", "run", "status", "cancel"])
    p.add_argument("arg", nargs="?", default="", help="add: projeto; cancel: id do trabalho")
    p.add_argument("--etapas", default="", help="narrate,storyboard,preview,final,pacote,leve (padrão: narrate,storyboard,preview,leve)")
    p.add_argument("--esperar", type=int, default=300, help="run: segundos ocioso antes de sair")

    p = sub.add_parser("pacote", help="Pacote de publicação (capa + textos para Shorts, Reels e TikTok). Não posta nada.")
    p.add_argument("slug")
    p.add_argument("--so", default="", choices=["", "capa", "textos"])

    p = sub.add_parser("nuvem", help="GPU alugada na RunPod: chave | gpus | ligar | estado | enviar | rodar | log | trazer | desligar")
    p.add_argument("action", choices=["chave", "gpus", "ligar", "estado", "enviar", "rodar", "script", "log", "esperar",
                                      "trazer", "desligar", "tarefa"])
    p.add_argument("arg", nargs="*", default=[], help="enviar/trazer: projeto; rodar: -- <comando do studio>")
    p.add_argument("--gpu", default="NVIDIA GeForce RTX 4090")
    p.add_argument("--minutos", type=int, default=90, help="ligar: prazo máximo; a RunPod para a máquina sozinha")
    p.add_argument("--imagem", default="")
    p.add_argument("--disco", type=int, default=80)
    p.add_argument("--nuvem", default="SECURE", choices=["SECURE", "COMMUNITY"])
    p.add_argument("--modelos", action="store_true", help="enviar: copia também /models/kokoro")
    p.add_argument("--linhas", type=int, default=30)
    p.add_argument("--forcar", action="store_true", help="desligar mesmo com resultado não trazido")

    p = sub.add_parser("study", help="Estuda o estilo de um vídeo de referência: cortes, planos em grade, paleta, fala")
    p.add_argument("slug")
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("fetch", help="Baixa vídeo por URL (yt-dlp, maior resolução) e cria o projeto. Rede: pedir aprovação.")
    p.add_argument("url")
    p.add_argument("slug")
    p.add_argument("--rights", required=True, choices=["confirmed", "test-only"],
                   help="confirmed = vídeo próprio/licenciado; test-only = proibido publicar")
    p.add_argument("--max-height", type=int, default=2160, help="limite do lado menor (2160 = 4K, vale p/ vertical)")
    p.add_argument("--mode", default="long-to-shorts", choices=["long-to-shorts", "short-polish", "brief-to-video"])
    p.add_argument("--language", default="pt")
    p.add_argument("--notes", default="")

    p = sub.add_parser("ingest", help="probe + hash + áudio 16k + loudness + proxy 540p (com cache).")
    p.add_argument("slug")
    p.add_argument("--force", action="store_true", help="ignora o cache")
    p.add_argument("--skip-proxy", action="store_true")

    p = sub.add_parser("transcribe", help="Transcrição faster-whisper (CPU int8), com cache.")
    p.add_argument("slug")
    p.add_argument("--model", default=None, help="padrão: $STUDIO_WHISPER_MODEL (large-v3)")
    p.add_argument("--start", type=_ms, default=None, help="início do trecho (benchmark), ex.: 5:00")
    p.add_argument("--end", type=_ms, default=None, help="fim do trecho (benchmark), ex.: 7:00")
    p.add_argument("--beam-size", type=int, default=None)
    p.add_argument("--batch-size", type=int, default=None,
                   help="0 = sequencial; N>0 = pipeline em lote (padrão: $STUDIO_WHISPER_BATCH ou 0)")
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("candidates", help="Propõe janelas de corte com score explicável (sem LLM).")
    p.add_argument("slug")
    p.add_argument("--min", type=int, default=25, help="duração mínima (s)")
    p.add_argument("--max", type=int, default=60, help="duração máxima (s)")
    p.add_argument("--top", type=int, default=15)
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("captions", help="Legenda precisa (large-v3) só nos clips do edit_plan.")
    p.add_argument("slug")
    p.add_argument("--clip", default=None)
    p.add_argument("--model", default=None, help="padrão: $STUDIO_CAPTION_MODEL (large-v3)")
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("draft", help="Renderiza os clips do edit_plan (9:16 + legendas) e roda QC.")
    p.add_argument("slug")
    p.add_argument("--clip", default=None)
    p.add_argument("--quality", default="standard", choices=["draft", "looks", "standard", "delivery", "high"])
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("polish", help="short-polish: legenda do vídeo todo + cortes de pausas/vícios/repetições no edit_plan.")
    p.add_argument("slug")
    p.add_argument("--clip", default=None)
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("brief", help="brief-to-video: cria projeto sem vídeo de origem (o agente escreve plan/script.json).")
    p.add_argument("slug")
    p.add_argument("--title", required=True)
    p.add_argument("--language", default="pt")
    p.add_argument("--notes", default="")
    p.add_argument("--canal", default="", help="canal do Universo Palito (ciencia, historia, filosofia, tecnologia, curiosidades)")
    p.add_argument("--cartao", default="", help="embalagem: cartão de conflito do quadro 0 (retention.hook_card), "
                                                "até 2 linhas separadas por | e 5 palavras, ex.: \"3 PAÍSES|CONTRA 1\"")
    p.add_argument("--pergunta", default="", help="embalagem: a grande pergunta que o vídeo responde (retention.big_question)")

    p = sub.add_parser("storyboard", help="Um quadro por cena do roteiro -> previews/storyboard*.png (aprovação).")
    p.add_argument("slug")
    p.add_argument("--chapter", type=int, default=None, help="wide: só este capítulo (1 = o primeiro)")

    p = sub.add_parser("voices", help="Teste cego de vozes: mesmo texto em vários motores -> previews/vozes/.")
    vsub = p.add_subparsers(dest="voices_cmd", required=True)
    q = vsub.add_parser("test")
    q.add_argument("slug")
    q.add_argument("--text", default=None)
    q.add_argument("--voices", default=None, help="lista motor:voz separada por vírgula (ex.: kokoro:pm_alex,kokoro:pf_dora)")
    q = vsub.add_parser("personas", help="Universo Palito: a amostra de cada canal na voz, velocidade, clima e pausa da persona")
    q.add_argument("--slug", default="teste-vozes-personas")
    q.add_argument("--canais", default="", help="só estes canais (vírgula); vazio = todos")

    p = sub.add_parser("images", help="Imagens do Wikimedia Commons com licença livre registrada.")
    isub = p.add_subparsers(dest="images_cmd", required=True)
    q = isub.add_parser("search", help="Lista candidatas e monta previews/images_<consulta>.png numerada.")
    q.add_argument("slug")
    q.add_argument("query")
    q.add_argument("--limit", type=int, default=12)
    q.add_argument("--min-width", type=int, default=1200)
    q.add_argument("--free-only", action="store_true", help="só domínio público/CC0/CC BY/CC BY-SA")
    q = isub.add_parser("find", help="Várias buscas num container: --queries arquivo.json (lista de consultas).")
    q.add_argument("slug")
    q.add_argument("--queries", required=True, help="JSON com lista de consultas (caminho no repositório)")
    q.add_argument("--limit", type=int, default=6)
    q.add_argument("--sheets", action="store_true", help="também monta as grades numeradas")
    q = isub.add_parser("fetch", help="Baixa várias: --picks arquivo.json [{name, title} | {name, query, n}].")
    q.add_argument("slug")
    q.add_argument("--picks", required=True)
    q = isub.add_parser("get", help="Baixa 'File:...' para assets/media/<nome> + .license.json.")
    q.add_argument("slug")
    q.add_argument("title")
    q.add_argument("--name", required=True)

    p = sub.add_parser("geo", help="Mapas: NASA Blue Marble + Natural Earth em /models/geo (estilo mapa).")
    gsub = p.add_subparsers(dest="geo_cmd", required=True)
    q = gsub.add_parser("pull", help="Baixa blocos 500 m/px (padrão B1,C1), mundo 2 km/px e Natural Earth (rede).")
    q.add_argument("--tiles", default=None, help="blocos A1..D2 separados por vírgula")
    q.add_argument("--bathy", action="store_true", help="versão com relevo do fundo do mar (oceano claro, map-v2)")
    q = gsub.add_parser("flags", help="Baixa do Commons as bandeiras das cenas com `fill_flag` (rede: "
                                      "$env:STUDIO_NETWORK_MODE='bridge'); storyboard/render usam offline.")
    q.add_argument("slug")
    p = sub.add_parser("narrate", help="Narração local Kokoro (pt-br) por cena + tempos das palavras.")
    p.add_argument("slug")
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("produce", help="Mixa, compõe as cenas (explainer-v1 ou documentary-v1), renderiza, QC e créditos.")
    p.add_argument("slug")
    p.add_argument("--quality", default="standard", choices=["draft", "looks", "standard", "delivery", "high"])
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--force", action="store_true")
    p.add_argument("--preview", action="store_true",
                   help="prévia rápida (vertical, wide e mapa): draft a 15 fps em previews/<slug>_previa.mp4")

    p = sub.add_parser("compare", help="Vídeo antes/depois lado a lado de cada clip renderizado.")
    p.add_argument("slug")
    p.add_argument("--clip", default=None)

    p = sub.add_parser("framing", help="Enquadramento por rosto/cena (face-auto) -> plan/clips/<id>/framing.json.")
    p.add_argument("slug")
    p.add_argument("--clip", default=None)
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("transcript-derive", help="Regenera srt/txt/hyperframes dos transcripts (sem modelo).")
    p.add_argument("slug")

    p = sub.add_parser("bench-compare", help="Compara transcrições de benchmark (concordância, tempo, RAM).")
    p.add_argument("slug")
    p.add_argument("--reference", default=None, help="trecho do nome do arquivo de referência")

    p = sub.add_parser("models", help="Modelos locais (download só com `pull`).")
    msub = p.add_subparsers(dest="models_cmd", required=True)
    pp = msub.add_parser("pull", help="Baixa um modelo Whisper para o volume /models (rede).")
    pp.add_argument("name", nargs="?", default=None)
    msub.add_parser("list", help="Lista modelos já baixados.")

    p = sub.add_parser("status", help="Resumo do projeto: job, etapas concluídas e tempos.")
    p.add_argument("slug")

    sub.add_parser("schemas", help="Exporta JSON Schemas dos contratos para contracts/.")

    p = sub.add_parser("render-smoke", help="Renderiza o template de fumaça (10 s, 1080x1920) e valida.")
    p.add_argument("--quality", default="standard", choices=["draft", "looks", "standard", "delivery", "high"])
    p.add_argument("--workers", type=int, default=4)
    return parser


def _emit(data: object) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def _status(slug: str) -> dict:
    from studio.project import Project

    project = Project(slug).require()
    job = project.job()
    steps = project.manifest().steps
    return {
        "project": slug,
        "mode": job.mode,
        "status": job.status,
        "rights": job.rights,
        "steps": {name: {"duration_s": r.duration_s, "peak_rss_mb": r.peak_rss_mb, "at": r.started_at,
                         **({"notes": r.notes} if r.notes else {})} for name, r in steps.items()},
    }


def _schemas() -> dict:
    from pathlib import Path

    from studio.contracts import ALL_CONTRACTS
    from studio.project import WORKSPACE

    out_dir = WORKSPACE / "contracts"
    out_dir.mkdir(exist_ok=True)
    written = []
    for name, model in ALL_CONTRACTS.items():
        path = Path(out_dir, f"{name}.schema.json")
        path.write_text(json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
        written.append(f"contracts/{path.name}")
    return {"written": written}


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "doctor":
        report = doctor.run()
        print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else doctor.format_text(report))
        return 0 if report["ok"] else 1

    from studio.project import StudioError

    try:
        if args.command == "new":
            from studio.ingest import new_project

            _emit(new_project(args.slug, args.source, args.mode, args.rights, args.language, args.notes))
        elif args.command == "broll":
            from studio.broll import broll

            _emit(broll(args.slug))
        elif args.command == "sync":
            from studio.sync import sync

            _emit(sync(args.slug))
        elif args.command == "direcao":
            from studio.direction import check

            report = check(args.slug, args.plano)
            _emit(report)
            return 0 if report["estrutura_ok"] else 1
        elif args.command == "evolucao":
            from studio import evolucao

            report=evolucao.initialize() if args.action=="iniciar" else evolucao.status()
            _emit(report)
            if args.verificar_fechamento and not report["pode_fechar_1_2"]:
                return 1
        elif args.command == "repertorio":
            from studio.repertorio import query

            _emit(query(args.receita, args.consulta, args.formato, args.id))
        elif args.command == "motion":
            from studio import motion, sets

            if args.action == "compare":
                _emit(motion.comparison(args.source, args.scene, args.fps, args.workers, args.render))
            else:
                _emit(motion.gallery(args.render, args.format, args.fps, args.workers) if args.action == "demo"
                      else {k: v for k, v in sets.listing().items() if k in motion.PARAMS})
        elif args.command == "sets":
            from studio import sets

            if args.action == "gallery":
                _emit(sets.gallery([n for n in args.names.split(",") if n] or None, fps=args.fps, vertical=args.vertical))
            else:
                _emit(sets.listing())
        elif args.command == "revisar":
            from studio.revisar import revisar

            _emit(revisar(args.slug, args.final))
        elif args.command == "fila":
            from studio import fila

            if args.action == "add":
                _emit(fila.add(args.arg, [e for e in args.etapas.split(",") if e] or None))
            elif args.action == "run":
                _emit(fila.run(args.esperar))
            elif args.action == "cancel":
                _emit(fila.cancel(args.arg))
            else:
                _emit(fila.status())
        elif args.command == "canais":
            from studio import channels

            if args.action == "show":
                _emit(channels.show(args.arg))
            elif args.action == "suggest":
                _emit({"tema": args.arg, "canais": channels.suggest(args.arg)})
            elif args.action == "check":
                from studio.brief import load_script
                from studio.project import Project

                _emit({"project": args.arg, "persona_alertas": channels.check(load_script(Project(args.arg).require()))})
            elif args.action == "avatar":
                from studio.marca import avatars

                _emit(avatars())
            elif args.action == "banner":
                from studio.marca import banner

                _emit({"banner": banner()})
            elif args.action == "caderno":
                _emit({"canal": args.arg, "episodios": channels.notebook(args.arg)})
            else:
                _emit(channels.listing())
        elif args.command == "pacote":
            from studio.pacote import pacote

            _emit(pacote(args.slug, so=args.so))
        elif args.command == "nuvem":
            from studio import nuvem

            a, alvo = args.action, args.arg
            if a == "tarefa" and len(alvo) < 2:
                raise StudioError("nuvem tarefa <projeto> <comando do studio | script .sh> [args...]")
            if (a == "trazer" and len(alvo) != 1) or (a == "enviar" and len(alvo) > 1):
                raise StudioError(f"nuvem {a} <projeto>" + (" (ou sem projeto: só o código)" if a == "enviar" else ""))
            _emit({"chave": lambda: nuvem.chave(),
                   "gpus": lambda: nuvem.gpus(),
                   "ligar": lambda: nuvem.ligar(args.gpu, args.minutos, args.imagem, args.disco, args.nuvem),
                   "estado": lambda: nuvem.estado(),
                   "enviar": lambda: nuvem.enviar(alvo[0] if alvo else "", modelos=args.modelos),
                   "rodar": lambda: nuvem.rodar(alvo),
                   "script": lambda: nuvem.rodar(alvo, script=True),
                   "log": lambda: nuvem.log(args.linhas),
                   "esperar": lambda: nuvem.esperar(args.minutos),
                   "tarefa": lambda: nuvem.tarefa(alvo[0], alvo[1:], args.gpu, args.minutos,
                                                  script=bool(alvo[1:]) and alvo[1].endswith(".sh"),
                                                  disco=args.disco, modelos=args.modelos),
                   "trazer": lambda: nuvem.trazer(alvo[0]),
                   "desligar": lambda: nuvem.desligar(args.forcar)}[a]())
        elif args.command == "study":
            from studio.study import study

            _emit(study(args.slug, force=args.force))
        elif args.command == "fetch":
            from studio.fetch import fetch

            _emit(fetch(args.url, args.slug, args.rights, max_height=args.max_height, language=args.language,
                        notes=args.notes, mode=args.mode))
        elif args.command == "polish":
            from studio.polish import polish

            _emit(polish(args.slug, clip_id=args.clip, force=args.force))
        elif args.command == "brief":
            from studio.brief import brief_new

            _emit(brief_new(args.slug, args.title, language=args.language, notes=args.notes, canal=args.canal,
                            cartao=args.cartao, pergunta=args.pergunta))
        elif args.command == "storyboard":
            from studio.brief import storyboard

            _emit(storyboard(args.slug, chapter=args.chapter))
        elif args.command == "voices":
            from studio.voices import DEFAULT_TEXT, persona_test, voice_test

            if args.voices_cmd == "personas":
                _emit(persona_test(args.slug, [c for c in args.canais.split(",") if c] or None))
            else:
                _emit(voice_test(args.slug, text=args.text or DEFAULT_TEXT,
                                 voices=args.voices.split(",") if args.voices else None))
        elif args.command == "geo":
            from studio import geo

            if args.geo_cmd == "flags":
                from studio.flags import prefetch

                _emit(prefetch(args.slug))
            else:
                _emit(geo.pull(args.tiles.split(",") if args.tiles else None, bathy=args.bathy))
        elif args.command == "images":
            from studio import images

            if args.images_cmd in ("find", "fetch"):
                from studio.finish import WORKSPACE

                src = json.loads((WORKSPACE / (args.queries if args.images_cmd == "find" else args.picks)).read_text(encoding="utf-8"))
                _emit(images.find(args.slug, src, args.limit, args.sheets) if args.images_cmd == "find"
                      else images.fetch(args.slug, src))
            elif args.images_cmd == "search":
                _emit(images.search(args.slug, args.query, limit=args.limit, min_width=args.min_width, free_only=args.free_only))
            else:
                _emit(images.get(args.slug, args.title, args.name))
        elif args.command == "narrate":
            from studio.brief import narrate

            _emit(narrate(args.slug, force=args.force))
        elif args.command == "produce":
            from studio.brief import produce

            res = produce(args.slug, quality=args.quality, workers=args.workers, force=args.force, preview=args.preview)
            _emit(res)
            return 0 if res["qc_ok"] else 1
        elif args.command == "compare":
            from studio.draft import compare

            _emit(compare(args.slug, clip_id=args.clip))
        elif args.command == "ingest":
            from studio.ingest import ingest

            _emit(ingest(args.slug, force=args.force, skip_proxy=args.skip_proxy))
        elif args.command == "transcribe":
            from studio.transcribe import transcribe

            _emit(transcribe(args.slug, model=args.model, start_ms=args.start, end_ms=args.end,
                             force=args.force, beam_size=args.beam_size, batch_size=args.batch_size))
        elif args.command == "models":
            from studio.transcribe import models_list, models_pull

            _emit(models_pull(args.name) if args.models_cmd == "pull" else models_list())
        elif args.command == "candidates":
            from studio.candidates import candidates

            _emit(candidates(args.slug, min_s=args.min, max_s=args.max, top=args.top, force=args.force))
        elif args.command == "captions":
            from studio.captions import captions

            _emit(captions(args.slug, clip_id=args.clip, model=args.model, force=args.force))
        elif args.command == "draft":
            from studio.draft import draft

            summary = draft(args.slug, clip_id=args.clip, quality=args.quality, workers=args.workers,
                            force=args.force)
            _emit(summary)
            return 0 if summary["all_ok"] else 1
        elif args.command == "framing":
            from studio.draft import framing

            _emit(framing(args.slug, clip_id=args.clip, force=args.force))
        elif args.command == "transcript-derive":
            from studio.transcribe import transcript_derive

            _emit(transcript_derive(args.slug))
        elif args.command == "bench-compare":
            from studio.transcribe import bench_compare

            _emit(bench_compare(args.slug, args.reference))
        elif args.command == "status":
            _emit(_status(args.slug))
        elif args.command == "schemas":
            _emit(_schemas())
        elif args.command == "render-smoke":
            from studio.render import render_smoke

            report = render_smoke(quality=args.quality, workers=args.workers)
            _emit(report)
            return 0 if report["ok"] else 1
        else:
            return 2
    except StudioError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    return 0
