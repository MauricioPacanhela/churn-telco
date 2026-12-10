# Rascunho do post para o LinkedIn

Troque [link da apresentação] pelo endereço publicado no Lovable antes de postar.

---

Ligar para todos os clientes já dava lucro. Então para que serve um modelo de churn?

Terminei um estudo de previsão de cancelamento numa base pública de telecom (7.043 clientes, 26,5% de churn) e essa foi a pergunta mais interessante do projeto.

O que encontrei:

📉 Contrato e tempo de casa dominam. No contrato mês a mês, 42,7% cancelam; no bienal, 2,8%. No primeiro ano de casa, 47,4%.

⚖️ O simples empatou com o complexo. A regressão logística e o XGBoost tiveram AUC de 0,84. Fiquei com a logística, que é mais fácil de explicar.

🎯 O limiar padrão de 0,5 é uma armadilha. Com ele, quase metade dos clientes em risco ficaria sem contato. Escolhendo o limiar pelo ganho da campanha (só com dados de treino), o modelo alcança 98% de quem cancelaria.

💡 A resposta para a pergunta do começo: nas premissas-base, ligar para todos já dava lucro, e o modelo acrescenta cerca de 9% com 446 ligações a menos. O valor real aparece quando o contato é caro ou a retenção é baixa. No pior cenário que testei, ligar para todos dá prejuízo, e com o modelo a campanha continua positiva.

Também testei uma hipótese da análise exploratória (fibra óptica sem suporte técnico teria risco extra) e ela não se confirmou. Achei importante mostrar isso também.

Apresentação: [link da apresentação]
Código e notebooks: https://github.com/MauricioPacanhela/churn-telco

Feedbacks são muito bem-vindos!

#CienciaDeDados #MachineLearning #Churn #Python #DataScience
