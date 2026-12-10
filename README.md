# Previsão de Churn em Telecom

> **Status:** análise concluída (dashboard para a equipe de retenção como próximo passo opcional)

## Contexto de negócio

Uma operadora de telecom perde clientes (churn) e o custo de aquisição de um cliente novo é alto. A pergunta é: **quais clientes têm maior probabilidade de cancelar nos próximos meses, e o que a empresa pode fazer para retê-los?**

## Pergunta principal

- Quais características mais se associam ao cancelamento?
- Um modelo consegue identificar os clientes em risco com antecedência útil para uma campanha de retenção?

## Dados

- **Fonte:** Telco Customer Churn (IBM, disponível no Kaggle)
- **Arquivo:** `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv`
- **Registros:** ~7.000 clientes
- **Variável alvo:** `Churn` (Sim/Não)

## Abordagem

1. **EDA:** taxa de churn geral, comparação por contrato, tempo de casa, método de pagamento e serviços contratados.
2. **Preparação:** tratamento de `TotalCharges` (campo textual com valores vazios), encoding de variáveis categóricas, divisão treino/teste estratificada.
3. **Modelagem:** baseline (regressão logística) e modelo de árvores (Gradient Boosting / XGBoost ou LightGBM).
4. **Avaliação:** AUC-ROC, precision, recall e F1. Escolha do limiar de decisão com base no custo de negócio, não só na acurácia.
5. **Explicabilidade:** SHAP para entender os principais drivers de churn.
6. **Impacto:** simulação de campanha de retenção (ex.: quanto custaria contatar os N% de maior risco vs. quanto se perderia sem ação).

## Resultados

Avaliação no conjunto de teste (1.409 clientes), limiar 0,5:

| Modelo | AUC | Precision | Recall | F1 |
|---|---|---|---|---|
| Regressão logística | 0,842 | 0,657 | 0,559 | 0,604 |
| XGBoost | 0,840 | 0,649 | 0,529 | 0,583 |

Validação cruzada (5 folds) de AUC: regressão logística 0,845 ± 0,013; XGBoost 0,842 ± 0,010.

**Impacto de negócio:** o limiar de decisão é escolhido sem olhar o teste, com probabilidades out-of-fold (5 folds) no treino. O ganho é calculado com o churn real, não com a probabilidade prevista, e por isso não depende de calibração. O modelo adotado é a regressão logística, e o limiar de maior ganho no treino é 0,07. Aplicado ao teste, ele alcança 98% dos clientes que saem (365 de 374), contatando 963 dos 1.409 clientes (precision de 38%). Com as premissas do notebook (custo de contato de 20, 30% de recuperação, receita de 12 meses), o ganho realizado no teste é de cerca de 76,3 mil (unidade monetária do dataset). O XGBoost, com a mesma regra, chega a 75,8 mil.

**O modelo contra "contatar todos":** nas premissas-base, contatar todos os clientes já daria 69,8 mil. O modelo acrescenta 6,5 mil (cerca de 9%) com 446 contatos a menos. A vantagem cresce quando o contato fica caro ou a recuperação é baixa. Com custo 60 e recuperação de 10%, contatar todos dá prejuízo de 51,9 mil, e com o modelo o ganho fica em 2,1 mil.

**Sensibilidade:** variando o custo de contato (10 a 60) e a taxa de recuperação (10% a 50%), com o limiar reescolhido no treino em cada cenário, o ganho no teste fica positivo em todos os cenários. O pior caso (custo 60, recuperação 10%) gera 2,1 mil. Para a campanha no limiar 0,07, a recuperação mínima para não ter prejuízo vai de 3% (custo 10) a 18% (custo 60). Ponto de atenção: a premissa usa receita bruta de 12 meses, não margem. Com margem, esses mínimos sobem.

**Calibração:** as probabilidades da regressão logística já saem calibradas. A probabilidade média prevista é de 26,8%, contra 26,5% de churn real no teste, e o erro médio por faixa (ECE) é de 2,5 pontos percentuais (Brier 0,138). A recalibração isotônica não traz ganho relevante, então a probabilidade pode ser usada diretamente para priorizar contatos e estimar quantos clientes de uma lista devem sair.

## Principais insights

- **Churn geral de 26,5%.** Contrato mês a mês tem 42,7% de churn, contra 2,8% no bienal.
- **Os primeiros 12 meses concentram o risco:** 47,4% de churn, contra 9,5% após 4 anos.
- **Modelo simples empata com o complexo:** a regressão logística tem AUC igual ao XGBoost. Para este problema, a interpretabilidade pesa a favor dela.
- **Principais drivers (regressão logística, SHAP linear e coeficientes):** tempo de casa é de longe o sinal mais forte. Em seguida vêm o valor cobrado, internet por fibra óptica (risco maior) e o tipo de contrato (mês a mês aumenta, bienal reduz). As variáveis de cobrança são muito correlacionadas com tempo de casa e serviços, então seus coeficientes não devem ser lidos isoladamente.
- **Fibra sem suporte técnico não tem risco extra além da soma dos efeitos:** é o grupo com maior churn (49% no treino), mas a falta de suporte multiplica a chance de churn por 3,1 na fibra e por 4,0 no DSL. O termo de interação não é significativo (p = 0,31) e não melhora a previsão, então o modelo fica sem ele. A associação entre falta de suporte e churn aparece nos dois tipos de internet, não só na fibra. Como os dados são observacionais, isso não prova que oferecer suporte reduz o churn: seria preciso um teste controlado.

## Limitações

- Dados de um único momento, sem histórico de uso ao longo do tempo.
- Sem informações de satisfação, reclamações ou concorrência, que costumam ser fortes preditores de churn.
- O ganho financeiro depende de premissas (custo, taxa de recuperação) que não foram medidas. A taxa de recuperação aplicada igualmente a todos os contatados é uma simplificação.
- Dataset fictício e público (IBM), com proporções que podem não refletir uma operadora real.

## Próximos passos

- Montar um dashboard simples para a equipe de retenção priorizar contatos.

## Como reproduzir

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Coloque o CSV em `data/raw/` e execute os notebooks em ordem (`notebooks/01_eda.ipynb`, `02_modelagem.ipynb`). Os dois notebooks rodam de cima a baixo sem intervenção (testado com Python 3.14).
