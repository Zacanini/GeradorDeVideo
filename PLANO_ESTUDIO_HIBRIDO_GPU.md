# Plano da nova versão do estúdio com execução local e GPU na nuvem

Data: 2026-11-30. Estado: proposta de implementação para avaliação. Implementação não iniciada.

Construir uma versão isolada do GeradorDeVideo, operada pelo Claude Code ou Codex local, que distribua trabalhos completos entre o computador e containers na Runpod. Combinar cenas editáveis por código, mídia gerada por modelos e animações sobre mapas. Quando a fala exigir uma capacidade ausente, criar e revisar o recurso e incorporá-lo ao mesmo catálogo usado nas próximas produções.

O planejamento não contrata recursos, não autoriza gastos e não inicia produção. A produção do Claude e o objetivo `evolucao-audiovisual-2026-11` permanecem com seus estados atuais; esta frente não fecha nem substitui a auditoria E1/E2.

## 1. Escopo e decisões

### Escolhas do usuário

- Nova versão isolada, aproveitando o sistema atual.
- Agente e harness locais orquestram a nuvem por terminal.
- Baixo custo, menos espera e possibilidade de usar modelos e efeitos mais exigentes.
- Suporte conjunto a animação editável por código e clipes gerados por IA, inclusive na mesma cena.
- Animação de rios e outras ações dentro do mapa, sincronizadas à fala.
- Acervo ampliado durante a produção: buscar, adaptar ou criar, revisar e reutilizar.
- Avaliar quais etapas de CPU devem continuar no notebook.

### Propostas técnicas deste plano

- Começar com Pods por lote; executor local continua disponível.
- Um trabalho pesado e um Pod de processamento por vez no primeiro protótipo. Novos limites de paralelismo dependem de medição e revisão do custo.
- Motor atual como ponto de partida; trocar componentes conforme evidência, preservando contratos e resultados existentes.
- Modelos com pesos executados nos nossos containers; Runpod fornece infraestrutura. Catálogo de provedores preparado para extensões futuras.
- Sem dashboard novo, treinamento automático de pesos ou migração integral de projetos na primeira entrega.
- CLI e protocolos versionados. Os comandos novos descritos aqui são interfaces propostas, ainda inexistentes.

## 2. Pontos que precisam estar resolvidos

| Ponto | Decisão proposta e evidência necessária |
|---|---|
| Custo completo | Contabilizar inicialização, preparação, modelos, transferências, execução, espera e armazenamento. Separar estimativa, reserva e cobrança conciliada. |
| Notebook desconectado | Trabalho remoto persistente e parada por prazo que funcione com o controlador local desligado. Testar esse cenário antes de produção paga. |
| Interrupção no resultado | Saídas concluídas ficam em armazenamento persistente; baixar depois sem refazer o trabalho. |
| Hardware disponível | Verificar CPU, RAM, VRAM, driver, acesso gráfico, codificador, disco e região; não aceitar apenas `nvidia-smi` como prova do render. |
| GPU indisponível | Aguardar com prazo ou escolher alternativa dentro de lista e preço autorizados. Não subir automaticamente para hardware mais caro. |
| Internet | Medir ida e volta; enviar arquivos por hash e evitar transportar quadros brutos entre notebook e nuvem. |
| Compatibilidade | Separar ambientes de voz, geração e render; fixar versões e imagens por digest. |
| Crescimento do acervo | Distinguir arquivo gerado, componente integrado e recurso validado. Só o último entra na seleção automática de produção. |
| Código criado pelo agente | Executar em ambiente restrito, com entradas delimitadas, limites de tempo/memória e sem credenciais de infraestrutura. |
| Estilo e precisão | Conservar identidade do Palito, voz por persona, geografia, fatos, legibilidade e sincronização; mais processamento não substitui direção. |

## 3. Distribuição do trabalho

| Camada | Local inicial | Responsabilidade |
|---|---|---|
| Direção e controle | Notebook | Agente, skills, brief, roteiro, pesquisa, direção, orçamento e decisões de revisão. |
| Planejador | Notebook | Decompor fala em sujeito, ação e consequência; consultar o catálogo; preparar tarefas e dependências. |
| Controle de execução | Notebook | Manifestos, fila, cache, estimativa, envio, consulta e importação dos resultados. |
| Executor local | Docker local | Etapas leves e alternativa local explicitamente escolhida. |
| Executor remoto | Container na Runpod | Processar etapas pesadas com CPU/GPU da própria máquina. |
| Supervisor | Independente do chat | Aplicar prazo do Pod, estado do trabalho e parada da infraestrutura. |
| Catálogo e revisão | Notebook | Aprovar candidatos, registrar capacidades, incorporar resultados e preservar finais anteriores. |

Render com CPU e GPU acontece na mesma máquina por trabalho. O notebook não atua como CPU/RAM adicional de um modelo executado na Runpod. A escolha de executor acontece entre etapas, sem tentar encaminhar chamadas gráficas individuais pela internet.

O núcleo usa uma interface de executor (`submit`, `status`, `logs`, `cancel`, `collect`), com implementações local e Runpod. As ferramentas mecânicas não precisam conhecer o harness. O mesmo protocolo deve servir a Claude Code e Codex.

## 4. Instalação e persistência

- Construir imagens antes da sessão de GPU sempre que possível. Separar render, voz e geração visual quando suas dependências exigirem; não presumir Docker aninhado no Pod.
- Guardar código e dependências da imagem fora do ponto de montagem persistente. Um volume em `/workspace` não pode ocultar a instalação da aplicação.
- Guardar pesos por revisão e hash em volume persistente; baixar apenas ausências após a autorização aplicável. Código de bootstrap verifica integridade e compatibilidade.
- Reservar armazenamento temporário rápido para quadros e intermediários, configurado como `/scratch`. Resultados concluídos e registros de recuperação ficam persistidos antes de liberar o processamento.
- Escolher região, tipo de nuvem e GPU junto com o armazenamento. Network volumes para Pods têm restrições de disponibilidade e são documentados para Secure Cloud; não presumir que o preço da captura inclui essa configuração [R3].
- Manter cópia local dos recursos aprovados e resultados. Retenção e limpeza são explícitas; apagar arquivos continua exigindo autorização.
- API e SSH usam credenciais fora do Git. Chaves do agente/harness não vão para os containers. A credencial para parar o Pod fica no componente de controle com o menor acesso disponível.

## 5. Contrato de trabalho e recuperação

Cada trabalho registra: `schema_version`, `job_id`, `idempotency_key`, projeto, etapa, revisão de origem, hashes das entradas, motor/modelo/revisão, digest da imagem, parâmetros, seed quando disponível, formato, resolução, fps, marcas em ms/frames inteiros, executor, orçamento, prazo e arquivos esperados.

Estados propostos: `prepared`, `submitted`, `running`, `succeeded`, `failed`, `cancelled`, `expired`. O recebimento e a importação local são registrados separadamente: terminar na nuvem não significa já estar baixado ou aprovado.

- Persistir o identificador antes de acompanhar a tarefa. Depois de timeout ou perda de conexão, consultar esse identificador antes de reenviar.
- Aplicar lock e deduplicação na admissão e na publicação do resultado. Não prometer execução exatamente uma vez em toda falha distribuída; limitar tentativas e reconciliar estados incertos.
- Worker remoto não depende de uma sessão SSH aberta. Usar processo supervisionado com estado persistente; sair do terminal ou do chat não mata o processamento.
- Transferir arquivos com manifesto, hash e confirmação. Importar primeiro para staging; promover atomicamente depois da conferência e da compatibilidade com o projeto.
- Não sincronizar de volta o repositório inteiro, nem sobrescrever planos/manifests alterados enquanto o trabalho rodava. Conflito de revisão exige decisão explícita.
- Original em `projects/<slug>/source/` continua somente leitura. A reconstrução mantém o plano de edição e seus vínculos com roteiro/direção, como exigido pelo projeto.
- Cache inclui parâmetros que afetam a saída: modelo, imagem, versão do código e caminho CPU/GPU/codificador quando relevante. Seed não garante equivalência de bytes entre hardwares; preservar o artefato efetivamente aprovado.
- Falha de rede tem repetição limitada; falta de memória pede replanejamento. Não reduzir resolução, trocar voz/modelo ou aumentar gasto silenciosamente.

## 6. Orçamento e desligamento

Separar três valores: teto da sessão de compute, teto por trabalho e custo mensal de armazenamento. Nenhum deles está aprovado nesta conversa.

Antes de provisionar, calcular a janela autorizada com preço observado, reserva de preparação/transferência e margem de parada. Registrar recurso, cotação, limite de duração e autorização. Não iniciar tarefa que ultrapasse a reserva restante. Armazenamento e serviços auxiliares têm tratamento próprio, pois parar a GPU não encerra toda cobrança [R1, R3].

O worker conclui o trabalho e persiste suas saídas; o controlador recolhe e verifica os arquivos e para a GPU, sem aguardar revisão artística com máquina ociosa. Se o download estiver impedido, preservar os resultados e parar o compute após a janela delimitada, permitindo coleta posterior.

O prazo máximo deve funcionar independentemente do notebook e do processo gerador. Confirmar o mecanismo suportado pela API/CLI efetivamente instalada: referências antigas e atuais podem divergir. Não presumir que terminar o processo encerra a cobrança do Pod. Se a plataforma não oferecer um prazo nativo verificável, usar supervisor externo independente, com custo/acesso declarados. Com falha da API de parada, registrar estado incerto, repetir dentro do limite e alertar; um teto calculado não é garantia absoluta contra indisponibilidade do provedor.

O teste de perda de conexão e parada da infraestrutura é portão de aceitação; a produção paga aguarda esse portão. Após a sessão, confirmar estado de compute e reconciliar o custo disponível na Runpod. Recursos persistentes permanecem listados com seu custo.

## 7. Voz, geração e composição

### Voz

Manter Kokoro e as vozes aprovadas como referência. Adicionar um provedor CUDA isolado para teste, selecionando modelo e revisão antes de qualquer download. Qwen3-TTS 1.7B é candidato, não escolha final; a documentação oferece português e controle de estilo [R6].

Comparar os mesmos trechos: pergunta, piada, frase séria, nome próprio e número. Avaliar sotaque PT-BR, naturalidade, consistência da persona, pronúncia, tempo e custo por minuto aprovado. Outra voz precisa de avaliação própria; não substituir a identidade do canal por ser um modelo maior.

Voz precede a sincronização definitiva. Após uma troca de áudio, recalcular alinhamento e invalidar apenas os caches dependentes, incluindo gestos/boca que utilizam o sinal.

### Geração visual

Suportar dois provedores complementares: criação de cena/código editável e geração de mídia raster/vídeo. O agente principal pode escrever código; um modelo de código executado na GPU é uma extensão a avaliar, com recursos próprios, não requisito para o primeiro protótipo.

Selecionar inicialmente um modelo de vídeo que caiba na configuração completa. Wan2.2-TI2V-5B é candidato documentado para 24 GB com offload; isso não comprova suficiência da RAM e do disco da oferta nem qualidade para nosso estilo [R7]. Não manter todos os modelos carregados simultaneamente no MVP.

Gerar primeiro um candidato de resolução/duração econômica. Revisar antes de escalar qualidade. Ancorar estilo em referências do Universo Palito e manter texto, fórmulas e medidas em camadas controláveis. O clipe gerado guarda procedência e parâmetros; ajustes posteriores podem exigir nova geração desse clipe.

### Compositor comum

Formato deve definir proporção, resolução e tempo. Mapa, vídeo, fotos, cenas programadas, Palito, gráficos e legendas tornam-se camadas combináveis na mesma timeline, respeitando compatibilidade do motor em cada fase. O contrato atual de `map` não aceita `set`; a mistura é implementação nova, não campo fictício no roteiro existente.

Cada camada define posição, ordem, início/fim, âncoras da fala e relação com a câmera. Usar montagem que evite recodificações desnecessárias. Medir rasterização do navegador separadamente da codificação: NVENC não substitui aceleração do desenho [R4, R5].

## 8. Mapas e acervo que cresce durante a produção

O planejador extrai a ação visual, não apenas uma palavra-chave. Procurar no catálogo único capacidades e limites compatíveis; uma foto de rio não resolve automaticamente uma explicação sobre direção do escoamento.

Ordem de resolução: reutilizar recurso adequado, parametrizar, combinar recursos, adaptar ou criar. Escolher a solução que demonstra a fala com custo proporcional; gerar um clipe por IA não é obrigatório quando dados e código resolvem melhor.

Exemplo de aceitação: fala sobre nascente, percurso e foz de um rio. Usar geometria geográfica com fonte e escala adequadas; animar revelação do traçado, sentido, câmera e destaque da foz nas âncoras da narração. Conferir projeção, localização, sentido e leitura no celular. Velocidade gráfica é ilustração, salvo dados que sustentem uma medição.

Salvar separadamente o componente genérico de percurso, a geometria do rio, a configuração da cena e eventuais clipes de apoio. O componente precisa aceitar outros dados sem reescrever sua lógica.

Ciclo de um recurso: `candidate` → `validated` → `deprecated`, com possibilidade de `rejected`. Guardar código/mídia, identificador, versão, interfaces aceitas, intenções e ações, parâmetros, limites, origem, modelo/seed quando aplicável, prévia, custo medido, dependências e evidências de revisão. Candidatos e rejeitados não entram na seleção automática como se fossem aprovados.

Validar esquema e contrato, render/seek em pontos críticos, movimento, semântica, legibilidade, áudio quando houver, custo e uso numa cena diferente da que motivou a criação. Código gerado roda sem acesso às credenciais, à rede por padrão ou a escrita fora da área do trabalho. A geração não altera automaticamente o núcleo, as skills ou a bíblia do canal.

Revisão independente acompanha as entregas audiovisuais conforme `agent-skills/direcao-audiovisual/references/revisao.md`. Revisão de plano não aprova imagem ou áudio. Incorporar apenas recursos que atingiram seu escopo de validação; catálogo e motor usam a mesma fonte. Ampliar o acervo não implica treinamento automático dos pesos do modelo.

## 9. Fases e critérios de saída

| Fase | Entrega concreta | Critério de saída |
|---|---|---|
| 0. Isolar o estado | Cópia independente com histórico e snapshot das mudanças pendentes; manifestos e volumes próprios. | Comparação de arquivos, branch/revisão e origem registrados; nenhuma escrita nos projetos/fila da produção atual. |
| 1. Contratos e executor local | Protocolo de trabalho, provedores, manifestos, cache e orçamento em modo de simulação. | Testes de hash, revisão divergente, deduplicação, expiração, importação interrompida e compatibilidade local. |
| 2. Infraestrutura Runpod | Imagem mínima, armazenamento, acesso, diagnóstico, trabalho remoto recuperável e desligamento independente. | Enviar trabalho pequeno, reconectar sem duplicar, recuperar arquivo por hash e confirmar parada mesmo sem controlador local. Teste pago requer orçamento e escopo autorizados. |
| 3. Render existente | Um trecho representativo de mapa e um de animação HTML no executor remoto. | Medição local versus remoto, CPU/GPU realmente utilizadas, visual comparável e custo total registrado; decisão por etapa. |
| 4. Voz alternativa | Kokoro versus um modelo CUDA, preservando o motor atual. | Amostras ouvidas e avaliadas, pronúncia/entonação verificadas e áudio realinhado; adoção depende da comparação. |
| 5. Composição e geração visual | Uma cena que mistura camadas editáveis com um clipe gerado por modelo. | Controle de tempo, estilo, texto e sincronização verificados em sequência, sem perder editabilidade das camadas programadas. |
| 6. Mapa e criação sob demanda | Rio animado criado a partir de lacuna e registrado como componente parametrizável. | Traçado e ação corretos; segundo caso reutiliza a capacidade; candidato reprovado fica fora do catálogo validado. |
| 7. Fluxo integrado | Um episódio de teste autorizado, do roteiro à coleta/QC/pacote, com reuso e criação do que faltar. | Evidência de direção, revisão independente do material real, custo, recuperação e reaproveitamento. Nada publicado automaticamente. |

Fases locais iniciais podem ser implementadas sem alugar GPU. Cada portão registra aprovado, pendente ou reprovado com evidência; dificuldade de uma fase não a transforma em concluída. Modelos e bibliotecas adicionais são decididos por necessidade, evitando instalar um catálogo inteiro antes da primeira medição.

### Como criar a cópia

Destino proposto: `D:\GeradorDeVideo-GPU`; nome e localização ainda podem mudar. Branch proposta: `codex/estudio-hibrido-gpu`. Não criar neste planejamento.

Um clone comum só traz commits. Capturar também mudanças rastreadas, arquivos não rastreados necessários e versões reais das skills em `agent-skills/`; excluir segredos e regenerar cópias de skills. Registrar hashes e rejeitar um snapshot incoerente se o Claude alterar arquivos durante a captura. Não fazer commit das mudanças de produção por conta desta frente.

Não copiar em massa todos os vídeos/modelos. Levar fixtures e recursos necessários de forma rastreável, sem mover/apagar originais. Usar nome próprio de Compose, volumes, diretórios de fila/scratch e saídas. A cópia deve funcionar sem depender de diretórios graváveis da versão original.

## 10. Medição e decisão de adoção

Para cada comparação, registrar hardware observado, versões, cena/áudio/entradas idênticas e caches frios/quentes separadamente. Medir: preparação, transferência, carregamento, geração, render de quadros, encode, coleta e tempo até material revisável; CPU/RAM/VRAM, tamanho e custo das tentativas.

Proposta de meta de velocidade para adotar o render remoto: reduzir ao menos à metade o tempo total até o resultado revisável, sem perda visual relevante, dentro do teto que o usuário definir. É critério proposto, não previsão. Para geração antes impraticável localmente, avaliar qualidade e custo por recurso aprovado em vez de exigir aceleração sobre uma referência inexistente.

Testar perda de conexão, repetição de envio, falta de memória, prazo esgotado, GPU indisponível, retorno parcial e falha da parada. Preservar saída concluída e evidência útil. Avaliação técnica e amostras isoladas não aprovam todo o sistema nem a produção audiovisual anterior.

## 11. Decisões antes da primeira execução paga

1. Teto de compute da sessão, limite por trabalho, margem de encerramento e teto mensal de armazenamento. Exemplo para discussão: US$ 5 de compute em testes, não autorizado nem apresentado como custo garantido.
2. GPU/preço máximo, região, RAM/disco suficientes e armazenamento compatível com a oferta real. Captura de US$ 0,90/h é referência do usuário, não preço contratado.
3. Modelo de voz e modelo visual iniciais, revisões, tamanhos dos downloads e ambiente necessário.
4. Registro de containers e forma de acesso; publicação de imagem e downloads seguem as autorizações do projeto. Credenciais são configuradas por mecanismo próprio, não coladas em documentos.
5. Cena/áudio de teste e parâmetros da comparação. Render e mídia de teste são executados quando autorizados; neste turno só foi preparado o plano.

A exceção de infraestrutura paga, quando autorizada para Runpod, precisa ficar documentada com o escopo. Ela não autoriza automaticamente outros provedores pagos ou APIs de geração. Não é preciso decidir já o modelo definitivo, paralelismo amplo ou Serverless para começar a base local.

## 12. Estado e próximo passo

- Concluído: levantamento de requisitos, consulta técnica, inspeção do código e esta proposta escrita.
- Pendentes: fases 0 a 7; nenhum benchmark novo executado.
- Próximo passo técnico proposto: fase 0, seguida dos contratos e executor local da fase 1, na cópia isolada.
- Ainda não executado: clone, instalações, publicação de imagem, downloads de modelos, contratação, render de teste e uso da Runpod.

## Referências

Documentação consultada em 2026-11-30. Confirmar preços, capacidades e interfaces antes do provisionamento.

- [R1 — Runpod: cobrança de Pods](https://docs.runpod.io/pods/pricing).
- [R2 — Runpod: imagens e templates próprios](https://docs.runpod.io/pods/templates/create-custom-template).
- [R3 — Runpod: network volumes e restrições](https://docs.runpod.io/storage/network-volumes).
- [R4 — NVIDIA: capacidades do driver em containers](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/docker-specialized.html).
- [R5 — Chrome: aceleração gráfica em ambiente headless](https://developer.chrome.com/blog/supercharge-web-ai-testing).
- [R6 — Qwen3-TTS: modelos e idiomas](https://github.com/QwenLM/Qwen3-TTS).
- [R7 — Wan2.2: geração e requisitos por modelo](https://github.com/Wan-Video/Wan2.2).
- [R8 — Runpod: SSH e transferências](https://docs.runpod.io/pods/configuration/use-ssh).
- [R9 — Runpod: CLI de Pods](https://docs.runpod.io/runpodctl/reference/runpodctl-pod).
- Base local: `AGENTS.md`, `ARCHITECTURE.md`, `compose.yaml`, `src/studio/render.py`, `src/studio/project.py`, `src/studio/fila.py` e protocolo de direção/revisão do projeto.
