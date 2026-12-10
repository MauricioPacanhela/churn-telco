# Guia visual das apresentações de estudos

Este guia descreve o visual e a forma de escrever da apresentação [Previsão de churn em telecom](https://claude.ai/artifact/QUw9rWrH3p8tqCHk9qEMrW). Ele serve para repetir o mesmo estilo em outros estudos, em qualquer ferramenta: Claude, Lovable, PowerPoint ou Google Slides.

O guia tem duas partes:
- **Como escrever** (seções 1 a 3). Vale para qualquer ferramenta.
- **Como desenhar** (seções 4 a 9). Traz os valores exatos de cor, fonte e tamanho.

---

## 1. Princípios

1. **O título é a conclusão.** Escreva "O primeiro ano é o período crítico", e não "Tempo de casa". Quem só ler os títulos deve entender o estudo inteiro.
2. **Todo gráfico é explicado ao lado.** O texto aponta o que olhar no gráfico ("a barra vermelha", "a linha tracejada") e só depois diz o que isso significa.
3. **Linguagem de quem não é da área.** Troque o termo técnico pelo efeito prático: "nota de corte" em vez de "limiar de decisão", "de cada 10 clientes, 3 ficam" em vez de "taxa de retenção de 30%".
4. **Todo número tem unidade e origem.** Dinheiro sempre com moeda (US$, R$). Premissas e fonte ficam no rodapé.
5. **Exemplo concreto antes da abstração.** Antes de mostrar a métrica, mostre um caso: "um cliente com 3 meses de casa e contrato mês a mês tem 70% de chance de cancelar".
6. **Diga o que não se sabe.** Premissas não medidas, associação que não é causa e hipóteses descartadas também são resultado.

## 2. Estrutura da apresentação

| Bloco | Conteúdo | Slides |
|---|---|---|
| Contexto | Capa com três números-chave; o problema de negócio | 2 |
| O que os dados mostram | Um slide por achado da análise exploratória | 3 a 4 |
| O modelo | O que é o modelo (com exemplos), quão bem ele funciona | 2 |
| Do modelo à decisão | Como a previsão vira ação, quanto rende, o que acontece se as premissas mudarem | 4 a 5 |
| O que explica | Variáveis mais importantes, hipóteses testadas, confiança nas probabilidades | 2 a 3 |
| Fechamento | Conclusão em quatro blocos e o próximo passo | 1 |

O ideal fica entre 14 e 16 slides. A capa e a conclusão usam fundo escuro, e o resto usa fundo claro.

## 3. Regras de texto

**Slide de gráfico.** A coluna ao lado do gráfico tem três pontos:

```
O GRÁFICO N MOSTRA QUE:
▌ [O que olhar] A barra vermelha, contrato mês a mês, chega a 42,7%.
▌ [Comparação] As barras cinzas ficam bem abaixo da linha tracejada da média.
▌ Na prática: [o que fazer com isso].
```

- Se o gráfico for difícil de ler (mapa de calor, curva ROC), troque o cabeçalho por **"Como ler o Gráfico N"**. Explique o que é cada eixo e cada cor antes do resultado.
- Use `<b>` só no número ou no termo que a pessoa deve reter, no máximo dois por ponto.
- Use no máximo 3 pontos por slide, com até cerca de 130 caracteres cada.
- O rodapé leva a base usada ("Teste: 1.409 clientes") e as premissas.
- As notas do apresentador trazem o roteiro falado, com o exemplo pronto para contar.

**Números.** Siga o formato brasileiro: `1.409`, `26,5%` e `US$ 76,3 mil`. Para números negativos, use o sinal de menos tipográfico (−), e não o hífen (-).

## 4. Cores

| Uso | Cor | Hex |
|---|---|---|
| Texto principal, fundo escuro | Azul-marinho | `#172033` |
| Fundo dos slides claros | Off-white | `#F7F7F4` |
| Cartões sobre fundo claro | Branco | `#FFFFFF` |
| Borda de cartões | Cinza-claro | `#E3E3DE` |
| Destaque, eyebrow, marcador | Azul | `#1B64BE` |
| Fundo de etiqueta / linha destacada | Azul-claro | `#E8F0FB` |
| Texto de corpo | Grafite | `#3D4757` |
| Rodapé, cabeçalhos secundários | Cinza | `#6B7280` |
| Número de alerta (ex.: taxa de churn) | Vermelho | `#C0392B` |
| Marcador de risco | Vermelho-vivo | `#EC4647` |

**Slides escuros:**

| Uso | Hex |
|---|---|
| Fundo | `#172033` |
| Cartões | `#1E2A42`, com borda `#34405A` |
| Títulos | `#F3F4F1` |
| Destaque, números grandes, eyebrow | `#84B9F3` |
| Texto de corpo | `#BFC8D6` |
| Rodapé | `#9AA5B8` |

**Gráficos** (matplotlib, em [gerar_graficos.py](gerar_graficos.py)):

| Papel | Hex |
|---|---|
| Série principal / o modelo | `#257DE0` (azul) |
| Comparação (alternativa, "ligar para todos") | `#F47230` (laranja) |
| Aumenta o risco / destaque negativo | `#EC4647` (vermelho) |
| Contexto, categorias sem destaque | `#B8BCC2` (cinza) |
| Texto do gráfico | `#191919` |
| Texto secundário | `#666666` |
| Grade | `#E6E6E6` |

Regras de cor:
- Uma cor por papel, e a mesma em todos os gráficos. O azul é sempre "o modelo", e o laranja é sempre "a alternativa".
- Num gráfico de barras, pinte de vermelho só a barra que é a mensagem. As outras ficam cinza.

## 5. Tipografia

| Elemento | Fonte | Tamanho (canvas 1920×1080) | Peso |
|---|---|---|---|
| Título da capa | Space Grotesk | 104 px | 700 |
| Título do slide | Space Grotesk | 56 px | 700 |
| Números grandes (KPIs) | Space Grotesk | 72 a 104 px | 700 |
| Eyebrow (seção) | Inter, maiúsculas, espaçamento 2 px | 24 px | 600 |
| Texto de corpo | Inter | 28 px (altura de linha 1,4) | 400 |
| Texto de cartões e tabelas | Inter | 24 px | 400 |
| Rodapé | Inter | 24 px | 400 |
| Gráficos | Segoe UI | 13 a 20 pt | 400 / 700 |

As duas fontes são gratuitas no Google Fonts. No PowerPoint, sem as fontes instaladas, use Segoe UI nas duas funções.

## 6. Grade e espaçamento

- **Canvas:** 1920 × 1080 (16:9).
- **Margens:** 128 px nas laterais e no topo, 160 px embaixo. O conteúdo termina antes de y = 920.
- **Rodapé e número de página:** a 64 px da borda inferior.
- **Ordem vertical:** eyebrow, título com 40 px abaixo, e depois o conteúdo.
- **Cantos e espaçamento:** cantos arredondados de 16 px em todos os cartões. O espaço entre cartões fica entre 24 e 32 px.

## 7. Modelos de slide

**Capa (escura)**
- eyebrow "Estudo de caso · ciência de dados"
- título de 2 linhas
- subtítulo com a pergunta de negócio
- 3 cartões com um número grande e uma frase curta
- autor e link do código no rodapé

**Problema (clara)**
- à esquerda, um número grande em vermelho (ex.: 26,5%) com legenda
- à direita, três parágrafos: contexto, as perguntas e os dados usados

**Gráfico + leitura (clara)**: o modelo mais usado
- à esquerda, um cartão branco de 960 px com a etiqueta "Gráfico N" (pílula azul-clara) e a imagem
- à direita, uma coluna de 614 px com o cabeçalho cinza em maiúsculas e três pontos com barra azul à esquerda

**Processo em passos (clara)**
- 4 cartões brancos lado a lado, cada um com número azul grande, título e uma frase
- abaixo, uma faixa escura com a "conta" do slide: rótulo, valor grande e detalhe

**Definição com exemplos (clara)**
- à esquerda, 3 a 4 passos numerados
- à direita, 2 cartões de exemplo com borda lateral colorida (vermelha = risco, azul = seguro), perfil, número grande e decisão

**Tabela comparativa**
- até 4 colunas, com os números alinhados à direita
- a melhor opção vai numa linha destacada em azul-claro e negrito

**Conclusão (escura)**
- título com a resposta à pergunta da capa
- grade 2×2 de cartões (o que os dados mostram, o modelo, a decisão, quando vale)
- linha "Próximo passo:"
- autor e link no rodapé

## 8. Gráficos

- Use o título do próprio gráfico para descrever o que ele mostra ("Taxa de churn por tipo de contrato"). A conclusão fica no título do slide.
- Um eixo só. Nada de gráfico com dois eixos verticais.
- Ponha rótulos de valor direto nas barras e evite depender de legenda.
- Use uma linha tracejada para a referência (média, "ligar para todos", chute aleatório).
- A nota de rodapé dentro do gráfico informa a base e as premissas.
- Exporte em 200 dpi, com fundo branco.
- No matplotlib, escreva `US\$` quando houver dois `$` no mesmo texto. Sem isso, o trecho vira fórmula matemática.
- Um gráfico denso, como um mapa de calor com 25 cenários, vem acompanhado de um gráfico-resumo com 3 casos (otimista, base, pessimista) no slide anterior.

## 9. Movimento

Os elementos entram subindo 24 px com fade, em 500 a 600 ms, um após o outro, com 150 ms entre eles. Não use outras animações nem transições chamativas. Só a capa usa transição em *fade*.
