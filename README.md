# TSR MMM Lab

Projeto de aprendizado: Marketing Mix Modeling aplicado a um dataset público real, do zero — adstock, saturação e regressão múltipla, com validação fora da amostra (treino/teste).

## Dataset

[Marketing Mix Dataset](https://www.kaggle.com/datasets/orosas/marketing-mix-dataset) (Kaggle, `orosas`) — 200 semanas (07/01/2018 a 31/10/2021), investimento em TikTok, Facebook e Google Ads + Sales semanal.

**Nota de licença:** o dataset é comunitário do Kaggle, sem confirmação oficial de que é 100% real (vs. sintético gerado para parecer real). O CSV/Parquet bruto não está neste repositório — baixe você mesmo via `kagglehub` (script em `notebooks/01_exploracao.ipynb`).

## Estrutura

```
notebooks/
├── 01_exploracao.ipynb       — carga, limpeza (bug de data corrigido), CSV vs. Parquet
├── 02_adstock.ipynb          — grid search de decay por canal
├── 03_saturacao_modelo.ipynb — curva de saturação (Hill) + regressão múltipla
└── 04_validacao.ipynb        — split temporal treino/teste, validação fora da amostra
src/
└── mmm_utils.py               — funções reutilizáveis (adstock, busca de decay)
```

## Metodologia

1. **Adstock**: `adstock[t] = spend[t] + decay × adstock[t-1]`, decay estimado por grid search (0 a 0.90) maximizando correlação com Sales — não escolhido a dedo.
2. **Saturação**: curva Hill/logística, parâmetros ajustados via `scipy.optimize.curve_fit`, com bounds pra evitar valores inválidos.
3. **Regressão múltipla**: Sales ~ canais transformados + variável de Trend (controle de crescimento orgânico).
4. **Validação**: split temporal 80/20 (nunca aleatório, por ser série temporal), decay e saturação reestimados **só com treino**, testados em dado nunca visto.

## Resultados principais

| Canal | Decay | Shape (saturação) | R² isolado | Coeficiente (base inteira) |
|---|---|---|---|---|
| TikTok | 0.45 | 0.16 | 0.356 | 16.900 |
| Facebook | 0.25 | 0.14 | 0.099 | 9.559 |
| Google Ads | 0.00 | — (linear) | -2.564 (inutilizável) | 1.26x ROI |

**R² do modelo completo:** 0.592 (base inteira) · **Validação treino/teste:** R² treino 0.644 → R² teste 0.278 (RMSE R$2.046, MAE R$1.560 = 13.7% do Sales médio).

### Achado principal: contribuição total ≠ retorno marginal

TikTok e Facebook têm os maiores coeficientes de contribuição, mas **ROI marginal muito baixo no investimento médio observado** (0.12x e 0.10x) — já estão na parte achatada da própria curva de saturação. Google Ads tem ROI marginal constante de 1.26x, mas isso reflete baixa variação de investimento no dataset, não uma prova de ausência de saturação.

### Achado da investigação de erro no teste

O maior erro de previsão no período de teste coincide com a retomada de investimento em TikTok/Facebook logo após 6 semanas de baixo investimento, bem no momento do Dia dos Namorados (14/fev/2021) — o modelo não tem variável de sazonalidade, então não separa efeito de calendário de efeito de mídia nesse ponto.

## Limitações honestas

- Dataset pequeno (200 semanas), sem variáveis de controle (preço, promoção, sazonalidade, feriados)
- Curva de saturação do Google Ads não é confiável (R² negativo) — tratado como linear por falta de evidência de não-linearidade, não por prova de linearidade
- Resíduos do modelo completo mostram padrão sistemático, não ruído puramente aleatório
- Validação treino/teste com pequena simplificação metodológica documentada (ver notebook 04 para o racional completo)
- Fonte do dataset (Kaggle, comunitário) sem confirmação oficial de que os dados são 100% reais

## Como reproduzir

```bash
python -m venv venv
source venv/Scripts/activate  # Windows Git Bash
pip install -r requirements.txt
```

Depois, roda os notebooks em ordem (01 → 04). O primeiro baixa o dataset via `kagglehub` automaticamente.

---

Projeto TSR Insights · [tsrinsights.com.br](https://www.tsrinsights.com.br)
