# Prompt para o Lovable

Os gráficos estão em `apresentacao/graficos/` e são gerados por `apresentacao/gerar_graficos.py`.
O prompt usa os endereços "raw" do GitHub, que só funcionam depois que a pasta `apresentacao/` for enviada ao repositório.
Antes de colar, troque `[Seu nome]` e `[link do seu LinkedIn]`.

Copie tudo abaixo da linha e cole como primeiro prompt no Lovable.

---

Crie uma **apresentação em slides** em português do Brasil para eu divulgar no LinkedIn. Tema: **previsão de churn em uma operadora de telecom**. Cada slide mostra um gráfico pronto (imagem PNG) e explica onde a análise chegou com ele.

Os números e textos abaixo são reais e vêm da minha análise. Use os textos como estão. Não invente, arredonde nem altere nenhum número.

## Formato

- Apresentação em slides 16:9, centralizada na tela, um slide por vez.
- Navegação: setas do teclado, botões anterior/próximo, deslizar no celular e uma barra de progresso discreta no rodapé com "3 / 14".
- Cada slide tem endereço próprio (`#/3`), para eu poder compartilhar um slide específico.
- **No celular** (largura abaixo de 768 px), o slide vira coluna: título, gráfico na largura total e o texto embaixo, com rolagem dentro do slide se precisar. O gráfico precisa ficar legível.
- Layout dos slides de gráfico: no desktop, gráfico à esquerda (cerca de 60% da largura) e à direita um bloco **"Onde chegamos"** com 2 ou 3 frases curtas. O título do slide fica em cima e já é a conclusão.
- Clicar no gráfico abre a imagem em tela cheia (lightbox).
- Os gráficos são imagens. Use exatamente os endereços abaixo, com `alt` descritivo em português.
- Visual: fundo branco, tipografia Inter, texto quase preto (#191919) e secundário cinza (#666666). Cores de destaque iguais às dos gráficos: azul #257de0 (modelo, "reduz o risco") e vermelho #ec4647 (churn, "aumenta o risco"). Muito espaço em branco. Animação de transição suave e discreta entre slides.
- Meta tags Open Graph (título, descrição e imagem de prévia usando o gráfico do slide 7) para o link ficar bonito no LinkedIn.

Base dos endereços das imagens:
`https://raw.githubusercontent.com/MauricioPacanhela/churn-telco/main/apresentacao/graficos/`

## Slides

### Slide 1: Capa
- Título: **Quem vai cancelar? Previsão de churn em telecom**
- Subtítulo: "Do modelo à decisão: para quantos clientes ligar, quanto isso rende e quando vale a pena."
- Três números grandes:
  - **98%** dos clientes que cancelariam são alcançados pela campanha
  - **0,84** de AUC com um modelo simples e explicável
  - **446** ligações a menos do que ligar para todos, com ganho maior
- Rodapé: [Seu nome] · botões "Código no GitHub" (https://github.com/MauricioPacanhela/churn-telco) e "LinkedIn" ([link do seu LinkedIn]).

### Slide 2: O problema e os dados
- Título: **Um em cada quatro clientes cancelou**
- À esquerda, número gigante: **26,5%** de churn (1.869 de 7.043 clientes).
- À direita:
  - "Uma operadora perde clientes todo mês, e conquistar um cliente novo custa caro."
  - "Perguntas: quem tem mais chance de cancelar? Vale fazer uma campanha de retenção? Para quantos clientes?"
  - "Base pública Telco Customer Churn (IBM): 7.043 clientes e 21 colunas (contrato, tempo de casa, serviços, pagamento, valor cobrado)."

### Slide 3
- Imagem: `01_churn_contrato.png`
- Título: **Contrato mês a mês é o maior sinal de risco**
- Onde chegamos:
  - Mais de 4 em cada 10 clientes sem fidelidade cancelam: 42,7%, contra 11,3% no anual e 2,8% no bienal.
  - O contrato sozinho já separa bem quem está em risco. Incentivar a migração para planos anuais é a primeira alavanca a testar.

### Slide 4
- Imagem: `02_churn_tempo_de_casa.png`
- Título: **O primeiro ano é o período crítico**
- Onde chegamos:
  - Até 12 meses de casa, 47,4% cancelam. Depois de 4 anos, só 9,5%.
  - O risco cai a cada faixa de tempo. A retenção rende mais quando acontece cedo, no onboarding e nos primeiros meses.

### Slide 5
- Imagem: `03_churn_servicos_pagamento.png`
- Título: **Fibra, falta de suporte e cheque eletrônico concentram o churn**
- Onde chegamos:
  - Os três grupos passam de 40% de churn, bem acima da média de 26,5%.
  - Quem paga com débito automático ou cartão cancela bem menos (15% a 17%).
  - São associações, não causas: entram no modelo como sinais.

### Slide 6
- Imagem: `04_curva_roc.png`
- Título: **O modelo simples empatou com o complexo**
- Onde chegamos:
  - Regressão logística e XGBoost têm praticamente a mesma AUC no teste (0,842 e 0,840), e o empate se repete na validação cruzada.
  - Fiquei com a regressão logística: mesmo desempenho, e é muito mais fácil de explicar para a área de negócio.

### Slide 7
- Imagem: `05_ganho_por_limiar.png`
- Título: **O limiar padrão de 0,5 deixaria dinheiro na mesa**
- Onde chegamos:
  - Escolhendo o limiar pelo ganho da campanha, o melhor ponto é 0,07: 963 contatos e cerca de 76,3 mil de ganho.
  - O limiar padrão (0,5) contata só 318 clientes e rende 52,8 mil.
  - Ligar para todos dá 69,8 mil. O modelo rende mais com 446 ligações a menos.
- Nota pequena: "Premissas: cada contato custa 20; 30% dos contatados que cancelariam ficam; valor do cliente = 12 meses de mensalidade. O limiar foi escolhido só com dados de treino e o ganho é medido no teste com o cancelamento real."

### Slide 8
- Imagem: `06_quem_a_campanha_alcanca.png`
- Título: **A campanha alcança 98% de quem cancelaria**
- Onde chegamos:
  - Dos 374 clientes do teste que cancelaram, 365 estariam na lista de contato.
  - O preço é contatar também 598 clientes que ficariam: 38% dos contatados cancelariam.
  - Com o contato barato, vale a pena errar para o lado de incluir.

### Slide 9
- Imagem: `07_sensibilidade_cenarios.png`
- Título: **O modelo faz mais diferença quando o contato é caro**
- Onde chegamos:
  - Nas premissas-base, ligar para todos já dá lucro, e o modelo acrescenta cerca de 9%.
  - Com contato caro ou retenção baixa, ligar para todos dá prejuízo (até -51,9 mil), e com o modelo a campanha continua positiva em todos os 25 cenários.
  - O modelo protege a campanha quando as premissas pioram.

### Slide 10
- Imagem: `08_o_que_leva_ao_churn.png`
- Título: **Tempo de casa pesa mais que tudo**
- Onde chegamos:
  - Tempo de casa é de longe a variável mais importante: quanto mais tempo, menor o risco.
  - Depois vêm internet por fibra e contrato mês a mês (aumentam o risco), e DSL e contrato bienal (reduzem).
  - Os valores cobrados aparecem em cinza porque andam junto com tempo de casa e serviços: o efeito deles não deve ser lido isoladamente.

### Slide 11
- Imagem: `09_fibra_e_suporte.png`
- Título: **Hipótese testada e descartada**
- Onde chegamos:
  - A análise exploratória sugeria que fibra sem suporte técnico teria um risco extra. É o grupo com mais churn (49,3%).
  - Mas a falta de suporte multiplica o risco nos dois tipos de internet (4,0 vezes no DSL e 3,1 na fibra). O teste de interação não foi significativo (p = 0,31).
  - Mostrar o que não se confirmou também faz parte do resultado.

### Slide 12
- Imagem: `10_calibracao.png`
- Título: **Quando o modelo diz 30%, cerca de 30% cancelam**
- Onde chegamos:
  - As probabilidades estão calibradas: média prevista de 26,8% contra 26,5% real, com erro médio de 2,5 pontos por faixa.
  - A equipe pode usar a probabilidade diretamente para priorizar a lista e estimar quantos clientes vão sair.

### Slide 13: Limitações
- Título: **O que este estudo não responde**
- Lista:
  - Dados de um único momento, sem histórico de uso.
  - Sem dados de satisfação, reclamações ou concorrência.
  - Custo de contato e taxa de retenção são premissas, não medidas. O valor usa receita, não margem.
  - Os dados mostram associação, não causa. Para saber se uma ação reduz o churn, é preciso um teste controlado.
  - Base pública e fictícia (IBM).

### Slide 14: Encerramento
- Título: **Três aprendizados**
- Três cartões:
  1. **Escolha o limiar pelo valor de negócio.** O padrão de 0,5 deixaria quase metade dos clientes em risco sem contato.
  2. **Compare com a alternativa simples.** Aqui, ligar para todos já era lucrativo. O modelo brilha quando o contato é caro.
  3. **Simples e explicável venceu.** A regressão logística empatou com o XGBoost.
- Stack: Python · pandas · scikit-learn · XGBoost · SHAP · Jupyter
- Botões: "Código no GitHub" e "LinkedIn".
- Rodapé: "Valores na unidade monetária do dataset. Análise completa e reproduzível no GitHub."
