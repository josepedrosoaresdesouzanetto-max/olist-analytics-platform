# Olist Analytics Platform

Quanto uma junção de tabelas pode inflar as vendas? No histórico público da Olist, somar os itens depois de cruzá-los com os pagamentos elevaria o valor em **R$ 592.465,57**. O pipeline separa itens, pagamentos e avaliações por pedido e confere o resultado com os CSVs originais.

[![Qualidade e testes](https://github.com/josepedrosoaresdesouzanetto-max/olist-analytics-platform/actions/workflows/tests.yml/badge.svg)](https://github.com/josepedrosoaresdesouzanetto-max/olist-analytics-platform/actions/workflows/tests.yml)

![GMV entregue no histórico e série mensal de fevereiro de 2017 a julho de 2018](docs/assets/gmv.svg)

[Estudo do erro e benchmark](docs/granularidade.md) · [Arquitetura](docs/architecture.md) · [Conclusões](reports/business/executive_summary.md) · [Auditoria](docs/final_audit.md)

## Demonstração sem baixar a base

Na raiz do projeto, com Python 3.11 ou superior em um ambiente virtual, execute os comandos abaixo.

```sh
python -m pip install -e .
python -m olist.cli demo
```

A demonstração roda o pipeline com uma amostra sintética temporária. A junção direta resulta em R$ 500 e a soma correta em R$ 350. A diferença ilustra um erro de cálculo. O [estudo completo](docs/granularidade.md) mostra como reproduzir a comparação no histórico.

Projeto independente com Python, SQL e DuckDB. A fonte é o [dataset público da Olist](DATA_LICENSE.md). A exportação para Power BI inclui consultas M, medidas DAX e especificação visual. A validação nativa no Desktop permanece pendente.

## Visão geral

| Entrega | Evidência |
|---|---|
| Engenharia de dados | Pipeline Python modular, SQL por camada, raw imutável e transação com rollback |
| Qualidade | 72 verificações, severidades, denominadores, quarentena e histórico real de execuções |
| Modelagem | 6 dimensões, 6 fatos, 7 marts e análises SQL de coorte, Pareto e experiência |
| Validação | 10 reconciliações independentes com CSV/Decimal e testes de duplicação por joins |
| BI | 33 consultas Power Query tipadas, 15 relacionamentos, DAX, tema e 6 páginas especificadas |
| Documentação | Notebook executado, figuras calculadas, relatório executivo, dicionários técnicos e auditoria |

## Problema de negócio

Uma operação de e-commerce precisa acompanhar vendas, entregas, satisfação e sellers usando arquivos com granularidades diferentes. Um pedido pode ter vários itens, pagamentos e reviews. Somar valores após unir esses detalhes diretamente produz indicadores inflados. Datas ausentes, categorias sem preenchimento e fontes financeiras divergentes também exigem tratamento explícito.

O projeto organiza essas fontes, documenta o que cada métrica significa e permite investigar exceções sem apagar a evidência original.

## Resultados calculados

| Indicador | Resultado | Definição |
|---|---:|---|
| Registros brutos | 1.550.922 | Soma dos nove CSVs; inclui 1.000.163 observações de geolocalização |
| Pedidos observados | 99.441 | Todos os status |
| Pedidos entregues | 96.478 | Status final `delivered` |
| GMV entregue | **R$ 13.221.498,11** | Preço dos itens, sem frete |
| Ticket médio | R$ 137,04 | GMV / pedidos entregues |
| Clientes com entrega | 93.358 | `customer_unique_id` distinto |
| Pontualidade | **93,23%** | 89.936 pontuais / 96.470 entregas elegíveis |
| Review médio | 4,16 / 5 | Última resposta por pedido entregue com avaliação |

![Figuras analíticas calculadas com Python](docs/assets/analytics_overview.png)

*Figura real gerada com Python; não é uma captura de Power BI. Fonte: Olist/Kaggle. A tendência usa meses comparáveis; CX e Pareto usam todo o histórico entregue. Os cenários sintéticos de metas não entram nesses resultados.*

- Pedidos pontuais têm review médio **4,29**, contra **2,27** nos atrasados, com 89.443 e 6.381 avaliações respectivamente. A associação justifica investigação, sem afirmar causalidade.
- **533 de 2.970 sellers** com entregas respondem por pelo menos 80% do GMV. A regra inclui o seller que cruza o limiar de 80%.
- **2.801 clientes** apresentam mais de uma compra entregue observada. Esse número não representa retenção total da Olist fora da amostra.

Resultados, denominadores, regiões, categorias, sellers e recomendações: [relatório executivo](reports/business/executive_summary.md) e [métricas em JSON](reports/business/metrics.json).

## Arquitetura

```mermaid
flowchart TD
  CSV[CSV Olist / Kaggle] --> ING[Ingestão + manifesto SHA-256]
  API[API REST IBGE] --> CACHE[Cache validado de UFs e regiões]
  XLS[Excel / cenário sintético] --> XV[Validação de tipos e fórmulas]
  ING --> RAW[RAW imutável]
  RAW --> STG[Staging tipada / DuckDB]
  CACHE --> STG
  XV --> STG
  STG --> DQ[Data Quality]
  DQ -->|Falha crítica| QUAR[Quarentena + rollback]
  DQ -->|Contratos essenciais válidos| INT[Agregação por granularidade]
  INT --> MODEL[Dimensões e fatos]
  MODEL --> MART[Data marts e análises]
  MART --> REC[Reconciliação independente]
  REC --> EXP[Snapshot CSV + Parquet]
  EXP --> BI[Power BI / M / DAX / especificação]
  MART --> REPORT[Relatório e decisões de negócio]
```

Detalhes: [arquitetura](docs/architecture.md), [ETL](docs/etl_documentation.md), [lineage](docs/data_lineage.md) e [decisões técnicas](docs/decisions.md).

## Fontes e período

- **Olist:** nove arquivos do [Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), baixados pelo endpoint oficial. Período observado de compras: 04/09/2016 a 17/10/2018. Checksums em [source_manifest.json](data/source_manifest.json).
- **IBGE:** [API oficial de localidades](https://servicodados.ibge.gov.br/api/docs/localidades), uma pequena coleta de 27 UFs com macroregiões. Timeout, duas tentativas adicionais controladas, validação do JSON, cache e fallback documentado.
- **Excel:** [metas_comerciais.xlsx](data/external/metas_comerciais.xlsx), entrada corporativa sintética baseada no histórico, descrita abaixo.

O código original usa MIT. O dataset e seus derivados preservam atribuição e condições **CC BY-NC-SA 4.0**. CSVs brutos, bancos, exportações volumosas e quarentena não são versionados. Consulte [licenciamento dos dados](DATA_LICENSE.md).

## Excel: cenário de portfólio, não metas reais

Cada região/mês de 2018 usa como baseline o GMV entregue da mesma região no mesmo mês de 2017. A fórmula é `ROUND(baseline_gmv_brl × (1 + target_growth_pct), 2)`.

**10% é uma premissa ilustrativa de cenário, não uma meta da Olist nem uma previsão estimada.** A fonte preserva `baseline_month`, `baseline_gmv_brl`, `target_growth_pct`, `target_gmv_brl`, `scenario_type` e `source_type = SYNTHETIC_BUSINESS_TARGET`. A aba `scenario_metadata` registra metodologia, finalidade e `real_olist_target = false`.

O pipeline revalida cobertura do mês, volume regional mínimo de 30 pedidos e reconciliação do baseline. Janeiro/2017 possui registros em 27 de 31 dias; seus cinco baselines regionais permanecem visíveis, mas não entram no atingimento de janeiro/2018. Ausência de registros em um dia não comprova perda de dados: a exclusão é conservadora. Meses alvo fora da janela comparável também ficam sem atingimento.

**Nenhuma conclusão sobre o desempenho observado depende dessas metas.** O Power BI reserva um painel identificado como análise de cenário de portfólio. [Metodologia completa](docs/synthetic_targets.md).

## Qualidade de dados

As 72 regras cobrem chaves, integridade referencial, completude, domínios, ranges, eventos, duplicidades e conciliação financeira. A execução real encontra **11 regras com ocorrências e zero falha crítica**. Uma ocorrência pode representar uma anomalia a investigar ou um diagnóstico de granularidade legítima.

| Ocorrência | Quantidade | Decisão |
|---|---:|---|
| Produtos sem categoria | 610 | Membro explícito `unknown` |
| Coleta anterior à aprovação registrada | 1.359 | Evidência preservada; sem presumir causa |
| Entrega anterior à coleta registrada | 23 | Sinalização para investigação |
| Entregues sem timestamp de entrega | 8 | Fora do denominador do SLA |
| Entregue sem registro de pagamento | 1 | Pagamento ausente continua NULL |
| Divergência financeira acima de R$ 0,01 | 303 | Comparar pagamentos com itens + frete usando DECIMAL |
| Repetições exatas de geolocalização | 261.831 | Diagnóstico; sem join direto por prefixo não único |

O score calculado é **99,9148/100**: média dos cinco scores de dimensão, cada um calculado pela média de aprovação das regras elegíveis. É uma convenção transparente de monitoramento, não probabilidade de correção. O score deve ser lido com as severidades e exceções. [Regras](config/quality_checks.json) · [relatório de qualidade](reports/data_quality/quality_report.md) · [política de qualidade](docs/data_quality.md).

## Modelo e prevenção de duplicação

`fact_orders` tem uma linha por pedido. Itens, pagamentos e reviews mantêm seus próprios grãos. Antes de construir o fato de pedidos, itens e pagamentos são agregados separadamente por `order_id`, e a última resposta é selecionada por pedido. Não existe o join multiplicador `orders → items → payments` para calcular totais.

As dimensões compartilhadas são calendário, cliente, produto, seller, categoria e geografia. `customer_id` identifica o registro ligado ao pedido; `customer_unique_id` sustenta recorrência observada. Reviews usam chave `(order_id, review_id)`. Experiência de sellers é agregada a pedido/seller e não ponderada inadvertidamente pela quantidade de itens.

[Modelo para BI](powerbi/data_model.md) · [dicionário de dados](docs/data_dictionary.md) · [37 KPIs documentados](docs/kpi_dictionary.md).

## Power BI

Preparação para **Executive Overview, Sales Performance, Customer Experience, Logistics, Seller Performance e Data Quality**:

- [Guia de importação e validação](docs/powerbi_guide.md)
- [Consultas Power Query tipadas](powerbi/queries) e [relacionamentos](powerbi/relationships.json)
- [Medidas DAX](powerbi/dax_measures.md), incluindo contexto explícito por itens, SLA e cenário isolado
- [Especificação visual](powerbi/dashboard_specification.md) e [tema JSON](powerbi/theme/olist.json)

O comando `python -m olist.cli verify` confere os arquivos de entrada contra os cabeçalhos esperados pelo Power Query. A auditoria também valida as chaves do modelo. A execução nativa de M e DAX e a montagem do PBIX dependem do Power BI Desktop.

## Como executar

Pré-requisito: Python 3.11+ e terminal aberto na raiz do projeto.

```bash
git clone https://github.com/josepedrosoaresdesouzanetto-max/olist-analytics-platform.git
cd olist-analytics-platform
python -m venv .venv
```

Ative o ambiente com `.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` no Linux/macOS. Depois:

```bash
python -m pip install -e ".[dev]"
python -m olist.cli download
python -m olist.cli pipeline
python -m olist.cli verify
python -m pytest
python -m ruff check src tests scripts
```

Com Make disponível: `make setup`, `make download`, `make pipeline`, `make test`; `make all` executa download, pipeline, lint e testes após o setup. Caminhos são relativos ao projeto; `--root` permite executar de outro diretório. O pipeline aceita `--offline` para usar o cache IBGE validado.

O download oficial funcionou sem autenticação. Se o Kaggle passar a exigir acesso, use sua configuração já autorizada com `kaggle datasets download -d olistbr/brazilian-ecommerce --unzip -p data/raw`. Não substitua arquivos que conflitem com o manifesto. Não há tokens no projeto.

Após o pipeline, `data/processed/latest.json` identifica uma pasta completa de CSV/Parquet para importação. O banco fica em `database/analytics.duckdb`; os brutos permanecem inalterados. Logs e evidência de falha são preservados.

Para reconstruir a figura: `python scripts/build_figures.py`. Para explorar o notebook, instale `nbformat nbclient ipykernel jupyterlab` no ambiente e abra [exploratory_analysis.ipynb](notebooks/exploratory_analysis.ipynb). Ele já contém saídas de dez células executadas; a lógica de produção permanece em scripts e SQL.

## Testes e CI

A suíte local atual possui **40 testes aprovados**. Exercita schema drift, precisão numérica, API/cache, fórmulas Excel, chaves, ranges, integridade, joins com múltiplos filhos, limite de dia do SLA, idempotência e rollback. Dez controles independentes reconciliam CSV/Decimal com o modelo, e os marts reconciliam GMV sem duplicação.

GitHub Actions executa lint e fixtures sintéticas em Python 3.11 e 3.13, sem credenciais nem download do dataset completo. Os testes que exigem o warehouse real são explicitamente pulados no CI e executados localmente após o pipeline. [Workflow](.github/workflows/tests.yml) · [Reconciliação](reports/data_quality/reconciliation.json) · [Auditoria final: 132 verificações aprovadas](docs/final_audit.md).

## Organização

```text
config/       configurações, schemas, regras e definições
src/olist/    ingestão, API, Excel, staging, qualidade, pipeline e relatórios
sql/          staging, intermediates, dimensions, facts, marts e analytics
tests/        unit, integration e data_quality
data/         raw local, referências, Excel e exports locais por execução
database/     warehouse local, fora do Git
powerbi/      queries M, DAX, modelo, relacionamentos, tema e especificação
reports/      profiling, qualidade, reconciliação e relatório de negócio
notebooks/    uma exploração executada, sem lógica de produção
docs/         arquitetura, dicionários, metodologia, estudo de caso e auditoria
```

## Recomendações e limitações

A diferença de satisfação por atraso sugere testar alertas e revisão de prazos em grupos comparáveis. A concentração por seller ajuda a priorizar a investigação, com volume mínimo e cuidado com pedidos multiseller. Divergências financeiras devem ser rastreadas na fonte, sem inventar ajustes. Cada recomendação detalhada traz evidência, hipótese de impacto e como medir sucesso no [relatório executivo](reports/business/executive_summary.md).

Os dados são históricos e anonimizados, com cobertura limitada de marketplaces e censura no fim do período. A janela conservadora de comparações é fevereiro/2017–julho/2018; ela não prova completude de todos os canais. Não há custos completos para calcular lucro, dados atuais para avaliar a operação presente ou desenho causal para atribuir efeitos. Recorrência é observada na amostra.

Próximas evoluções dependem de novas fontes: semântica operacional validada, transportadoras, custos e histórico mais completo.
