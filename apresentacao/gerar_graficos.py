"""Gera os gráficos da apresentação (português, visual limpo, legível no celular).

Rodar a partir da raiz do projeto:
    python apresentacao/gerar_graficos.py

Saída: apresentacao/graficos/*.png
Os números são recalculados com a mesma lógica de notebooks/02_modelagem.ipynb.
"""
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_curve, roc_auc_score, confusion_matrix
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.calibration import calibration_curve
from xgboost import XGBClassifier
import shap

warnings.filterwarnings('ignore')

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / 'apresentacao' / 'graficos'
SAIDA.mkdir(parents=True, exist_ok=True)

# ---------- estilo ----------
AZUL = '#257de0'       # modelo / série principal
LARANJA = '#f47230'    # comparação (XGBoost, ligar para todos)
VERMELHO = '#ec4647'   # aumenta o risco
CINZA = '#b8bcc2'      # contexto
TEXTO = '#191919'
TEXTO2 = '#666666'
GRADE = '#e6e6e6'

plt.rcParams.update({
    'font.family': ['Segoe UI', 'DejaVu Sans'],
    'font.size': 15,
    'axes.titlesize': 20,
    'axes.titleweight': 'bold',
    'axes.titlelocation': 'left',
    'axes.titlepad': 14,
    'axes.labelsize': 15,
    'axes.labelcolor': TEXTO2,
    'axes.edgecolor': GRADE,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'axes.axisbelow': True,
    'grid.color': GRADE,
    'grid.linewidth': 1,
    'xtick.color': TEXTO2,
    'ytick.color': TEXTO2,
    'xtick.labelsize': 14,
    'ytick.labelsize': 14,
    'text.color': TEXTO,
    'legend.frameon': False,
    'legend.fontsize': 14,
    'figure.dpi': 100,
    'savefig.dpi': 200,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.25,
})


def br(x, casas=0):
    """Número no formato brasileiro."""
    s = f'{x:,.{casas}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def pct(x, casas=1):
    return br(100 * x, casas) + '%'


FMT_PCT = FuncFormatter(lambda v, _: br(100 * v, 0) + '%')
FMT_USD = FuncFormatter(lambda v, _: 'US$ 0' if v == 0 else ('−' if v < 0 else '') + 'US$ ' + br(abs(v) / 1000, 0) + ' mil')


def nota(fig, texto):
    fig.text(0.01, -0.02, texto, ha='left', va='top', fontsize=12, color=TEXTO2, wrap=True)


def salvar(fig, nome):
    fig.savefig(SAIDA / f'{nome}.png', facecolor='white')
    plt.close(fig)
    print('ok', nome)


# ---------- dados e modelos (mesma lógica do notebook) ----------
RANDOM = 42
df = pd.read_csv(RAIZ / 'data' / 'raw' / 'WA_Fn-UseC_-Telco-Customer-Churn.csv')
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce').fillna(0)
df['y'] = (df['Churn'] == 'Yes').astype(int)

X = df.drop(columns=['customerID', 'Churn', 'y'])
y = df['y']
cat_cols = X.select_dtypes('object').columns.tolist()
num_cols = X.select_dtypes(exclude='object').columns.tolist()
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=RANDOM)


def prep():
    return ColumnTransformer([
        ('num', StandardScaler(), num_cols),
        ('cat', OneHotEncoder(handle_unknown='ignore'), cat_cols),
    ])


logit = Pipeline([('prep', prep()), ('clf', LogisticRegression(max_iter=2000))]).fit(X_train, y_train)
xgb = Pipeline([('prep', prep()), ('clf', XGBClassifier(
    n_estimators=300, learning_rate=0.05, max_depth=4, subsample=0.8,
    colsample_bytree=0.8, eval_metric='logloss', random_state=RANDOM))]).fit(X_train, y_train)

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM)
proba_oof = cross_val_predict(logit, X_train, y_train, cv=cv, method='predict_proba')[:, 1]
proba_teste = logit.predict_proba(X_test)[:, 1]
proba_xgb = xgb.predict_proba(X_test)[:, 1]
valor_treino = X_train['MonthlyCharges'].values * 12
valor_teste = X_test['MonthlyCharges'].values * 12
yt = y_test.values
LIMIARES = np.round(np.arange(0.02, 0.95, 0.01), 2)


def ganho(proba, y_real, valor, t, custo=20, taxa=0.30):
    contato = proba >= t
    return (contato * (np.asarray(y_real) * taxa * valor - custo)).sum()


ganhos_treino = [ganho(proba_oof, y_train, valor_treino, t) for t in LIMIARES]
LIMIAR = LIMIARES[int(np.argmax(ganhos_treino))]
assert LIMIAR == 0.07, LIMIAR

# ---------- 01: churn por contrato ----------
ordem = ['Month-to-month', 'One year', 'Two year']
nomes = ['Mês a mês', 'Anual', 'Bienal']
taxas = df.groupby('Contract')['y'].mean().reindex(ordem).values
fig, ax = plt.subplots(figsize=(8, 5.5))
barras = ax.bar(nomes, taxas, color=[VERMELHO, CINZA, CINZA], width=0.6)
for b, v in zip(barras, taxas):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.01, pct(v), ha='center', va='bottom',
            fontsize=18, fontweight='bold', color=TEXTO)
ax.axhline(df['y'].mean(), color=TEXTO2, ls='--', lw=1.5)
ax.text(2.42, df['y'].mean() + 0.012, f"média geral {pct(df['y'].mean())}", ha='right', fontsize=13, color=TEXTO2)
ax.yaxis.set_major_formatter(FMT_PCT)
ax.set_ylim(0, 0.5)
ax.grid(axis='x', visible=False)
ax.set_title('Taxa de churn por tipo de contrato')
ax.set_ylabel('Clientes que cancelaram')
nota(fig, 'Base completa: 7.043 clientes.')
salvar(fig, '01_churn_contrato')

# ---------- 02: churn por tempo de casa ----------
faixas = pd.cut(df['tenure'], bins=[-1, 12, 24, 48, 72],
                labels=['Até 12', '13 a 24', '25 a 48', 'Mais de 48'])
tab = df.groupby(faixas, observed=True)['y'].agg(['mean', 'size'])
fig, ax = plt.subplots(figsize=(8, 5.5))
cores = [VERMELHO] + [CINZA] * 3
barras = ax.bar(tab.index.astype(str), tab['mean'], color=cores, width=0.6)
for b, (v, n) in zip(barras, tab.values):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.01, pct(v), ha='center', va='bottom',
            fontsize=18, fontweight='bold')
    ax.text(b.get_x() + b.get_width() / 2, 0.012, f'{br(n)}\nclientes', ha='center', va='bottom',
            fontsize=11, color='white' if b.get_facecolor()[:3] != matplotlib.colors.to_rgb(CINZA) else TEXTO)
ax.yaxis.set_major_formatter(FMT_PCT)
ax.set_ylim(0, 0.55)
ax.grid(axis='x', visible=False)
ax.set_title('Taxa de churn por tempo de casa (meses)')
ax.set_ylabel('Clientes que cancelaram')
nota(fig, 'Base completa: 7.043 clientes.')
salvar(fig, '02_churn_tempo_de_casa')

# ---------- 03: serviços e pagamento ----------
def taxa(col, val):
    return df.loc[df[col] == val, 'y'].mean()


grupos = [
    ('Internet', [('Fibra óptica', taxa('InternetService', 'Fiber optic')),
                  ('DSL', taxa('InternetService', 'DSL')),
                  ('Sem internet', taxa('InternetService', 'No'))]),
    ('Suporte técnico', [('Sem suporte', taxa('TechSupport', 'No')),
                         ('Com suporte', taxa('TechSupport', 'Yes'))]),
    ('Pagamento', [('Cheque eletrônico', taxa('PaymentMethod', 'Electronic check')),
                   ('Cheque pelo correio', taxa('PaymentMethod', 'Mailed check')),
                   ('Débito em conta', taxa('PaymentMethod', 'Bank transfer (automatic)')),
                   ('Cartão de crédito', taxa('PaymentMethod', 'Credit card (automatic)'))]),
]
rotulos, valores, cores, ypos = [], [], [], []
pos = 0
cabecalhos = []
for nome_grupo, itens in grupos:
    cabecalhos.append((pos, nome_grupo))
    pos += 1
    for i, (r, v) in enumerate(itens):
        rotulos.append(r)
        valores.append(v)
        cores.append(VERMELHO if i == 0 else CINZA)
        ypos.append(pos)
        pos += 1
    pos += 0.4
fig, ax = plt.subplots(figsize=(8, 7.5))
ax.barh(ypos, valores, color=cores, height=0.7)
for yp, v in zip(ypos, valores):
    ax.text(v + 0.008, yp, pct(v), va='center', fontsize=14, fontweight='bold')
for yp, g in cabecalhos:
    ax.text(-0.01, yp, g.upper(), va='center', ha='right', fontsize=12, fontweight='bold', color=TEXTO2,
            transform=ax.get_yaxis_transform())
ax.set_yticks(ypos, rotulos)
ax.invert_yaxis()
ax.xaxis.set_major_formatter(FMT_PCT)
ax.set_xlim(0, 0.55)
ax.grid(axis='y', visible=False)
ax.axvline(df['y'].mean(), color=TEXTO2, ls='--', lw=1.5)
ax.set_title('Taxa de churn por serviço e forma de pagamento')
ax.set_xlabel('Clientes que cancelaram (linha tracejada: média de 26,5%)')
nota(fig, 'Base completa: 7.043 clientes.')
salvar(fig, '03_churn_servicos_pagamento')

# ---------- 04: curva ROC ----------
fig, ax = plt.subplots(figsize=(7, 6.5))
for nome, p, cor in [('Regressão logística', proba_teste, AZUL), ('XGBoost', proba_xgb, LARANJA)]:
    fpr, tpr, _ = roc_curve(y_test, p)
    ax.plot(fpr, tpr, color=cor, lw=2.5, label=f'{nome} (AUC {br(roc_auc_score(y_test, p), 3)})')
ax.plot([0, 1], [0, 1], color=CINZA, ls='--', lw=1.5, label='Chute aleatório (AUC 0,5)')
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.01)
ax.xaxis.set_major_formatter(FMT_PCT)
ax.yaxis.set_major_formatter(FMT_PCT)
ax.set_xlabel('Clientes que ficariam, sinalizados por engano')
ax.set_ylabel('Clientes que cancelariam, sinalizados')
ax.set_title('Curva ROC no teste')
ax.legend(loc='lower right')
nota(fig, 'Conjunto de teste: 1.409 clientes, nunca usados no treino.')
salvar(fig, '04_curva_roc')

# ---------- 05: ganho por limiar ----------
lims = np.round(np.arange(0.0, 0.91, 0.01), 2)
g = np.array([ganho(proba_teste, yt, valor_teste, t) for t in lims])
g_todos = ganho(proba_teste, yt, valor_teste, 0.0)
g_lim = ganho(proba_teste, yt, valor_teste, LIMIAR)
g_05 = ganho(proba_teste, yt, valor_teste, 0.5)
fig, ax = plt.subplots(figsize=(9, 5.8))
ax.plot(lims, g, color=AZUL, lw=3)
ax.axhline(g_todos, color=LARANJA, ls='--', lw=2)
ax.text(0.9, g_todos + 1800, f'Ligar para todos: US$ {br(g_todos / 1000, 1)} mil', ha='right', fontsize=13, color=TEXTO)
for t, v, txt, dy in [(LIMIAR, g_lim, f'Limiar escolhido ({br(LIMIAR, 2)})\nUS$ {br(g_lim / 1000, 1)} mil, 963 contatos', -24000),
                      (0.5, g_05, f'Limiar padrão (0,5)\nUS$ {br(g_05 / 1000, 1)} mil, 318 contatos', 9000)]:
    ax.scatter([t], [v], s=90, color=AZUL, zorder=5, edgecolor='white', linewidth=2)
    ax.annotate(txt, (t, v), xytext=(t + 0.03, v + dy), fontsize=13,
                arrowprops=dict(arrowstyle='-', color=TEXTO2, lw=1))
ax.yaxis.set_major_formatter(FMT_USD)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: br(v, 1)))
ax.set_ylim(0, 90000)
ax.set_xlim(0, 0.9)
ax.set_xlabel('Limiar de probabilidade para entrar na campanha')
ax.set_ylabel('Ganho da campanha (US$)')
ax.set_title('Ganho da campanha de retenção por limiar')
nota(fig, r'Teste (1.409 clientes). Valores em US\$. Premissas: contato custa US\$ 20; '
          '30% dos contatados que sairiam ficam; '
          'valor = 12 meses de mensalidade. Limiar escolhido só com dados de treino.')
salvar(fig, '05_ganho_por_limiar')

# ---------- 06: quem a campanha alcança ----------
cm = confusion_matrix(y_test, (proba_teste >= LIMIAR).astype(int))
tn, fp, fn, tp = cm.ravel()
fig, ax = plt.subplots(figsize=(9, 4.2))
cats = ['Cancelariam\n(374)', 'Ficariam\n(1.035)']
contat = [tp, fp]
nao = [fn, tn]
ax.barh(cats, contat, color=[AZUL, '#84b9f3'], height=0.6, label='Contatados', edgecolor='white', linewidth=2)
ax.barh(cats, nao, left=contat, color=CINZA, height=0.6, label='Não contatados', edgecolor='white', linewidth=2)
for i, (a, b) in enumerate(zip(contat, nao)):
    ax.text(a / 2, i, f'{br(a)} contatados', ha='center', va='center', color='white', fontsize=14, fontweight='bold')
    ax.text(a + b + 15, i, f'{br(b)} fora', ha='left', va='center', fontsize=13, color=TEXTO2)
ax.invert_yaxis()
ax.set_xlim(0, 1250)
ax.grid(visible=False)
ax.set_xticks([])
ax.spines['bottom'].set_visible(False)
ax.spines['left'].set_visible(False)
ax.tick_params(axis='y', length=0)
ax.set_title(f'Quem a campanha alcança no limiar {br(LIMIAR, 2)}')
nota(fig, f'Teste: 1.409 clientes. {br(tp + fp)} contatos no total; {pct(tp / (tp + fn), 0)} de quem cancelaria é alcançado; '
          f'{pct(tp / (tp + fp), 0)} dos contatados cancelariam.')
salvar(fig, '06_quem_a_campanha_alcanca')

# ---------- 07: sensibilidade (modelo x ligar para todos) ----------
custos = [10, 20, 30, 40, 60]
taxas_rec = [0.10, 0.20, 0.30, 0.40, 0.50]
m_mod = np.zeros((5, 5))
m_tod = np.zeros((5, 5))
for i, c in enumerate(custos):
    for j, r in enumerate(taxas_rec):
        gt = [ganho(proba_oof, y_train, valor_treino, t, c, r) for t in LIMIARES]
        k = int(np.argmax(gt))
        m_mod[i, j] = ganho(proba_teste, yt, valor_teste, LIMIARES[k], c, r) if gt[k] > 0 else 0
        m_tod[i, j] = ganho(proba_teste, yt, valor_teste, 0.0, c, r)
lim = np.abs(np.r_[m_mod.ravel(), m_tod.ravel()]).max()
fig, axes = plt.subplots(1, 2, figsize=(13, 5.8), sharey=True)
for ax, m, tit in [(axes[0], m_mod, 'Com o modelo'), (axes[1], m_tod, 'Ligando para todos')]:
    im = ax.imshow(m, cmap='RdBu', vmin=-lim, vmax=lim, aspect='auto')
    for i in range(5):
        for j in range(5):
            v = m[i, j]
            cor_txt = 'white' if abs(v) > 0.55 * lim else TEXTO
            ax.text(j, i, br(v / 1000, 1), ha='center', va='center', fontsize=13, color=cor_txt,
                    fontweight='bold' if v < 0 else 'normal')
    ax.set_xticks(range(5), [pct(r, 0) for r in taxas_rec])
    ax.set_yticks(range(5), [str(c) for c in custos])
    ax.set_xlabel('Taxa de retenção')
    ax.set_title(tit, fontsize=17)
    ax.grid(visible=False)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].set_ylabel('Custo por contato (US$)')
fig.subplots_adjust(top=0.80)
fig.suptitle('Ganho no teste por cenário (em mil US$)', x=0.01, y=0.99, ha='left', fontsize=20, fontweight='bold')
cb = fig.colorbar(im, ax=axes, shrink=0.8, pad=0.02)
cb.set_label('lucro (azul) / prejuízo (vermelho)', color=TEXTO2)
cb.ax.yaxis.set_major_formatter(FMT_USD)
cb.outline.set_visible(False)
nota(fig, 'Em cada cenário o limiar do modelo é escolhido no treino e o ganho é medido no teste (1.409 clientes).')
salvar(fig, '07_sensibilidade_cenarios')

# ---------- 07b: três cenários (resumo do 07) ----------
cenarios = [('Otimista', 0, 4), ('Base', 1, 2), ('Pessimista', 4, 0)]
rot = [f'{n}\ncontato US\\$ {custos[i]}\nretenção {pct(taxas_rec[j], 0)}' for n, i, j in cenarios]
v_mod = [m_mod[i, j] for _, i, j in cenarios]
v_tod = [m_tod[i, j] for _, i, j in cenarios]
x = np.arange(3)
w = 0.36
fig, ax = plt.subplots(figsize=(9, 5.8))
ax.bar(x - w / 2 - 0.01, v_mod, w, color=AZUL, label='Com o modelo')
ax.bar(x + w / 2 + 0.01, v_tod, w, color=LARANJA, label='Ligando para todos')
for xs, vs in [(x - w / 2 - 0.01, v_mod), (x + w / 2 + 0.01, v_tod)]:
    for xi, v in zip(xs, vs):
        txt = ('−' if v < 0 else '') + br(abs(v) / 1000, 1)
        ax.text(xi, v + (3500 if v >= 0 else -3500), txt, ha='center', va='bottom' if v >= 0 else 'top',
                fontsize=14, fontweight='bold', color=TEXTO)
ax.axhline(0, color=TEXTO2, lw=1)
ax.set_xticks(x, rot)
ax.tick_params(axis='x', length=0)
ax.yaxis.set_major_formatter(FMT_USD)
ax.set_ylim(-75000, 175000)
ax.set_ylabel('Ganho da campanha (US$)')
ax.set_title('Ganho da campanha em três cenários')
ax.legend(loc='upper right')
fig.text(0.01, -0.08, r'Teste (1.409 clientes), valores em mil US\$. Cenário base = premissas usadas no estudo. '
          'Recorte de 3 dos 25 cenários do gráfico seguinte.',
         ha='left', va='top', fontsize=12, color=TEXTO2, wrap=True)
salvar(fig, '07b_tres_cenarios')

# ---------- 08: o que leva ao cancelamento ----------
prep_fit = logit.named_steps['prep']
clf = logit.named_steps['clf']
Xtr = prep_fit.transform(X_train)
Xte = prep_fit.transform(X_test)
Xtr = Xtr.toarray() if hasattr(Xtr, 'toarray') else Xtr
Xte = Xte.toarray() if hasattr(Xte, 'toarray') else Xte
feat = list(prep_fit.get_feature_names_out())
sv = shap.LinearExplainer(clf, shap.maskers.Independent(Xtr, max_samples=Xtr.shape[0]))(Xte)
imp = pd.Series(np.abs(sv.values).mean(axis=0), index=feat)
coef = pd.Series(clf.coef_[0], index=feat)
selecao = [
    ('num__tenure', 'Tempo de casa (mais tempo)', AZUL),
    ('num__MonthlyCharges', 'Valor mensal cobrado*', CINZA),
    ('num__TotalCharges', 'Valor total cobrado*', CINZA),
    ('cat__InternetService_Fiber optic', 'Internet por fibra óptica', VERMELHO),
    ('cat__InternetService_DSL', 'Internet DSL', AZUL),
    ('cat__Contract_Month-to-month', 'Contrato mês a mês', VERMELHO),
    ('cat__Contract_Two year', 'Contrato bienal', AZUL),
]
fig, ax = plt.subplots(figsize=(9, 5.8))
vals = [imp[k] for k, _, _ in selecao]
ax.barh([n for _, n, _ in selecao], vals, color=[c for *_, c in selecao], height=0.65)
for i, v in enumerate(vals):
    ax.text(v + 0.02, i, br(v, 2), va='center', fontsize=13)
ax.invert_yaxis()
ax.grid(axis='y', visible=False)
ax.set_xlim(0, 1.35)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: br(v, 1)))
ax.set_xlabel('Importância média no modelo (|SHAP|)')
ax.set_title('O que mais pesa na previsão de churn')
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=VERMELHO, label='Aumenta o risco'), Patch(color=AZUL, label='Reduz o risco'),
                   Patch(color=CINZA, label='Ver nota*')], loc='lower right')
nota(fig, '* Valores cobrados, tempo de casa e serviços são muito correlacionados: o efeito da cobrança não deve ser lido isoladamente.\n'
          'Regressão logística, conjunto de teste.')
salvar(fig, '08_o_que_leva_ao_churn')

# ---------- 09: hipótese fibra x suporte ----------
base = X_train.assign(y=y_train.values)
base = base[base['InternetService'] != 'No']
t = base.groupby(['InternetService', 'TechSupport'])['y'].mean()
fig, ax = plt.subplots(figsize=(8, 5.5))
xs = np.arange(2)
w = 0.36
com = [t[('DSL', 'Yes')], t[('Fiber optic', 'Yes')]]
sem = [t[('DSL', 'No')], t[('Fiber optic', 'No')]]
b1 = ax.bar(xs - w / 2 - 0.01, com, w, color=CINZA, label='Com suporte técnico')
b2 = ax.bar(xs + w / 2 + 0.01, sem, w, color=VERMELHO, label='Sem suporte técnico')
for bs in (b1, b2):
    for b in bs:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01, pct(b.get_height()),
                ha='center', va='bottom', fontsize=15, fontweight='bold')
ax.set_xticks(xs, ['DSL', 'Fibra óptica'])
ax.yaxis.set_major_formatter(FMT_PCT)
ax.set_ylim(0, 0.6)
ax.grid(axis='x', visible=False)
ax.set_ylabel('Clientes que cancelaram')
ax.set_title('Churn por internet e suporte técnico')
ax.legend(loc='upper left')
nota(fig, 'Treino: 4.420 clientes com internet. Sem suporte, a chance de churn é 4,0 vezes maior no DSL e 3,1 vezes na fibra.\n'
          'Teste de interação: p = 0,31 (não significativo).')
salvar(fig, '09_fibra_e_suporte')

# ---------- 10: calibração ----------
real, prev = calibration_curve(y_test, proba_teste, n_bins=10, strategy='quantile')
fig, ax = plt.subplots(figsize=(7, 6.5))
ax.plot([0, 0.85], [0, 0.85], color=CINZA, ls='--', lw=1.5, label='Calibração perfeita')
ax.plot(prev, real, color=AZUL, lw=2.5, marker='o', markersize=9, markeredgecolor='white',
        markeredgewidth=2, label='Regressão logística')
ax.set_xlim(0, 0.85)
ax.set_ylim(0, 0.85)
ax.xaxis.set_major_formatter(FMT_PCT)
ax.yaxis.set_major_formatter(FMT_PCT)
ax.set_xlabel('Probabilidade prevista (média da faixa)')
ax.set_ylabel('Churn real na faixa')
ax.set_title('Previsto x real, em 10 faixas')
ax.legend(loc='upper left')
nota(fig, f'Teste: 1.409 clientes, 10 faixas de ~141. Média prevista {pct(proba_teste.mean())}, real {pct(yt.mean())}.')
salvar(fig, '10_calibracao')

print('limiar', LIMIAR, '| tp fp fn tn', tp, fp, fn, tn)
