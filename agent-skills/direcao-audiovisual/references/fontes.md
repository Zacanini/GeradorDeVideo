# Fontes consultadas e decisões de adaptação

Consulta: **2026-11-27**. Pesquisa direta nos autores/documentação e no código local. Os links `main`
são mutáveis; nenhum commit imutável foi fixado nesta pesquisa. Antes de importar código na parte 2,
reconfira o arquivo e registre revisão/hash e origem do que for incorporado. Nesta parte, as receitas
são redação original aplicada ao estúdio; não foram copiados motores, mídia ou scripts upstream.

## Evidência externa

| ID | Fonte primária inspecionada | Decisão útil e limite |
|---|---|---|
| H1 | [Huashu SKILL 1.3.1](https://github.com/alchaincyf/huashu-art-motion/blob/main/SKILL.md) e [gramáticas](https://github.com/alchaincyf/huashu-art-motion/blob/main/references/09-%E8%A7%86%E9%A2%91%E5%8A%A8%E7%94%BB%E8%AF%AD%E6%B3%95.md) | Relacionar linguagem à explicação. Seus limites de duração e divisão por modelo não viram regras universais do estúdio |
| H2 | [Huashu: código y2_vox.js](https://github.com/alchaincyf/huashu-art-motion/blob/main/scripts/engine/clips/y2_vox.js) | Seleção de detalhe e câmera sobre acervo. O código é para seu motor Canvas; não é plugin do nosso renderer |
| H3 | [Huashu: código y1_kurzgesagt.js](https://github.com/alchaincyf/huashu-art-motion/blob/main/scripts/engine/clips/y1_kurzgesagt.js) | Destinos e mudanças de escala são explícitos; rede de nós não prova mecanismo físico. Adaptar princípios ao objeto explicado |
| S1 | [Shotcraft SKILL](https://github.com/Vincentwei1021/video-shotcraft/blob/main/SKILL.md) e [pipeline](https://github.com/Vincentwei1021/video-shotcraft/blob/main/references/pipeline.md) | Planejar antes da construção e preservar identidade. Foco em produto/UI; aplicar ao Palito exige tradução editorial |
| S2 | [Depth layer card](https://github.com/Vincentwei1021/video-shotcraft/blob/main/references/shots/camera/depth-layer-moves.md), [implementação TSX](https://github.com/Vincentwei1021/video-shotcraft/blob/main/demos/camera/depth-layer-moves/MultiplaneReal.tsx) e [overhead card](https://github.com/Vincentwei1021/video-shotcraft/blob/main/references/shots/camera/overhead-camera-moves.md) | Movimento com destino, profundidade e seleção. Código depende de Remotion/fixtures/texturas do projeto. As próprias cartas qualificam parâmetros como ponto de partida, com limites de validação |
| S3 | [Shotcraft: sound-design](https://github.com/Vincentwei1021/video-shotcraft/blob/main/references/sound-design.md) | Decidir ação/material/instante e ouvir no conjunto. Não adotar seu fluxo de download: manter biblioteca local e regras do usuário |
| R1 | [Motion Film: CRITIQUE](https://github.com/tonyprots/motion-film-skill/blob/main/reference/CRITIQUE.md) | Revisão independente precisa de material observado e cobertura explícita. Adaptar entregas ao `studio` |
| R2 | [Extreme Motion Design SKILL 2.0.0](https://github.com/dev-isaacmello/extreme-motion-design/blob/main/skills/extreme-motion-design/SKILL.md) | Direção e verificações são contratos diferentes. Não adotar Remotion/APIs de voz para cumprir essa ideia |
| G1 | [GSAP Timeline](https://gsap.com/docs/v3/GSAP/Timeline/) e [seek](https://gsap.com/docs/v3/GSAP/Timeline/seek()/) | Construir timeline consultável por tempo. API atual não substitui testar a versão 3.15.0 fixada no projeto |
| W1 | [W3C: Contrast Minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) | Referência para contraste de texto: 4,5:1 e exceção para texto grande. No vídeo há movimento/fundo variável; usar o alvo conservador e conferir em celular |

H1 foi usado como taxonomia, H2/H3 como inspeção de implementação e S2 como carta **e código**. Não alegar
que todos os estilos/catálogos desses repositórios foram auditados. Nenhuma demo externa foi executada,
nenhum desempenho foi reproduzido e nenhum vídeo promocional comprova resultado no nosso pipeline.
As receitas locais têm parâmetros e exemplos de autoria própria. Na parte 2 foram relidos G1 (seek),
H2 (y2_vox.js) e S2 (depth-layer-moves). A implementação `sets-motion.js` é original, sobre nosso motor
SVG/Guide/GSAP já instalado; não incorpora um runtime dos repositórios pesquisados. Não atribua a Huashu,
Shotcraft ou ao catálogo vendorizado o código local das trajetórias, suspensão, IK e encaixe de objetos.
Testes, exportações e medições locais ficam em `.data/auditorias/motion-parte2/`; consulte
[componentes](componentes.md) para capacidade e limites. Fontes externas não substituem essa evidência.

## Evidência local

- **L1:** [contracts.py](../../../src/studio/contracts.py), [sets.py](../../../src/studio/sets.py),
  [sets-brasil-games.js](../../../templates/hyperframes/shared/sets/sets-brasil-games.js),
  [sets.js](../../../templates/hyperframes/shared/sets/sets.js),
  [mapform.py](../../../src/studio/mapform.py), [geo.py](../../../src/studio/geo.py).
  Define o que o motor realmente aceita e desenha.
- **L2:** [bíblias aprovadas](../../../universo-palito/biblias.md),
  [guide.js](../../../templates/hyperframes/shared/guide.js) e
  [catálogo de cenários](../../../templates/hyperframes/shared/sets/catalog.json).
  Define identidade, gestos existentes e pontos de atuação.
- [Catálogo vendorizado](../../../templates/hyperframes/blocks/hyperframes.lock.json):
  origem local para reaproveitamento. Inspeções e limites em [inventário](inventario.md).
- [revisar.py](../../../src/studio/revisar.py): seus indicadores técnicos não medem qualidade artística.

## Papel das fontes seguintes

[Anidoodle](https://github.com/alexgreensh/anidoodle) e
[Motionsmith](https://github.com/manuvegax/motionsmith) foram conferidos documentalmente na discussão;
o SKILL de Motionsmith também foi relido nesta parte. Continuam na etapa de acabamento, sem pacote importado.
[iArt](https://github.com/iart-ai/motion-skills) continua como fonte pontual de especialização.
Dados de rios/fronteiras e modelo NASA pertencem à etapa cartográfica posterior. Não atribua a esta
entrega integração, validação de render ou aquisição desses recursos.
