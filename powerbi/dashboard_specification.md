# Six-page Power BI specification

**Delivery status:** specification and import package, not screenshots of a built Power BI dashboard. Canvas 1280×720, 16:9. Theme: `theme/olist.json`. Background #F7F9FC, ink #183153, accent #2764B5. Titles 24 px, card values 28–32 px, labels 12–14 px. Header y=24–76; slicers y=90–136; KPI row y=150–198. Navigation buttons top-right. Leave 24 px gaps. Accessible labels, units BRL/%/days, explicit denominators, zero baselines for bars, no decorative donuts.

All actual metrics derive from delivered source orders unless a label says all statuses. Date axes use purchase month; historical partial/censored periods are visible with warnings and excluded from growth. Coverage selection does not claim complete marketplace data.

## Page 1: Executive Overview

**Question:** Como está o negócio?

**Cards:** GMV; Delivered Orders; Total Customers; Average Order Value; Average Review; On-Time Delivery Rate.

| Visual | Fields and interpretation | x,y,width,height px |
|---|---|---|
| Tendência mensal | Line: dim_date.year_month → GMV; tooltip MoM/YoY, flag de borda | 32,210,780,245 |
| Estados | Horizontal bar: dim_geography.state_name → GMV, top 8 | 836,210,412,245 |
| Categorias | Horizontal bar: category_pt → GMV, top 8; Selected Item Orders tooltip | 32,480,592,205 |
| Sellers | Table: seller_id, Seller GMV, Seller Orders; minimum 30 | 648,480,600,205 |

Slicers: purchase date and buyer region. Categoria/seller selecionados afetam somente os visuais de itens; desativar interação com KPIs globais de pedidos/reviews.

## Page 2: Sales Performance

**Question:** Onde o GMV está concentrado?

**Cards:** GMV; Item Orders; Average Order Value; Items per Order; Freight to GMV.

| Visual | Fields and interpretation | x,y,width,height px |
|---|---|---|
| Tendência | Line: year_month → GMV com comparação válida | 32,210,592,240 |
| Categoria e participação | Bar: category_pt → GMV; tooltip GMV Share Category | 648,210,600,240 |
| Estado / seller | Matrix: buyer state → seller, GMV, Item Orders, AOV | 32,474,592,211 |
| Cenário de portfólio | Matrix: mart_targets month/region, baseline, premise, target, Portfolio Scenario Attainment, coverage reason | 648,474,600,211 |

Slicers globais: date, buyer region, category. Painel de cenário usa campos próprios, cenário único e aviso visível; nenhuma interação dos slicers globais. Pagamentos podem ser acessados por bookmark de tabela com método e datas, sem atribuição por categoria.

## Page 3: Customer Experience

**Question:** Que condições estão associadas à satisfação?

**Cards:** Average Review; Reviewed Orders; Negative Review Rate; On-Time Delivery Rate.

| Visual | Fields and interpretation | x,y,width,height px |
|---|---|---|
| Distribuição | Column: latest_review_score 1–5 → Delivered Orders (filter reviewed) | 32,210,390,240 |
| Atraso versus review | Column: is_late → Average Review; excluir NULL, mostrar Reviewed Orders | 446,210,390,240 |
| Frete versus review | Scatter: order_id → freight_value vs latest_review_score; delivered and reviewed; transparency, sample clearly labeled if needed | 860,210,388,240 |
| Categoria | Bar: category_pt → Selected Item Review; visual filter Selected Item Orders >=30 | 32,474,592,211 |
| Satisfação temporal | Line: year_month → Average Review; Reviewed Orders tooltip | 648,474,600,211 |

Slicers: purchase date and buyer region. Mostrar nota de associação, seleção de respostas e ausência de causalidade. Não somar review_score.

## Page 4: Logistics

**Question:** Onde investigar atrasos e promessas de entrega?

**Cards:** Average Delivery Days; On-Time Delivery Rate; Late Orders; Average Delay Late Only; Average Freight.

| Visual | Fields and interpretation | x,y,width,height px |
|---|---|---|
| Regiões e estados | Bar: buyer state → Late Delivery Rate; elegibilidade no tooltip | 32,210,592,240 |
| Prazo previsto / real | Scatter: order_id; estimated minus purchase days vs delivery_days; delivered, nonmissing | 648,210,600,240 |
| Categorias | Bar: category_pt → Selected Item Delivery Days; mínimo 30 pedidos | 32,474,592,211 |
| Sellers | Table: seller_id, Seller Orders, Seller Late Rate, Seller Review; volume floor | 648,474,600,211 |

Slicers: purchase date, buyer region. Use tabela ou barras em lugar de mapa quando geocodificação não for confiável. Prazo em dias civis para atraso, tempo decorrido fracionário para lead time.

## Page 5: Seller Performance

**Question:** Quais sellers têm escala e sinais operacionais para investigar?

**Cards:** Active Sellers; Seller GMV; Seller Orders; Seller Late Rate; Seller Review.

| Visual | Fields and interpretation | x,y,width,height px |
|---|---|---|
| Comparação | Scatter: seller_id, Seller Late Rate x Seller Review, size Seller Orders; >=30 pedidos, reviews e entregas elegíveis | 32,210,780,280 |
| Concentração | Pareto: analysis_pareto position x cumulative share; título full-period snapshot | 836,210,412,280 |
| Detalhe | Table: seller_id, Seller GMV Rank, Seller Orders, GMV, late rate, review, multi-seller caveat | 32,514,1216,171 |

Slicers dinâmicos: purchase date and seller. Pareto snapshot tem interação desativada e período completo indicado. Métricas no nível pedido-seller, sem atribuição causal de atraso.

## Page 6: Data Quality

**Question:** Quais dados podem sustentar as decisões?

**Cards:** Data Quality Score; Checks Executed; Checks Failed; Critical Issues; Raw Null Rate; Duplicate Key Rate.

| Visual | Fields and interpretation | x,y,width,height px |
|---|---|---|
| Falhas por dimensão | Bar: data_quality_summary.dimension → dimension_score (0–100); falhas no tooltip | 32,210,592,240 |
| Regras | Table: severity, table_name, check_name, records_checked, records_failed, failure_rate | 648,210,600,240 |
| Execuções | Table: pipeline_runs started/finished/status/duration; quality_history trend only for actual runs | 32,474,780,211 |
| Cobertura e fonte | Cards: Last Pipeline Run, Referential Integrity, Raw Duplicate Rate; nota geolocation e regras do score | 836,474,412,211 |

Sem slicer de data comercial sincronizado. Filtrar por execução, dimensão e severidade nas tabelas próprias; snapshot atual de DQ e histórico identificado. Não representar reexecuções iguais como melhoria operacional.

## Acceptance checks in Desktop

1. No filter: match KPI controls in `reports/business/metrics.json` and `reports/data_quality/reconciliation.json`.
2. Select buyer state: item sums equal filtered fact-order sums; one date/country path only.
3. Select category or seller: item measures change; order CX uses explicit Selected Item measures. No unrelated payment response.
4. Multi-item/multi-payment order must not inflate any price or payment total.
5. Missing delivery timestamps are absent from SLA denominator, not counted as on time.
6. Month outside comparison coverage yields blank MoM/YoY.
7. January 2018 scenario target rows remain visible with ineligible January 2017 baselines and blank attainment.
8. Any scenario chart states synthetic purpose and 10% assumption; global actual-performance claims remain unchanged if Excel growth is edited.
9. Run history shows only real runs. Repeat pipeline and select the newest whole snapshot folder.
10. Validate tooltips, font contrast, label clipping and dynamic seller minimum volume at 100% canvas zoom.
