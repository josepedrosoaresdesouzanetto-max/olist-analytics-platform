# Data dictionary

Gerado contra schemas DuckDB executados. `nullable` é a declaração física DuckDB (CTAS permissivo), não a ausência de contrato: chaves são impostas pelas regras de qualidade e auditadas nos testes. `description` descreve o campo; `business_definition` informa aplicação no grão da tabela; source aponta à transformação executável. Camadas raw/staging seguem config/schemas.json e o profiling.

## analysis_category_experience

**Grão:** category_key, mínimo 30 pedidos. **Linhas nesta execução:** 63.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| category_key | VARCHAR | Categoria original em português como chave textual; NULL original mapeado para unknown. | [sql/analytics/category_experience.sql](../sql/analytics/category_experience.sql) | YES | Aplicar no grão category_key, mínimo 30 pedidos; escopo/denominador conforme definição acima. |
| orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/analytics/category_experience.sql](../sql/analytics/category_experience.sql) | YES | Aplicar no grão category_key, mínimo 30 pedidos; escopo/denominador conforme definição acima. |
| items | HUGEINT | Contagem de linhas de itens; somável em partições exclusivas. | [sql/analytics/category_experience.sql](../sql/analytics/category_experience.sql) | YES | Aplicar no grão category_key, mínimo 30 pedidos; escopo/denominador conforme definição acima. |
| gmv | DECIMAL(38,2) | Soma dos preços de itens de pedidos entregues no grão da tabela. Não é receita líquida, comissão ou lucro. | [sql/analytics/category_experience.sql](../sql/analytics/category_experience.sql) | YES | Aplicar no grão category_key, mínimo 30 pedidos; escopo/denominador conforme definição acima. |
| freight | DECIMAL(38,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/analytics/category_experience.sql](../sql/analytics/category_experience.sql) | YES | Aplicar no grão category_key, mínimo 30 pedidos; escopo/denominador conforme definição acima. |
| average_delivery_days | DOUBLE | Dias decorridos compra–entrega, precisão fracionária; apenas intervalos válidos de pedidos entregues. A versão average é média no grão da tabela. | [sql/analytics/category_experience.sql](../sql/analytics/category_experience.sql) | YES | Aplicar no grão category_key, mínimo 30 pedidos; escopo/denominador conforme definição acima. |
| average_review | DOUBLE | Score de 1 a 5. review_score em fact_reviews preserva a observação; latest escolhe última resposta por pedido; average agrega essas respostas no grão declarado. | [sql/analytics/category_experience.sql](../sql/analytics/category_experience.sql) | YES | Aplicar no grão category_key, mínimo 30 pedidos; escopo/denominador conforme definição acima. |
| reviewed_orders | BIGINT | Quantidade de pedidos com review não nulo; denominador de médias/taxas de satisfação. | [sql/analytics/category_experience.sql](../sql/analytics/category_experience.sql) | YES | Aplicar no grão category_key, mínimo 30 pedidos; escopo/denominador conforme definição acima. |
| late_rate | DOUBLE | late_orders / pedidos elegíveis; NULL sem população. | [sql/analytics/category_experience.sql](../sql/analytics/category_experience.sql) | YES | Aplicar no grão category_key, mínimo 30 pedidos; escopo/denominador conforme definição acima. |

## analysis_cohorts

**Grão:** cohort + age. **Linhas nesta execução:** 171.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| cohort | DATE | Primeiro mês de compra entregue observado para o cliente; anteriores à janela comparável são excluídos da matriz. | [sql/analytics/customer_cohorts.sql](../sql/analytics/customer_cohorts.sql) | YES | Aplicar no grão cohort + age; escopo/denominador conforme definição acima. |
| cohort_size | BIGINT | Clientes distintos da coorte de primeira compra observada. | [sql/analytics/customer_cohorts.sql](../sql/analytics/customer_cohorts.sql) | YES | Aplicar no grão cohort + age; escopo/denominador conforme definição acima. |
| age | BIGINT | Distância inteira em meses entre primeira compra observada e mês de atividade. | [sql/analytics/customer_cohorts.sql](../sql/analytics/customer_cohorts.sql) | YES | Aplicar no grão cohort + age; escopo/denominador conforme definição acima. |
| observed_month | DATE | Mês civil da célula de coorte; futuros fora da janela não são materializados. | [sql/analytics/customer_cohorts.sql](../sql/analytics/customer_cohorts.sql) | YES | Aplicar no grão cohort + age; escopo/denominador conforme definição acima. |
| active_customers | BIGINT | Clientes da coorte com compra entregue no mês; uma presença por cliente-mês. | [sql/analytics/customer_cohorts.sql](../sql/analytics/customer_cohorts.sql) | YES | Aplicar no grão cohort + age; escopo/denominador conforme definição acima. |
| observed_repeat_rate | DOUBLE | active_customers / cohort_size; taxa de compra observada, não retenção total ou churn. | [sql/analytics/customer_cohorts.sql](../sql/analytics/customer_cohorts.sql) | YES | Aplicar no grão cohort + age; escopo/denominador conforme definição acima. |

## analysis_customer_segments

**Grão:** customer_unique_id. **Linhas nesta execução:** 93358.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| customer_unique_id | VARCHAR | Identificador anonimizado de cliente recorrente observado no dataset. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão customer_unique_id; escopo/denominador conforme definição acima. |
| orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão customer_unique_id; escopo/denominador conforme definição acima. |
| gmv | DECIMAL(38,2) | Soma dos preços de itens de pedidos entregues no grão da tabela. Não é receita líquida, comissão ou lucro. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão customer_unique_id; escopo/denominador conforme definição acima. |
| first_purchase | DATE | Primeira, última ou próxima compra entregue observada por customer_unique_id. Não representa histórico completo fora da amostra. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão customer_unique_id; escopo/denominador conforme definição acima. |
| last_purchase | DATE | Primeira, última ou próxima compra entregue observada por customer_unique_id. Não representa histórico completo fora da amostra. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão customer_unique_id; escopo/denominador conforme definição acima. |
| segment | VARCHAR | Observed repeat se mais de uma compra entregue observada; caso contrário Observed single purchase. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão customer_unique_id; escopo/denominador conforme definição acima. |

## analysis_cx_associations

**Grão:** association. **Linhas nesta execução:** 3.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| association | VARCHAR | Par de variáveis analisado: frete, delivery_days ou delay_days versus score. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão association; escopo/denominador conforme definição acima. |
| paired_orders | BIGINT | Observações com ambos os valores presentes para correlação. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão association; escopo/denominador conforme definição acima. |
| pearson_r | DOUBLE | Correlação Pearson descritiva, scores ordinais tratados numericamente; não prova causalidade. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão association; escopo/denominador conforme definição acima. |

## analysis_cx_groups

**Grão:** delivery_group. **Linhas nesta execução:** 3.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| delivery_group | VARCHAR | Late, On time ou Unknown conforme elegibilidade e atraso. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão delivery_group; escopo/denominador conforme definição acima. |
| orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão delivery_group; escopo/denominador conforme definição acima. |
| reviewed_orders | BIGINT | Quantidade de pedidos com review não nulo; denominador de médias/taxas de satisfação. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão delivery_group; escopo/denominador conforme definição acima. |
| average_review | DOUBLE | Score de 1 a 5. review_score em fact_reviews preserva a observação; latest escolhe última resposta por pedido; average agrega essas respostas no grão declarado. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão delivery_group; escopo/denominador conforme definição acima. |
| negative_review_rate | DOUBLE | Pedidos com review 1 ou 2 / pedidos avaliados, no escopo da tabela. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão delivery_group; escopo/denominador conforme definição acima. |
| review_standard_error | DOUBLE | Desvio padrão amostral do score / raiz do número de reviews. Diagnóstico descritivo, sem inferência causal. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão delivery_group; escopo/denominador conforme definição acima. |

## analysis_month_coverage

**Grão:** month. **Linhas nesta execução:** 26.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| month | DATE | Em dim_date, nome inglês do mês; nas demais tabelas, primeiro dia do mês analítico. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| observed_orders | BIGINT | Pedidos em todos os status por mês para diagnosticar cobertura. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| global_observed_days | BIGINT | Dias distintos com ao menos uma compra no conjunto geral durante o mês. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| calendar_days | BIGINT | Quantidade de dias civis esperados no mês (28–31). | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| calendar_coverage_sufficient | BOOLEAN | Mês dentro dos limites observados e todos os dias representados; não garante completude de marketplace. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |

## analysis_outliers

**Grão:** order_id com sinalização. **Linhas nesta execução:** 18124.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| order_id | VARCHAR | Identificador anonimizado do pedido; chave única em fact_orders. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |
| item_value | DECIMAL(18,2) | Preço do item em BRL; em fact_orders/int_orders soma por pedido. Não inclui frete. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |
| freight_value | DECIMAL(18,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |
| delivery_days | DOUBLE | Dias decorridos compra–entrega, precisão fracionária; apenas intervalos válidos de pedidos entregues. A versão average é média no grão da tabela. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |
| value_fence | DECIMAL(18,3) | Q3 + 1.5×IQR para valor, frete ou prazo de pedidos entregues; limite superior diagnóstico. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |
| freight_fence | DECIMAL(18,3) | Q3 + 1.5×IQR para valor, frete ou prazo de pedidos entregues; limite superior diagnóstico. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |
| delivery_fence | DOUBLE | Q3 + 1.5×IQR para valor, frete ou prazo de pedidos entregues; limite superior diagnóstico. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |
| value_outlier | BOOLEAN | Valor acima do fence correspondente; nenhuma remoção automática. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |
| freight_outlier | BOOLEAN | Valor acima do fence correspondente; nenhuma remoção automática. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |
| delivery_outlier | BOOLEAN | Valor acima do fence correspondente; nenhuma remoção automática. | [sql/analytics/outliers.sql](../sql/analytics/outliers.sql) | YES | Aplicar no grão order_id com sinalização; escopo/denominador conforme definição acima. |

## analysis_pareto

**Grão:** seller_id. **Linhas nesta execução:** 2970.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| seller_id | VARCHAR | Identificador anonimizado do seller; desfecho do pedido não prova responsabilidade do seller. | [sql/analytics/pareto.sql](../sql/analytics/pareto.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| gmv | DECIMAL(38,2) | Soma dos preços de itens de pedidos entregues no grão da tabela. Não é receita líquida, comissão ou lucro. | [sql/analytics/pareto.sql](../sql/analytics/pareto.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| seller_position | BIGINT | Posição determinística por GMV decrescente e seller_id para desempate. | [sql/analytics/pareto.sql](../sql/analytics/pareto.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| total_sellers | BIGINT | Sellers com ao menos um pedido entregue no escopo completo. | [sql/analytics/pareto.sql](../sql/analytics/pareto.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| cumulative_gmv_share | DOUBLE | GMV acumulado por posição de seller / GMV total entregue. | [sql/analytics/pareto.sql](../sql/analytics/pareto.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |

## analysis_payment_methods

**Grão:** payment_type. **Linhas nesta execução:** 5.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| payment_type | VARCHAR | Método de pagamento: credit_card, debit_card, boleto, voucher ou not_defined. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão payment_type; escopo/denominador conforme definição acima. |
| payment_records | BIGINT | Número de registros de pagamento no grão da tabela, não quantidade de parcelas. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão payment_type; escopo/denominador conforme definição acima. |
| orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão payment_type; escopo/denominador conforme definição acima. |
| paid_value | DECIMAL(38,2) | Valor pago em BRL; cada sequência de pagamento entra uma vez; não multiplicar por parcelas. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão payment_type; escopo/denominador conforme definição acima. |
| average_payment | DOUBLE | Valor pago médio por registro de pagamento, não ticket médio por pedido. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão payment_type; escopo/denominador conforme definição acima. |
| average_installments_known | DOUBLE | Média de parcelas por registro com valor >=1; não ponderada pelo valor pago. | [sql/analytics/cx_associations.sql](../sql/analytics/cx_associations.sql) | YES | Aplicar no grão payment_type; escopo/denominador conforme definição acima. |

## analysis_repeat_intervals

**Grão:** order_id entregue. **Linhas nesta execução:** 96478.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| order_id | VARCHAR | Identificador anonimizado do pedido; chave única em fact_orders. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| customer_unique_id | VARCHAR | Identificador anonimizado de cliente recorrente observado no dataset. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| purchase_date | DATE | Data civil da compra extraída do timestamp original; calendário comercial ativo. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| next_purchase_date | DATE | Primeira, última ou próxima compra entregue observada por customer_unique_id. Não representa histórico completo fora da amostra. | [sql/analytics/segments.sql](../sql/analytics/segments.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |

## data_quality_issues

**Grão:** run_id + check_name + source_row da tabela. **Linhas nesta execução:** 265756.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| run_id | VARCHAR | UUID de execução real; relaciona logs, exportações e histórico. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name + source_row da tabela; escopo/denominador conforme definição acima. |
| check_name | VARCHAR | Nome estável da regra, tabela avaliada e coluna(s) envolvida(s). | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name + source_row da tabela; escopo/denominador conforme definição acima. |
| table_name | VARCHAR | Nome estável da regra, tabela avaliada e coluna(s) envolvida(s). | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name + source_row da tabela; escopo/denominador conforme definição acima. |
| severity | VARCHAR | CRITICAL bloqueia; HIGH risco relevante; MEDIUM investigar; LOW cobertura/diagnóstico. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name + source_row da tabela; escopo/denominador conforme definição acima. |
| source_row | BIGINT | Número sequencial da linha de dados lida do CSV (não linha física devido a texto multiline). | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name + source_row da tabela; escopo/denominador conforme definição acima. |
| record_json | VARCHAR | Cópia JSON da linha staging sinalizada, para investigação; não reidentificar pessoas. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name + source_row da tabela; escopo/denominador conforme definição acima. |

## data_quality_results

**Grão:** run_id + check_name. **Linhas nesta execução:** 72.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| run_id | VARCHAR | UUID de execução real; relaciona logs, exportações e histórico. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| check_name | VARCHAR | Nome estável da regra, tabela avaliada e coluna(s) envolvida(s). | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| table_name | VARCHAR | Nome estável da regra, tabela avaliada e coluna(s) envolvida(s). | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| column_name | VARCHAR | Nome estável da regra, tabela avaliada e coluna(s) envolvida(s). | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| dimension | VARCHAR | Dimensão de qualidade: completeness, validity, uniqueness, integrity, consistency ou diagnostic. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| severity | VARCHAR | CRITICAL bloqueia; HIGH risco relevante; MEDIUM investigar; LOW cobertura/diagnóstico. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| records_checked | BIGINT | Número de linhas elegíveis para a regra; denominador explícito. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| records_failed | BIGINT | Linhas elegíveis que falharam. Somar entre regras não produz registros únicos. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| failure_rate | DOUBLE | records_failed / records_checked; NULL quando não há população elegível. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| execution_timestamp | TIMESTAMP WITH TIME ZONE | Instante UTC com timezone do início, fim ou execução da regra, conforme coluna. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| description | VARCHAR | Interpretação e regra de negócio registrada no catálogo de qualidade. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |
| include_in_score | BOOLEAN | False para diagnósticos de repetição/grão legítimo; excluídos do score agregado. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + check_name; escopo/denominador conforme definição acima. |

## data_quality_summary

**Grão:** run_id + dimension. **Linhas nesta execução:** 5.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| run_id | VARCHAR | UUID de execução real; relaciona logs, exportações e histórico. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| dimension | VARCHAR | Dimensão de qualidade: completeness, validity, uniqueness, integrity, consistency ou diagnostic. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| checks_executed | BIGINT | Quantidade de regras executadas no escopo de execução/dimensão. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| records_checked | HUGEINT | Número de linhas elegíveis para a regra; denominador explícito. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| records_failed | HUGEINT | Linhas elegíveis que falharam. Somar entre regras não produz registros únicos. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| dimension_score | DOUBLE | 100×média de taxas de aprovação das regras elegíveis incluídas na dimensão. | [src/olist/quality.py](../src/olist/quality.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |

## dim_category

**Grão:** category_key. **Linhas nesta execução:** 74.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| category_key | VARCHAR | Categoria original em português como chave textual; NULL original mapeado para unknown. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão category_key; escopo/denominador conforme definição acima. |
| category_pt | VARCHAR | Categoria original em português como chave textual; NULL original mapeado para unknown. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão category_key; escopo/denominador conforme definição acima. |
| category_en | VARCHAR | Tradução inglesa quando disponível, senão rótulo original ou unknown. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão category_key; escopo/denominador conforme definição acima. |
| has_translation | BOOLEAN | Indica cobertura efetiva na tabela original de traduções. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão category_key; escopo/denominador conforme definição acima. |

## dim_customer

**Grão:** customer_id. **Linhas nesta execução:** 99441.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| customer_id | VARCHAR | Chave do registro de cliente associado ao pedido; não representa recorrência. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão customer_id; escopo/denominador conforme definição acima. |
| customer_unique_id | VARCHAR | Identificador anonimizado de cliente recorrente observado no dataset. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão customer_id; escopo/denominador conforme definição acima. |
| zip_prefix | VARCHAR | Cidade normalizada por trim/lower ou prefixo CEP de cinco caracteres; não é código IBGE de município. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão customer_id; escopo/denominador conforme definição acima. |
| city | VARCHAR | Cidade normalizada por trim/lower ou prefixo CEP de cinco caracteres; não é código IBGE de município. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão customer_id; escopo/denominador conforme definição acima. |
| state_code | VARCHAR | UF brasileira de duas letras. Em cliente é destino/comprador; em seller é origem do vendedor. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão customer_id; escopo/denominador conforme definição acima. |

## dim_date

**Grão:** data civil. **Linhas nesta execução:** 1827.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| date | DATE | Chave de calendário: uma linha por data civil, incluindo anos completos da faixa de eventos. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| year | INTEGER | Componente inteiro do calendário: ano, trimestre, mês ou dia do mês. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| quarter | INTEGER | Componente inteiro do calendário: ano, trimestre, mês ou dia do mês. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| month_number | INTEGER | Componente inteiro do calendário: ano, trimestre, mês ou dia do mês. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| month | VARCHAR | Em dim_date, nome inglês do mês; nas demais tabelas, primeiro dia do mês analítico. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| year_month | VARCHAR | Rótulo YYYY-MM; ordenação cronológica lexical. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| week | INTEGER | Semana ISO e ano correspondente; não confundir ano ISO com ano civil na virada. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| iso_year | INTEGER | Semana ISO e ano correspondente; não confundir ano ISO com ano civil na virada. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| day | INTEGER | Componente inteiro do calendário: ano, trimestre, mês ou dia do mês. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| day_of_week | INTEGER | Dia ISO 1=segunda até 7=domingo, nome do dia ou indicador de sábado/domingo. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| day_name | VARCHAR | Dia ISO 1=segunda até 7=domingo, nome do dia ou indicador de sábado/domingo. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |
| is_weekend | BOOLEAN | Dia ISO 1=segunda até 7=domingo, nome do dia ou indicador de sábado/domingo. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão data civil; escopo/denominador conforme definição acima. |

## dim_geography

**Grão:** state_code. **Linhas nesta execução:** 27.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| state_code | VARCHAR | UF brasileira de duas letras. Em cliente é destino/comprador; em seller é origem do vendedor. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão state_code; escopo/denominador conforme definição acima. |
| state_name | VARCHAR | Nome da UF, código oficial ou macroregião obtidos na API IBGE. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão state_code; escopo/denominador conforme definição acima. |
| ibge_id | INTEGER | Nome da UF, código oficial ou macroregião obtidos na API IBGE. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão state_code; escopo/denominador conforme definição acima. |
| region | VARCHAR | Nome da UF, código oficial ou macroregião obtidos na API IBGE. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão state_code; escopo/denominador conforme definição acima. |

## dim_product

**Grão:** product_id. **Linhas nesta execução:** 32951.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| product_id | VARCHAR | Identificador anonimizado do produto, referenciado pela dimensão produto. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão product_id; escopo/denominador conforme definição acima. |
| category_key | VARCHAR | Categoria original em português como chave textual; NULL original mapeado para unknown. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão product_id; escopo/denominador conforme definição acima. |
| product_name_length | INTEGER | Comprimento informado do nome ou descrição; corrige apenas o typo original _lenght no nome da coluna. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão product_id; escopo/denominador conforme definição acima. |
| product_description_length | INTEGER | Comprimento informado do nome ou descrição; corrige apenas o typo original _lenght no nome da coluna. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão product_id; escopo/denominador conforme definição acima. |
| product_photos_qty | INTEGER | Quantidade de fotos informada para o produto. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão product_id; escopo/denominador conforme definição acima. |
| product_weight_g | INTEGER | Peso informado do produto em gramas, pode estar ausente. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão product_id; escopo/denominador conforme definição acima. |
| product_length_cm | INTEGER | Dimensão física informada em centímetros; preserva NULL da fonte. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão product_id; escopo/denominador conforme definição acima. |
| product_height_cm | INTEGER | Dimensão física informada em centímetros; preserva NULL da fonte. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão product_id; escopo/denominador conforme definição acima. |
| product_width_cm | INTEGER | Dimensão física informada em centímetros; preserva NULL da fonte. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão product_id; escopo/denominador conforme definição acima. |

## dim_seller

**Grão:** seller_id. **Linhas nesta execução:** 3095.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| seller_id | VARCHAR | Identificador anonimizado do seller; desfecho do pedido não prova responsabilidade do seller. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| zip_prefix | VARCHAR | Cidade normalizada por trim/lower ou prefixo CEP de cinco caracteres; não é código IBGE de município. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| city | VARCHAR | Cidade normalizada por trim/lower ou prefixo CEP de cinco caracteres; não é código IBGE de município. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| state_code | VARCHAR | UF brasileira de duas letras. Em cliente é destino/comprador; em seller é origem do vendedor. | [sql/dimensions/dimensions.sql](../sql/dimensions/dimensions.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |

## fact_order_items

**Grão:** order_id + order_item_id. **Linhas nesta execução:** 112650.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| order_id | VARCHAR | Identificador anonimizado do pedido; chave única em fact_orders. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| order_item_id | INTEGER | Sequência do item dentro do pedido; não é quantidade vendida multiplicável. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| product_id | VARCHAR | Identificador anonimizado do produto, referenciado pela dimensão produto. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| seller_id | VARCHAR | Identificador anonimizado do seller; desfecho do pedido não prova responsabilidade do seller. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| customer_id | VARCHAR | Chave do registro de cliente associado ao pedido; não representa recorrência. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| purchase_date | DATE | Data civil da compra extraída do timestamp original; calendário comercial ativo. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| order_status | VARCHAR | Status final observado: delivered, shipped, canceled, unavailable, invoiced, processing, created ou approved. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| is_delivered | BOOLEAN | Status final igual a delivered; principal filtro comercial. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| shipping_limit_date | TIMESTAMP | Limite para expedição do item conforme fonte; não é entrega prometida ao cliente. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| item_value | DECIMAL(18,2) | Preço do item em BRL; em fact_orders/int_orders soma por pedido. Não inclui frete. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |
| freight_value | DECIMAL(18,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + order_item_id; escopo/denominador conforme definição acima. |

## fact_order_sellers

**Grão:** order_id + seller_id. **Linhas nesta execução:** 100010.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| order_id | VARCHAR | Identificador anonimizado do pedido; chave única em fact_orders. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| seller_id | VARCHAR | Identificador anonimizado do seller; desfecho do pedido não prova responsabilidade do seller. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| item_value | DECIMAL(38,2) | Preço do item em BRL; em fact_orders/int_orders soma por pedido. Não inclui frete. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| freight_value | DECIMAL(38,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| customer_id | VARCHAR | Chave do registro de cliente associado ao pedido; não representa recorrência. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| purchase_date | DATE | Data civil da compra extraída do timestamp original; calendário comercial ativo. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| is_delivered | BOOLEAN | Status final igual a delivered; principal filtro comercial. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| is_late | BOOLEAN | Entrega válida em data posterior à prometida; NULL quando não elegível. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| delivery_days | DOUBLE | Dias decorridos compra–entrega, precisão fracionária; apenas intervalos válidos de pedidos entregues. A versão average é média no grão da tabela. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| latest_review_score | INTEGER | Score de 1 a 5. review_score em fact_reviews preserva a observação; latest escolhe última resposta por pedido; average agrega essas respostas no grão declarado. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |
| seller_count | BIGINT | Quantidade distinta de sellers associados ao pedido. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + seller_id; escopo/denominador conforme definição acima. |

## fact_orders

**Grão:** order_id. **Linhas nesta execução:** 99441.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| order_id | VARCHAR | Identificador anonimizado do pedido; chave única em fact_orders. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| customer_id | VARCHAR | Chave do registro de cliente associado ao pedido; não representa recorrência. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| customer_unique_id | VARCHAR | Identificador anonimizado de cliente recorrente observado no dataset. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| state_code | VARCHAR | UF brasileira de duas letras. Em cliente é destino/comprador; em seller é origem do vendedor. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| order_status | VARCHAR | Status final observado: delivered, shipped, canceled, unavailable, invoiced, processing, created ou approved. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| purchase_date | DATE | Data civil da compra extraída do timestamp original; calendário comercial ativo. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| approved_date | DATE | Data civil do evento de aprovação, entrega efetiva ou promessa, conforme o nome. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| delivered_date | DATE | Data civil do evento de aprovação, entrega efetiva ou promessa, conforme o nome. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| estimated_date | DATE | Data civil do evento de aprovação, entrega efetiva ou promessa, conforme o nome. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| order_purchase_timestamp | TIMESTAMP | Timestamp original da compra; relógio local sem timezone confirmado. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| order_approved_at | TIMESTAMP | Timestamp observado da aprovação; NULL se evento não registrado. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| order_delivered_carrier_date | TIMESTAMP | Timestamp da transferência/coleta pela transportadora conforme a fonte. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| order_delivered_customer_date | TIMESTAMP | Timestamp observado de entrega ao cliente; exigido para SLA. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| order_estimated_delivery_date | TIMESTAMP | Promessa original de entrega; todo o dia civil é aceito como pontual. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| item_count | BIGINT | Contagem de linhas de itens; somável em partições exclusivas. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| item_value | DECIMAL(18,2) | Preço do item em BRL; em fact_orders/int_orders soma por pedido. Não inclui frete. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| freight_value | DECIMAL(18,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| payment_count | BIGINT | Número de registros de pagamento no grão da tabela, não quantidade de parcelas. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| payment_value | DECIMAL(38,2) | Valor pago em BRL; cada sequência de pagamento entra uma vez; não multiplicar por parcelas. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| seller_count | BIGINT | Quantidade distinta de sellers associados ao pedido. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| latest_review_score | INTEGER | Score de 1 a 5. review_score em fact_reviews preserva a observação; latest escolhe última resposta por pedido; average agrega essas respostas no grão declarado. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| latest_review_id | VARCHAR | Review selecionado por maior answer timestamp, creation timestamp, review_id e source_row. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| payment_delta | DECIMAL(38,2) | Soma de pagamentos menos soma de itens e frete por pedido. NULL sem fonte pareável. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| is_delivered | BOOLEAN | Status final igual a delivered; principal filtro comercial. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| is_approved | BOOLEAN | Existe timestamp de aprovação; não se limita ao status final approved. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| delivery_days | DOUBLE | Dias decorridos compra–entrega, precisão fracionária; apenas intervalos válidos de pedidos entregues. A versão average é média no grão da tabela. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| approval_hours | DOUBLE | Horas decorridas compra–aprovação em intervalos válidos; average agrega no grão da tabela. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| purchase_to_ship_days | DOUBLE | Dias decorridos compra–coleta em intervalos não negativos; average agrega no grão da tabela. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| is_late | BOOLEAN | Entrega válida em data posterior à prometida; NULL quando não elegível. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| delay_days | BIGINT | Máximo entre zero e dias civis entrega menos promessa, apenas elegíveis. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |
| has_event_sequence_issue | BOOLEAN | Indicador de coleta anterior à aprovação ou entrega anterior à coleta; causa não presumida. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id; escopo/denominador conforme definição acima. |

## fact_payments

**Grão:** order_id + payment_sequential. **Linhas nesta execução:** 103886.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| order_id | VARCHAR | Identificador anonimizado do pedido; chave única em fact_orders. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + payment_sequential; escopo/denominador conforme definição acima. |
| payment_sequential | INTEGER | Sequência de pagamento dentro do pedido; parte da chave composta. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + payment_sequential; escopo/denominador conforme definição acima. |
| payment_type | VARCHAR | Método de pagamento: credit_card, debit_card, boleto, voucher ou not_defined. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + payment_sequential; escopo/denominador conforme definição acima. |
| payment_installments | INTEGER | Número de parcelas informado; zero é sinalizado e excluído das médias conhecidas. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + payment_sequential; escopo/denominador conforme definição acima. |
| payment_value | DECIMAL(18,2) | Valor pago em BRL; cada sequência de pagamento entra uma vez; não multiplicar por parcelas. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + payment_sequential; escopo/denominador conforme definição acima. |
| customer_id | VARCHAR | Chave do registro de cliente associado ao pedido; não representa recorrência. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + payment_sequential; escopo/denominador conforme definição acima. |
| purchase_date | DATE | Data civil da compra extraída do timestamp original; calendário comercial ativo. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + payment_sequential; escopo/denominador conforme definição acima. |
| is_delivered | BOOLEAN | Status final igual a delivered; principal filtro comercial. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + payment_sequential; escopo/denominador conforme definição acima. |

## fact_reviews

**Grão:** order_id + review_id. **Linhas nesta execução:** 99224.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| source_row | BIGINT | Número sequencial da linha de dados lida do CSV (não linha física devido a texto multiline). | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| review_id | VARCHAR | Identificador de review; só é único em conjunto com order_id. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| order_id | VARCHAR | Identificador anonimizado do pedido; chave única em fact_orders. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| review_score | INTEGER | Score de 1 a 5. review_score em fact_reviews preserva a observação; latest escolhe última resposta por pedido; average agrega essas respostas no grão declarado. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| review_comment_title | VARCHAR | Texto opcional anonimizado da avaliação. Ausência não viola completude obrigatória. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| review_comment_message | VARCHAR | Texto opcional anonimizado da avaliação. Ausência não viola completude obrigatória. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| review_creation_date | TIMESTAMP | Timestamp da criação ou resposta à avaliação, conforme campo original. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| review_answer_timestamp | TIMESTAMP | Timestamp da criação ou resposta à avaliação, conforme campo original. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| customer_id | VARCHAR | Chave do registro de cliente associado ao pedido; não representa recorrência. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| purchase_date | DATE | Data civil da compra extraída do timestamp original; calendário comercial ativo. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| is_delivered | BOOLEAN | Status final igual a delivered; principal filtro comercial. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |
| is_latest_for_order | BOOLEAN | True para review escolhido pela política de última resposta do pedido. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão order_id + review_id; escopo/denominador conforme definição acima. |

## fact_targets

**Grão:** month + region + scenario_type. **Linhas nesta execução:** 60.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| month | DATE | Em dim_date, nome inglês do mês; nas demais tabelas, primeiro dia do mês analítico. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| region | VARCHAR | Nome da UF, código oficial ou macroregião obtidos na API IBGE. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| baseline_month | DATE | Mesmo mês do ano anterior ao cenário; 2017 no arquivo entregue. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| baseline_gmv_brl | DECIMAL(18,2) | GMV entregue histórico por mês/região usado como entrada Excel; não é uma meta. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| target_growth_pct | DOUBLE | Premissa de crescimento decimal 0.10 = 10%; ilustrativa e não estimada como previsão. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| target_gmv_brl | DECIMAL(18,2) | ROUND(baseline_gmv_brl×(1+target_growth_pct),2). Cenário sintético, não meta real Olist. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| scenario_type | VARCHAR | Identificador do cenário, BASE_GROWTH_10PCT na fonte entregue. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| source_type | VARCHAR | Constante SYNTHETIC_BUSINESS_TARGET; explicita a natureza sintética de planejamento. | [sql/facts/facts.sql](../sql/facts/facts.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |

## mart_customer_experience

**Grão:** order_id entregue. **Linhas nesta execução:** 96478.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| order_id | VARCHAR | Identificador anonimizado do pedido; chave única em fact_orders. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| customer_id | VARCHAR | Chave do registro de cliente associado ao pedido; não representa recorrência. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| purchase_date | DATE | Data civil da compra extraída do timestamp original; calendário comercial ativo. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| state_code | VARCHAR | UF brasileira de duas letras. Em cliente é destino/comprador; em seller é origem do vendedor. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| review_score | INTEGER | Score de 1 a 5. review_score em fact_reviews preserva a observação; latest escolhe última resposta por pedido; average agrega essas respostas no grão declarado. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| is_late | BOOLEAN | Entrega válida em data posterior à prometida; NULL quando não elegível. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| delivery_days | DOUBLE | Dias decorridos compra–entrega, precisão fracionária; apenas intervalos válidos de pedidos entregues. A versão average é média no grão da tabela. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| delay_days | BIGINT | Máximo entre zero e dias civis entrega menos promessa, apenas elegíveis. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| freight_value | DECIMAL(18,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| item_value | DECIMAL(18,2) | Preço do item em BRL; em fact_orders/int_orders soma por pedido. Não inclui frete. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| delivery_group | VARCHAR | Late, On time ou Unknown conforme elegibilidade e atraso. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |
| freight_band | VARCHAR | Faixa de frete por pedido: <10, 10–25, 25–50 ou >=50 BRL; limites superiores exclusivos. | [sql/marts/mart_customer_experience.sql](../sql/marts/mart_customer_experience.sql) | YES | Aplicar no grão order_id entregue; escopo/denominador conforme definição acima. |

## mart_data_quality

**Grão:** run_id atual. **Linhas nesta execução:** 1.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| run_id | VARCHAR | UUID de execução real; relaciona logs, exportações e histórico. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |
| data_quality_score | DOUBLE | Média simples dos cinco scores de dimensão; convenção de monitoramento, não probabilidade. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |
| checks_executed | BIGINT | Quantidade de regras executadas no escopo de execução/dimensão. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |
| checks_failed | BIGINT | Quantidade de regras com ao menos uma ocorrência; não número de registros únicos. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |
| critical_checks_failed | BIGINT | Quantidade de regras CRITICAL com falhas; deve ser zero em execução publicável. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |
| completeness_failure_rate | DOUBLE | Falhas de completude / observações elegíveis das regras, distinto da taxa de células NULL brutas. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |
| raw_null_rate | DOUBLE | Soma de células nulas brutas / total de células; inclui comentários opcionais. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |
| raw_duplicate_rate | DOUBLE | Excesso de linhas brutas totalmente repetidas / total de linhas; diagnóstico dominado por geolocation. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |
| duplicate_key_rate | DOUBLE | Falhas de unicidade / observações testadas pelas regras de chaves; todos os membros de grupos duplicados falham. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |
| referential_integrity_score | DOUBLE | Score de integrity dividido por 100; inclui cobertura auxiliar de tradução além de FKs críticas. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id atual; escopo/denominador conforme definição acima. |

## mart_executive

**Grão:** month. **Linhas nesta execução:** 26.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| month | DATE | Em dim_date, nome inglês do mês; nas demais tabelas, primeiro dia do mês analítico. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| delivered_orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| approved_orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| customers | BIGINT | Clientes distintos por customer_unique_id no escopo entregue; não somar entre meses. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| gmv | DECIMAL(38,2) | Soma dos preços de itens de pedidos entregues no grão da tabela. Não é receita líquida, comissão ou lucro. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| freight | DECIMAL(38,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| items | HUGEINT | Contagem de linhas de itens; somável em partições exclusivas. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| logistics_eligible | BIGINT | Pedidos com is_late não NULL; denominador do SLA. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| late_orders | BIGINT | Contagem de pedidos elegíveis com is_late=true. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| average_review | DOUBLE | Score de 1 a 5. review_score em fact_reviews preserva a observação; latest escolhe última resposta por pedido; average agrega essas respostas no grão declarado. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| average_delivery_days | DOUBLE | Dias decorridos compra–entrega, precisão fracionária; apenas intervalos válidos de pedidos entregues. A versão average é média no grão da tabela. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| comparable_month | BOOLEAN | Mês dentro da janela conservadora de comparações definida em config/settings.toml. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| average_order_value | DOUBLE | GMV entregue dividido pelo número de pedidos entregues, sem frete. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| on_time_rate | DOUBLE | 1 - late_orders / logistics_eligible; NULL sem população. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| mom_growth | DOUBLE | GMV atual / anterior menos 1; comparação mensal ou anual somente com ambos os meses elegíveis. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| yoy_growth | DOUBLE | GMV atual / anterior menos 1; comparação mensal ou anual somente com ambos os meses elegíveis. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |
| rolling_3m_gmv | DOUBLE | Média mensal móvel de GMV em três meses consecutivos elegíveis, não soma acumulada. | [sql/marts/mart_executive.sql](../sql/marts/mart_executive.sql) | YES | Aplicar no grão month; escopo/denominador conforme definição acima. |

## mart_logistics

**Grão:** month + state_code. **Linhas nesta execução:** 556.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| month | DATE | Em dim_date, nome inglês do mês; nas demais tabelas, primeiro dia do mês analítico. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| state_code | VARCHAR | UF brasileira de duas letras. Em cliente é destino/comprador; em seller é origem do vendedor. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| region | VARCHAR | Nome da UF, código oficial ou macroregião obtidos na API IBGE. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| delivered_orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| eligible_orders | BIGINT | Pedidos com is_late não NULL; denominador do SLA. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| late_orders | BIGINT | Contagem de pedidos elegíveis com is_late=true. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| delivery_days_sum | DOUBLE | Soma dos dias válidos ou quantidade de intervalos válidos; componentes para médias ponderadas. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| delivery_days_count | BIGINT | Soma dos dias válidos ou quantidade de intervalos válidos; componentes para médias ponderadas. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| average_delivery_days | DOUBLE | Dias decorridos compra–entrega, precisão fracionária; apenas intervalos válidos de pedidos entregues. A versão average é média no grão da tabela. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| average_delay_late_only | DOUBLE | Média de delay_days apenas nos pedidos elegíveis atrasados. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| freight | DECIMAL(38,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| gmv | DECIMAL(38,2) | Soma dos preços de itens de pedidos entregues no grão da tabela. Não é receita líquida, comissão ou lucro. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| average_approval_hours | DOUBLE | Horas decorridas compra–aprovação em intervalos válidos; average agrega no grão da tabela. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| average_purchase_to_ship_days | DOUBLE | Dias decorridos compra–coleta em intervalos não negativos; average agrega no grão da tabela. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |
| late_rate | DOUBLE | late_orders / pedidos elegíveis; NULL sem população. | [sql/marts/mart_logistics.sql](../sql/marts/mart_logistics.sql) | YES | Aplicar no grão month + state_code; escopo/denominador conforme definição acima. |

## mart_sales

**Grão:** month + category_key + state_code. **Linhas nesta execução:** 11672.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| month | DATE | Em dim_date, nome inglês do mês; nas demais tabelas, primeiro dia do mês analítico. | [sql/marts/mart_sales.sql](../sql/marts/mart_sales.sql) | YES | Aplicar no grão month + category_key + state_code; escopo/denominador conforme definição acima. |
| category_key | VARCHAR | Categoria original em português como chave textual; NULL original mapeado para unknown. | [sql/marts/mart_sales.sql](../sql/marts/mart_sales.sql) | YES | Aplicar no grão month + category_key + state_code; escopo/denominador conforme definição acima. |
| state_code | VARCHAR | UF brasileira de duas letras. Em cliente é destino/comprador; em seller é origem do vendedor. | [sql/marts/mart_sales.sql](../sql/marts/mart_sales.sql) | YES | Aplicar no grão month + category_key + state_code; escopo/denominador conforme definição acima. |
| orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/marts/mart_sales.sql](../sql/marts/mart_sales.sql) | YES | Aplicar no grão month + category_key + state_code; escopo/denominador conforme definição acima. |
| items | BIGINT | Contagem de linhas de itens; somável em partições exclusivas. | [sql/marts/mart_sales.sql](../sql/marts/mart_sales.sql) | YES | Aplicar no grão month + category_key + state_code; escopo/denominador conforme definição acima. |
| gmv | DECIMAL(38,2) | Soma dos preços de itens de pedidos entregues no grão da tabela. Não é receita líquida, comissão ou lucro. | [sql/marts/mart_sales.sql](../sql/marts/mart_sales.sql) | YES | Aplicar no grão month + category_key + state_code; escopo/denominador conforme definição acima. |
| freight | DECIMAL(38,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/marts/mart_sales.sql](../sql/marts/mart_sales.sql) | YES | Aplicar no grão month + category_key + state_code; escopo/denominador conforme definição acima. |

## mart_sellers

**Grão:** seller_id. **Linhas nesta execução:** 2970.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| seller_id | VARCHAR | Identificador anonimizado do seller; desfecho do pedido não prova responsabilidade do seller. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| delivered_orders | BIGINT | Contagem de pedidos no escopo e grão da tabela; delivered restringe status e approved exige timestamp. Orders em marts de vendas/categoria são distintos e não aditivos entre segmentos sobrepostos. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| gmv | DECIMAL(38,2) | Soma dos preços de itens de pedidos entregues no grão da tabela. Não é receita líquida, comissão ou lucro. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| freight | DECIMAL(38,2) | Frete em BRL atribuído aos itens; em fatos de pedido e marts é agregado ao grão declarado. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| logistics_eligible | BIGINT | Pedidos com is_late não NULL; denominador do SLA. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| late_orders | BIGINT | Contagem de pedidos elegíveis com is_late=true. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| average_delivery_days | DOUBLE | Dias decorridos compra–entrega, precisão fracionária; apenas intervalos válidos de pedidos entregues. A versão average é média no grão da tabela. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| reviewed_orders | BIGINT | Quantidade de pedidos com review não nulo; denominador de médias/taxas de satisfação. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| average_review | DOUBLE | Score de 1 a 5. review_score em fact_reviews preserva a observação; latest escolhe última resposta por pedido; average agrega essas respostas no grão declarado. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| multi_seller_orders | BIGINT | Pedidos do seller com mais de um seller, evidenciando limites de atribuição de CX. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| late_rate | DOUBLE | late_orders / pedidos elegíveis; NULL sem população. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| volume_eligible | BOOLEAN | Seller com pelo menos 30 pedidos entregues na janela completa do mart. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| operational_flag | VARCHAR | Investigate se volume/reviews/logística >=30 e atraso >15% ou review <3.5; demais Monitor ou Insufficient volume. Regra de triagem, não causalidade. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |
| gmv_rank | BIGINT | RANK por GMV entre sellers com volume elegível; empates recebem mesmo rank com lacunas. | [sql/marts/mart_sellers.sql](../sql/marts/mart_sellers.sql) | YES | Aplicar no grão seller_id; escopo/denominador conforme definição acima. |

## mart_targets

**Grão:** month + region + scenario_type. **Linhas nesta execução:** 60.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| month | DATE | Em dim_date, nome inglês do mês; nas demais tabelas, primeiro dia do mês analítico. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| region | VARCHAR | Nome da UF, código oficial ou macroregião obtidos na API IBGE. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| baseline_month | DATE | Mesmo mês do ano anterior ao cenário; 2017 no arquivo entregue. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| baseline_gmv_brl | DECIMAL(18,2) | GMV entregue histórico por mês/região usado como entrada Excel; não é uma meta. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| target_growth_pct | DOUBLE | Premissa de crescimento decimal 0.10 = 10%; ilustrativa e não estimada como previsão. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| target_gmv_brl | DECIMAL(18,2) | ROUND(baseline_gmv_brl×(1+target_growth_pct),2). Cenário sintético, não meta real Olist. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| scenario_type | VARCHAR | Identificador do cenário, BASE_GROWTH_10PCT na fonte entregue. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| source_type | VARCHAR | Constante SYNTHETIC_BUSINESS_TARGET; explicita a natureza sintética de planejamento. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| actual_gmv | DECIMAL(38,2) | GMV entregue observado no mês/região do cenário; somente comparação ilustrativa. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| recomputed_baseline_gmv | DECIMAL(38,2) | GMV histórico recalculado do warehouse para validar o baseline da fonte Excel. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| baseline_orders | BIGINT | Número de pedidos entregues no mês/região de baseline, mínimo declarado 30. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| global_observed_days | BIGINT | Dias distintos com ao menos uma compra no conjunto geral durante o mês. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| calendar_days | BIGINT | Quantidade de dias civis esperados no mês (28–31). | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| baseline_coverage_sufficient | BOOLEAN | Cobertura calendário + mínimo regional + reconciliação exata do baseline; false bloqueia atingimento. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| baseline_coverage_reason | VARCHAR | Razão explícita de elegibilidade/rejeição de baseline, sem apagar a linha. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| comparable_month | BOOLEAN | Mês dentro da janela conservadora de comparações definida em config/settings.toml. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |
| attainment_scenario | DOUBLE | actual_gmv / target_gmv_brl, somente se baseline e mês alvo elegíveis. Não mede performance contra meta real. | [sql/marts/mart_targets.sql](../sql/marts/mart_targets.sql) | YES | Aplicar no grão month + region + scenario_type; somente cenário de portfólio. |

## pipeline_runs

**Grão:** run_id. **Linhas nesta execução:** 4.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| run_id | VARCHAR | UUID de execução real; relaciona logs, exportações e histórico. | [src/olist/pipeline.py](../src/olist/pipeline.py) | NO | Aplicar no grão run_id; escopo/denominador conforme definição acima. |
| started_at | TIMESTAMP WITH TIME ZONE | Instante UTC com timezone do início, fim ou execução da regra, conforme coluna. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id; escopo/denominador conforme definição acima. |
| finished_at | TIMESTAMP WITH TIME ZONE | Instante UTC com timezone do início, fim ou execução da regra, conforme coluna. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id; escopo/denominador conforme definição acima. |
| status | VARCHAR | RUNNING, SUCCESS, SUCCESS_WITH_WARNINGS ou FAILED; estado auditado do pipeline. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id; escopo/denominador conforme definição acima. |
| rows_processed | BIGINT | Quantidade de registros brutos processados na execução bem-sucedida. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id; escopo/denominador conforme definição acima. |
| quality_checks | INTEGER | Quantidade de regras executadas no escopo de execução/dimensão. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id; escopo/denominador conforme definição acima. |
| quality_failures | INTEGER | Quantidade de regras com ao menos uma ocorrência; não número de registros únicos. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id; escopo/denominador conforme definição acima. |
| duration_seconds | DOUBLE | Duração medida por perf_counter; no pipeline_runs representa construção antes da exportação. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id; escopo/denominador conforme definição acima. |
| error_message | VARCHAR | Mensagem resumida da falha, sem secrets; NULL para sucesso. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id; escopo/denominador conforme definição acima. |

## quality_history

**Grão:** run_id + dimension. **Linhas nesta execução:** 10.

| column | type | description | source | nullable | business_definition |
|---|---|---|---|---|---|
| run_id | VARCHAR | UUID de execução real; relaciona logs, exportações e histórico. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| dimension | VARCHAR | Dimensão de qualidade: completeness, validity, uniqueness, integrity, consistency ou diagnostic. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| checks_executed | BIGINT | Quantidade de regras executadas no escopo de execução/dimensão. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| records_checked | HUGEINT | Número de linhas elegíveis para a regra; denominador explícito. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| records_failed | HUGEINT | Linhas elegíveis que falharam. Somar entre regras não produz registros únicos. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
| dimension_score | DOUBLE | 100×média de taxas de aprovação das regras elegíveis incluídas na dimensão. | [src/olist/pipeline.py](../src/olist/pipeline.py) | YES | Aplicar no grão run_id + dimension; escopo/denominador conforme definição acima. |
