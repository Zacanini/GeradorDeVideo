# Plano RunPod — GPU alugada para voz, ferramentas de cinema e render

**(2026-12-13, Claude Opus 5.5 — Claude Code)** · Plano em uso. Substitui, na prática, as fases do
`PLANO_ESTUDIO_HIBRIDO_GPU.md` (2026-11-30): não haverá cópia isolada do repositório; a nuvem entra como mais um
executor do mesmo estúdio, pelo comando `studio nuvem`. O plano antigo segue como referência de riscos.

## Princípio

- **A inteligência fica no PC.** O agente (Claude Code) escreve roteiro, dirige, revisa e decide. A RunPod só executa
  as etapas mecânicas pesadas: gerar voz, transcrever, ampliar fotos, gerar profundidade/clipes, renderizar.
- **O GitHub guarda só a receita da imagem.** Código e projeto vão do PC para a máquina por SSH a cada uso
  (`studio nuvem enviar`); resultados voltam com `studio nuvem trazer`.
- **Custo sob controle:** toda máquina nasce com prazo de desligamento (`stopAt`, a RunPod desliga sozinha);
  `desligar` apaga a máquina e recusa se há resultado não trazido. Antes de cada uso pago, o agente informa o tempo
  de máquina previsto. Só Secure Cloud (a Community não aceita novos hosts).
- **Divisão:** conta, crédito, chaves e cadastros no site são do usuário; o agente não mexe em pagamento nem senha.

## Fases

| # | Entrega | Critério de saída | Custo previsto | Quem |
|---|---|---|---|---|
| 0 | Conta RunPod com crédito; `RUNPOD_API_KEY=` no `.env` | `studio nuvem gpus` lista placas | 0 | Usuário |
| 1 | Conexão: imagem no GHCR privado (workflow do GitHub), credencial do GHCR cadastrada na RunPod (`RUNPOD_REGISTRY_ID`), imagem local reconstruída | ligar → enviar → `rodar -- doctor` → trazer → desligar funcionando; máquina some da conta | ~US$ 1 | Agente (+ usuário cadastra a credencial no site) |
| 2 | Volume de rede para modelos (num datacenter fixo) e camada de GPU na imagem; teste cego de vozes: Qwen3-TTS, Chatterbox Multilingual, F5-TTS pt-br × Kokoro, mesmas 5 frases (pergunta, tensão, nome próprio, data, número) | Usuário escolhe a voz pelo ouvido; tempo e custo por minuto de áudio registrados | ~US$ 2 | Agente; usuário escolhe |
| 3 | Render na nuvem: o mesmo trecho da Guerra do Paraguai com `--browser-gpu` e `--gpu` (NVENC) × notebook | Quadros comparados sem diferença visível; tempo e custo medidos; decisão de usar ou não para o render | ~US$ 2 | Agente |
| 4 | Ferramentas de cinema (indispensáveis): Real-ESRGAN (ampliar fotos antigas), Depth Anything (2.5D), Wan2.2 (clipes curtos), Whisper na GPU — cada uma vira comando do estúdio e entra no repertório | Cada ferramenta testada em material real do próximo tema e aprovada pela revisão de quadros | ~US$ 3–5 | Agente |
| 5 | Vídeo de ~30 min, cinematográfico, história do Brasil (tema a escolher), produzido com voz e ferramentas novas | QC limpo, revisão independente, pacote; nada publicado sem o ok | a medir na fase 3 | Agente; usuário aprova o tema |

Cada fase só começa quando a anterior cumpre o critério. Os valores são estimativas; o custo real de cada fase é
anotado no `CHECKPOINT.md`.

## Já feito (fase 1, parte local)

`studio nuvem` (`src/studio/nuvem.py`, testes em `tests/test_nuvem.py`), imagem `docker/cloud/` (estúdio + SSH) e
workflow manual `.github/workflows/imagem-nuvem.yml`. A API REST v2 foi conferida na documentação da RunPod.

## Pendências conhecidas

- Confirmar na fase 1: se a RunPod cobra o tempo de download da imagem; caminho da API para credencial de registro
  (por ora, cadastrar no site e usar o ID).
- Confirmar na fase 3: NVENC e GPU do Chrome dentro do container (`nvidia-smi`, `ffmpeg -encoders`, render de teste).
- Modelos de voz e de imagem: licenças registradas na escolha (F5-TTS base e XTTS são não comerciais).
