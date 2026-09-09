# Dicionário de KPIs

Regras globais: BRL nominais históricos, sem inflação; compra em relógio local sem timezone inferido. Divisões usam NULL/BLANK quando denominador zero. Grãos de métricas distintas não devem ser somados em dimensões sobrepostas. Metas sintéticas não fundamentam nenhuma conclusão real.

## GMV entregue

| Campo | Definição |
|---|---|
| Nome | GMV entregue |
| Descrição | Escala comercial observada, calculado a partir de fact_order_items. |
| Objetivo | Escala comercial observada |
| Fórmula | `SUM(item_value)` |
| Tabela de origem | fact_order_items |
| Granularidade | item |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | BRL sem frete; não receita líquida |

## Pedidos totais

| Campo | Definição |
|---|---|
| Nome | Pedidos totais |
| Descrição | Volume operacional, calculado a partir de fact_orders. |
| Objetivo | Volume operacional |
| Fórmula | `COUNT(*)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | todos os status |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não é pedidos entregues |

## Pedidos entregues

| Campo | Definição |
|---|---|
| Nome | Pedidos entregues |
| Descrição | Volume comercial elegível, calculado a partir de fact_orders. |
| Objetivo | Volume comercial elegível |
| Fórmula | `COUNT(*)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Status final, sujeito a censura |

## Pedidos aprovados

| Campo | Definição |
|---|---|
| Nome | Pedidos aprovados |
| Descrição | Aprovação observada, calculado a partir de fact_orders. |
| Objetivo | Aprovação observada |
| Fórmula | `COUNT_IF(is_approved)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | timestamp aprovação presente |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não usar status literal approved |

## Clientes

| Campo | Definição |
|---|---|
| Nome | Clientes |
| Descrição | Alcance observado, calculado a partir de fact_orders. |
| Objetivo | Alcance observado |
| Fórmula | `COUNT(DISTINCT customer_unique_id)` |
| Tabela de origem | fact_orders |
| Granularidade | cliente observado |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não aditivo no tempo |

## Ticket médio

| Campo | Definição |
|---|---|
| Nome | Ticket médio |
| Descrição | Valor médio comercial, calculado a partir de fact_orders. |
| Objetivo | Valor médio comercial |
| Fórmula | `SUM(item_value)/COUNT(pedidos entregues)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Exclui frete |

## Itens por pedido

| Campo | Definição |
|---|---|
| Nome | Itens por pedido |
| Descrição | Composição de carrinho, calculado a partir de fact_orders. |
| Objetivo | Composição de carrinho |
| Fórmula | `SUM(item_count)/COUNT(pedidos entregues)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Um item por linha; sem quantity extra |

## Crescimento MoM

| Campo | Definição |
|---|---|
| Nome | Crescimento MoM |
| Descrição | Evolução comparável, calculado a partir de mart_executive. |
| Objetivo | Evolução comparável |
| Fórmula | `GMV/GMV mês anterior - 1` |
| Tabela de origem | mart_executive |
| Granularidade | mês |
| Filtros | ambos meses comparáveis |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | NULL sem base >0 ou bordas |

## Crescimento YoY

| Campo | Definição |
|---|---|
| Nome | Crescimento YoY |
| Descrição | Comparação sazonal, calculado a partir de mart_executive. |
| Objetivo | Comparação sazonal |
| Fórmula | `GMV/GMV mesmo mês ano anterior - 1` |
| Tabela de origem | mart_executive |
| Granularidade | mês |
| Filtros | fev–jul/2018 versus 2017 |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Poucos pares; não generalizar tendência |

## GMV por categoria

| Campo | Definição |
|---|---|
| Nome | GMV por categoria |
| Descrição | Mix comercial, calculado a partir de mart_sales. |
| Objetivo | Mix comercial |
| Fórmula | `SUM(item_value) por category_key` |
| Tabela de origem | mart_sales |
| Granularidade | mês/categoria/UF |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não chamar lucro; pedidos sobrepõem categorias |

## GMV por estado

| Campo | Definição |
|---|---|
| Nome | GMV por estado |
| Descrição | Distribuição de demanda, calculado a partir de mart_sales. |
| Objetivo | Distribuição de demanda |
| Fórmula | `SUM(item_value) por buyer state` |
| Tabela de origem | mart_sales |
| Granularidade | mês/categoria/UF |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Estado do comprador, não seller |

## GMV por seller

| Campo | Definição |
|---|---|
| Nome | GMV por seller |
| Descrição | Concentração comercial, calculado a partir de mart_sellers. |
| Objetivo | Concentração comercial |
| Fórmula | `SUM(item_value) por seller` |
| Tabela de origem | mart_sellers |
| Granularidade | seller |
| Filtros | entregues |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Parte de item, não total de pedido multiseller |

## Prazo médio de entrega

| Campo | Definição |
|---|---|
| Nome | Prazo médio de entrega |
| Descrição | Eficiência logística, calculado a partir de fact_orders. |
| Objetivo | Eficiência logística |
| Fórmula | `AVG(delivery_days)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | entregue e intervalo válido |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Dias fracionários; sensível a outliers |

## Tempo médio de aprovação

| Campo | Definição |
|---|---|
| Nome | Tempo médio de aprovação |
| Descrição | Latência de aprovação, calculado a partir de fact_orders. |
| Objetivo | Latência de aprovação |
| Fórmula | `AVG(approval_hours)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | dois eventos presentes e ordem válida |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Horas; todos status |

## Compra até envio

| Campo | Definição |
|---|---|
| Nome | Compra até envio |
| Descrição | Tempo até coleta, calculado a partir de fact_orders. |
| Objetivo | Tempo até coleta |
| Fórmula | `AVG(purchase_to_ship_days)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | intervalo válido |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Dias fracionários; não substitui SLA |

## Pontualidade

| Campo | Definição |
|---|---|
| Nome | Pontualidade |
| Descrição | Cumprimento da promessa, calculado a partir de fact_orders. |
| Objetivo | Cumprimento da promessa |
| Fórmula | `1 - late_orders/COUNT(is_late)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | entregue com datas válidas |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Comparação por data civil, NULL excluído |

## Taxa de atraso

| Campo | Definição |
|---|---|
| Nome | Taxa de atraso |
| Descrição | Risco logístico, calculado a partir de fact_orders. |
| Objetivo | Risco logístico |
| Fórmula | `late_orders/COUNT(is_late)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | mesma população da pontualidade |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não atribui culpa a seller |

## Atraso médio

| Campo | Definição |
|---|---|
| Nome | Atraso médio |
| Descrição | Magnitude do descumprimento, calculado a partir de fact_orders. |
| Objetivo | Magnitude do descumprimento |
| Fórmula | `AVG(delay_days)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | is_late=true |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Somente atrasados, não diluir com zeros |

## Frete médio

| Campo | Definição |
|---|---|
| Nome | Frete médio |
| Descrição | Encargo logístico ao pedido, calculado a partir de fact_orders. |
| Objetivo | Encargo logístico ao pedido |
| Fórmula | `SUM(freight_value)/COUNT(pedidos)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não é custo operacional real |

## Frete / GMV

| Campo | Definição |
|---|---|
| Nome | Frete / GMV |
| Descrição | Peso relativo do frete, calculado a partir de fact_orders. |
| Objetivo | Peso relativo do frete |
| Fórmula | `SUM(freight_value)/SUM(item_value)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Razão das somas, não média das razões |

## Review médio

| Campo | Definição |
|---|---|
| Nome | Review médio |
| Descrição | Satisfação reportada, calculado a partir de fact_orders. |
| Objetivo | Satisfação reportada |
| Fórmula | `AVG(latest_review_score)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | is_delivered e review presente |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Score ordinal; seleção de respondentes |

## Distribuição de reviews

| Campo | Definição |
|---|---|
| Nome | Distribuição de reviews |
| Descrição | Dispersão de satisfação, calculado a partir de fact_orders. |
| Objetivo | Dispersão de satisfação |
| Fórmula | `COUNT(*) por latest_review_score` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | entregue e score presente |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Uma resposta por pedido |

## Reviews negativos

| Campo | Definição |
|---|---|
| Nome | Reviews negativos |
| Descrição | Sinal de insatisfação, calculado a partir de fact_orders. |
| Objetivo | Sinal de insatisfação |
| Fórmula | `COUNT(score<=2)/COUNT(score)` |
| Tabela de origem | fact_orders |
| Granularidade | pedido |
| Filtros | entregue e score válido |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Missing não equivale a neutro |

## Atraso versus review

| Campo | Definição |
|---|---|
| Nome | Atraso versus review |
| Descrição | Associação logística/CX, calculado a partir de analysis_cx_groups. |
| Objetivo | Associação logística/CX |
| Fórmula | `Média por is_late e correlação` |
| Tabela de origem | analysis_cx_groups |
| Granularidade | pedido |
| Filtros | entregue e pares completos |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não causalidade |

## Clientes recorrentes

| Campo | Definição |
|---|---|
| Nome | Clientes recorrentes |
| Descrição | Compra repetida observada, calculado a partir de analysis_customer_segments. |
| Objetivo | Compra repetida observada |
| Fórmula | `COUNT(clientes com orders>1)` |
| Tabela de origem | analysis_customer_segments |
| Granularidade | customer_unique_id |
| Filtros | compras entregues |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Histórico amostral; não retenção total |

## Retenção observada de coorte

| Campo | Definição |
|---|---|
| Nome | Retenção observada de coorte |
| Descrição | Recompra na amostra, calculado a partir de analysis_cohorts. |
| Objetivo | Recompra na amostra |
| Fórmula | `active_customers/cohort_size` |
| Tabela de origem | analysis_cohorts |
| Granularidade | cohort/age |
| Filtros | células observáveis e comparáveis |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Censura e histórico anterior desconhecido |

## Valor médio de pagamento

| Campo | Definição |
|---|---|
| Nome | Valor médio de pagamento |
| Descrição | Tamanho do instrumento, calculado a partir de fact_payments. |
| Objetivo | Tamanho do instrumento |
| Fórmula | `SUM(payment_value)/COUNT(*)` |
| Tabela de origem | fact_payments |
| Granularidade | sequência de pagamento |
| Filtros | todos os status |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não ticket de pedido |

## Mix de métodos

| Campo | Definição |
|---|---|
| Nome | Mix de métodos |
| Descrição | Participação por método, calculado a partir de analysis_payment_methods. |
| Objetivo | Participação por método |
| Fórmula | `SUM(payment_value)/SUM(total payment_value)` |
| Tabela de origem | analysis_payment_methods |
| Granularidade | método |
| Filtros | todos os status |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Métodos por pedido podem ser múltiplos |

## Parcelamento médio

| Campo | Definição |
|---|---|
| Nome | Parcelamento médio |
| Descrição | Condição do pagamento, calculado a partir de fact_payments. |
| Objetivo | Condição do pagamento |
| Fórmula | `AVG(payment_installments)` |
| Tabela de origem | fact_payments |
| Granularidade | pagamento |
| Filtros | parcelas >=1 |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Separar credit_card dos demais métodos |

## Sellers ativos

| Campo | Definição |
|---|---|
| Nome | Sellers ativos |
| Descrição | Base com vendas entregues, calculado a partir de fact_order_items. |
| Objetivo | Base com vendas entregues |
| Fórmula | `COUNT(DISTINCT seller_id)` |
| Tabela de origem | fact_order_items |
| Granularidade | seller |
| Filtros | is_delivered |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Ativo significa entrega observada na seleção |

## Pedidos por seller

| Campo | Definição |
|---|---|
| Nome | Pedidos por seller |
| Descrição | Volume operacional associado, calculado a partir de fact_order_sellers. |
| Objetivo | Volume operacional associado |
| Fórmula | `COUNT(*)` |
| Tabela de origem | fact_order_sellers |
| Granularidade | pedido/seller |
| Filtros | entregue |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não somar entre sellers para pedidos globais |

## SLA por seller

| Campo | Definição |
|---|---|
| Nome | SLA por seller |
| Descrição | Sinal operacional associado, calculado a partir de fact_order_sellers. |
| Objetivo | Sinal operacional associado |
| Fórmula | `COUNT(late)/COUNT(is_late)` |
| Tabela de origem | fact_order_sellers |
| Granularidade | pedido/seller |
| Filtros | mínimo 30 elegíveis para comparar |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Resultado no pedido, multiseller confunde atribuição |

## Pareto de GMV

| Campo | Definição |
|---|---|
| Nome | Pareto de GMV |
| Descrição | Concentração, calculado a partir de analysis_pareto. |
| Objetivo | Concentração |
| Fórmula | `SUM OVER(GMV)/SUM(GMV)` |
| Tabela de origem | analysis_pareto |
| Granularidade | seller ordenado |
| Filtros | entregues |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Incluir seller que cruza 80% |

## Data Quality Score

| Campo | Definição |
|---|---|
| Nome | Data Quality Score |
| Descrição | Monitorar contratos, calculado a partir de mart_data_quality. |
| Objetivo | Monitorar contratos |
| Fórmula | `Média dos cinco scores dimensionais` |
| Tabela de origem | mart_data_quality |
| Granularidade | execução |
| Filtros | regras incluídas com denominador >0 |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Convenção não probabilística, severidade à parte |

## Taxa NULL bruta

| Campo | Definição |
|---|---|
| Nome | Taxa NULL bruta |
| Descrição | Cobertura de células, calculado a partir de mart_data_quality. |
| Objetivo | Cobertura de células |
| Fórmula | `null_cells/total_cells` |
| Tabela de origem | mart_data_quality |
| Granularidade | célula bruta |
| Filtros | todas fontes CSV |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Inclui textos opcionais |

## Taxa de chaves duplicadas

| Campo | Definição |
|---|---|
| Nome | Taxa de chaves duplicadas |
| Descrição | Integridade do grão, calculado a partir de mart_data_quality. |
| Objetivo | Integridade do grão |
| Fórmula | `falhas unicidade/linhas verificadas` |
| Tabela de origem | mart_data_quality |
| Granularidade | observação de regra |
| Filtros | chaves declaradas |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | Não é repetição legítima de geolocation |

## Atingimento de cenário de portfólio

| Campo | Definição |
|---|---|
| Nome | Atingimento de cenário de portfólio |
| Descrição | Demonstrar comparação de planejamento, calculado a partir de mart_targets. |
| Objetivo | Demonstrar comparação de planejamento |
| Fórmula | `SUM(actual_gmv)/SUM(target_gmv_brl)` |
| Tabela de origem | mart_targets |
| Granularidade | mês/região/cenário |
| Filtros | um cenário e baseline+alvo elegíveis |
| Regras | Agregar no grão definido antes de dividir; preservar ausência e período. |
| Limitações | SYNTHETIC_BUSINESS_TARGET; não meta real Olist |
