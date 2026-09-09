"""Evidence-backed Markdown handoff and machine-readable metrics (no fabricated findings)."""

import json
from pathlib import Path


def query_rows(connection, sql: str) -> list[dict]:
    result = connection.execute(sql)
    columns = [d[0] for d in result.description]
    return [dict(zip(columns, row)) for row in result.fetchall()]


def markdown_table(rows: list[dict]) -> str:
    if not rows:
        return "Sem registros no escopo."
    columns = list(rows[0])

    def cell(value):
        if value is None:
            return "n/a"
        if isinstance(value, float):
            return f"{value:.4f}"
        return str(value).replace("|", "/").replace("\n", " ")

    return (
        "| "
        + " | ".join(columns)
        + " |\n| "
        + " | ".join(["---"] * len(columns))
        + " |\n"
        + "\n".join("| " + " | ".join(cell(r[c]) for c in columns) + " |" for r in rows)
    )


def report(c, root: Path, profiles: list[dict], run_id: str) -> None:
    k = query_rows(
        c,
        """SELECT count(*) AS orders_all_statuses,count(*) FILTER(WHERE is_delivered) AS delivered_orders,
      count(*) FILTER(WHERE is_approved) AS orders_with_approval_timestamp,
      count(DISTINCT customer_unique_id) FILTER(WHERE is_delivered) AS delivered_customers,
      sum(item_value) FILTER(WHERE is_delivered) AS gmv_delivered_brl,
      sum(item_value) FILTER(WHERE is_delivered)/count(*) FILTER(WHERE is_delivered) AS average_order_value_brl,
      sum(item_count) AS items_all_statuses,
      sum(freight_value) FILTER(WHERE is_delivered) AS delivered_freight_brl,
      avg(latest_review_score) FILTER(WHERE is_delivered) AS average_latest_review_delivered,
      count(is_late) AS logistics_eligible_orders,count(*) FILTER(WHERE is_late) AS late_orders,
      1-count(*) FILTER(WHERE is_late)::DOUBLE/nullif(count(is_late),0) AS on_time_rate,
      avg(delivery_days) AS average_delivery_days,
      avg(delay_days) FILTER(WHERE is_late) AS average_delay_late_only,
      avg(approval_hours) AS average_approval_hours,
      avg(purchase_to_ship_days) AS average_purchase_to_ship_days,
      min(purchase_date) AS first_purchase,max(purchase_date) AS last_purchase
      FROM fact_orders""",
    )[0]
    k.update(query_rows(c, "SELECT * EXCLUDE(run_id) FROM mart_data_quality")[0])
    k["run_id"] = run_id
    k["raw_rows"] = sum(p["rows"] for p in profiles)
    k["observed_repeat_customers"] = c.execute(
        "SELECT count(*) FROM analysis_customer_segments WHERE orders>1"
    ).fetchone()[0]
    k["sellers_to_80pct"] = c.execute(
        "SELECT min(seller_position) FROM analysis_pareto WHERE cumulative_gmv_share>=0.8"
    ).fetchone()[0]
    k["active_sellers"] = c.execute("SELECT count(*) FROM mart_sellers").fetchone()[0]
    folder = root / "reports/business"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "metrics.json").write_text(
        json.dumps(k, default=str, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    groups = query_rows(c, "SELECT * FROM analysis_cx_groups ORDER BY delivery_group")
    regions = query_rows(
        c,
        """SELECT g.region,count(*) AS orders,count(is_late) AS eligible,
      count(*) FILTER(WHERE is_late)::DOUBLE/count(is_late) AS late_rate,
      sum(item_value) AS gmv FROM fact_orders JOIN dim_geography g USING(state_code)
      WHERE is_delivered GROUP BY 1 ORDER BY late_rate DESC""",
    )
    states = query_rows(
        c, "SELECT state_code,sum(gmv) AS gmv FROM mart_sales GROUP BY 1 ORDER BY 2 DESC LIMIT 10"
    )
    categories = query_rows(c, "SELECT * FROM analysis_category_experience ORDER BY gmv DESC LIMIT 10")
    sellers = query_rows(
        c,
        "SELECT seller_id,delivered_orders,gmv,late_rate,average_review,operational_flag FROM mart_sellers WHERE volume_eligible ORDER BY gmv DESC LIMIT 10",
    )
    risk_sellers = query_rows(
        c,
        "SELECT seller_id,delivered_orders,gmv,late_rate,average_review FROM mart_sellers WHERE operational_flag='Investigate' ORDER BY gmv DESC LIMIT 10",
    )
    associations = query_rows(c, "SELECT * FROM analysis_cx_associations")
    monthly = query_rows(
        c, "SELECT month,orders,gmv,mom_growth,yoy_growth,comparable_month FROM mart_executive ORDER BY month"
    )
    failed = query_rows(
        c,
        "SELECT check_name,dimension,severity,records_checked,records_failed,failure_rate,description FROM data_quality_results WHERE records_failed>0 ORDER BY records_failed DESC",
    )
    score = query_rows(c, "SELECT * EXCLUDE(run_id) FROM data_quality_summary ORDER BY dimension")
    late = next(r for r in groups if r["delivery_group"] == "Late")
    ontime = next(r for r in groups if r["delivery_group"] == "On time")
    gap = ontime["average_review"] - late["average_review"]
    findings = f"""# Executive Summary

Projeto independente de portfólio com o dataset público Olist. Execução `{run_id}`.
Escopo comercial: pedidos com status final `delivered`, pela data da compra. GMV soma preço dos itens, sem frete; não é receita da plataforma nem lucro.

## Key Findings

- {k["orders_all_statuses"]:,} pedidos observados; {k["delivered_orders"]:,} entregues e GMV entregue de R$ {float(k["gmv_delivered_brl"]):,.2f}.
- Ticket médio de R$ {k["average_order_value_brl"]:,.2f}; pontualidade de {k["on_time_rate"]:.2%} entre {k["logistics_eligible_orders"]:,} pedidos elegíveis. Atraso compara datas civis, incluindo todo o dia prometido.
- Avaliação média de {ontime["average_review"]:.2f} nos pedidos pontuais e {late["average_review"]:.2f} nos atrasados: diferença descritiva de {gap:.2f} pontos, com {ontime["reviewed_orders"]:,} e {late["reviewed_orders"]:,} avaliações respectivamente. Associação não demonstra causalidade.
- {k["sellers_to_80pct"]} de {k["active_sellers"]} sellers com entrega respondem por pelo menos 80% do GMV. O seller que cruza 80% está incluído.
- {k["observed_repeat_customers"]:,} clientes apresentam mais de uma compra entregue observada, identificados por `customer_unique_id`; isso não mede retenção completa da Olist.

## Business Impact

A diferença de satisfação sugere priorizar investigação logística e comunicação de prazo. Não há dados de margem, CAC ou custo operacional para monetizar impacto. Concentração do GMV indica onde começar avaliações operacionais com maior cobertura comercial.

## Recommendations

| Evidence | Finding | Business interpretation | Recommended action | Expected impact | How to measure success |
|---|---|---|---|---|---|
| Reviews: pontual {ontime["average_review"]:.2f}; atraso {late["average_review"]:.2f}; n={ontime["reviewed_orders"]}/{late["reviewed_orders"]} | Satisfação menor nos atrasados | Investigar cumprimento e comunicação de prazo, com controles por região/categoria | Piloto com alerta antes da promessa e revisão das rotas prioritárias | Hipótese de reduzir atraso e avaliações negativas; magnitude não estimada | Comparar SLA e reviews negativos em grupos comparáveis ou piloto randomizado |
| Região {regions[0]["region"]}: atraso {regions[0]["late_rate"]:.2%}, n elegível={regions[0]["eligible"]} | Maior taxa regional observada | Distância, mix e transportadoras podem explicar parte do resultado | Estratificar por rota, categoria e prazo prometido antes de alterar SLAs | Melhor calibração de prazo e previsibilidade | Erro entre prazo prometido e real por rota; controlar composição |
| {k["sellers_to_80pct"]} sellers concentram ao menos 80% do GMV | Exposição comercial concentrada | Revisão operacional desses sellers cobre parcela relevante do negócio | Começar pelos sellers de volume mínimo e sinal Investigate; verificar pedidos multiseller | Reduzir exposição a falhas sem penalizar sellers pequenos | Taxa de atraso, volume e reviews por seller após investigação |
| Exceções detalhadas no relatório de qualidade | Eventos e fontes não conciliam perfeitamente | Métricas precisam explicitar elegibilidade e conflitos | Encaminhar divergências financeiras e eventos invertidos à fonte, preservando evidência | Maior explicabilidade; nenhum ajuste financeiro presumido | Falhas por regra e conciliação por pedido ao longo das execuções |

## Risks

Avaliação é ordinal e opcional. Última resposta por pedido é uma convenção analítica, não a única interpretação possível. Status final observado causa censura nos meses mais recentes. Métricas associadas ao seller não provam responsabilidade individual pelo atraso do pedido.

## Limitations

Período observado: {k["first_purchase"]} a {k["last_purchase"]}. Dados históricos e anonimizados, com cobertura amostral de marketplaces. Não há custos completos, devoluções, comissões ou identificação civil. Não se estima lucro, desempenho atual, efeito causal nem retenção total. Comparações temporais usam fevereiro/2017 a julho/2018 como janela conservadora; agosto/2018 e bordas continuam disponíveis, marcados fora das comparações. Não é prova de ausência de censura na janela escolhida.

Metas de Excel são `SYNTHETIC_BUSINESS_TARGET`: baseline mensal regional observado em 2017 × (1 + crescimento assumido de 10%). São cenário retrospectivo de portfólio para 2018, não metas reais nem previsão ex ante. Nenhuma conclusão ou recomendação acima usa atingimento dessas metas.

## Next Steps

Validar semântica dos eventos com o sistema operacional, adicionar custo/transportadora quando disponíveis, aplicar desenho de experimento para testar ações e construir as seis páginas no Power BI Desktop conforme especificação.

## Evidence tables

### Experiência por entrega
{markdown_table(groups)}

### Regiões
{markdown_table(regions)}

### Estados por GMV
{markdown_table(states)}

### Categorias (mínimo 30 pedidos)
{markdown_table(categories)}

### Sellers por GMV (mínimo 30 pedidos)
{markdown_table(sellers)}

### Sellers para investigação (associação no pedido)
{markdown_table(risk_sellers)}

### Associações descritivas
{markdown_table(associations)}

### Evolução temporal
{markdown_table(monthly)}

Fonte: [Olist/Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce); [API IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/estados). SQL reproduzível em `sql/analytics/` e `sql/marts/`. Valores calculados por DuckDB; controles independentes em `reports/data_quality/reconciliation.json`.
"""
    (folder / "executive_summary.md").write_text(findings, encoding="utf-8")
    (root / "reports/data_quality/quality_report.md").write_text(
        f"""# Data Quality Report

Run `{run_id}`. {len(profiles)} fontes CSV, {k["raw_rows"]:,} registros brutos.
Grãos: pedido; item/pedido; sequência de pagamento/pedido; review/pedido; cliente de pedido; produto; seller; tradução. Geolocalização contém observações sem chave única declarada.

## Score e denominadores
Score = média simples dos cinco scores de dimensão. Cada dimensão = 100 × média das taxas de aprovação de suas regras elegíveis. Regras sem população não contribuem. Diagnósticos de repetição legítima ficam fora. É uma convenção transparente de monitoramento, não uma probabilidade de o dado estar correto; severidade não altera pesos. Mudanças no catálogo quebram comparabilidade histórica e exigem versionamento.

{markdown_table(score)}

## Evidência das regras com ocorrências
{markdown_table(failed)}

## Impacto e decisão
CRITICAL bloqueia a transação por risco às chaves, joins ou valores essenciais. HIGH indica risco relevante localizado. MEDIUM solicita investigação da semântica/consistência. LOW indica cobertura auxiliar ou diagnóstico sem efeito sobre o grão principal. Nenhum registro é apagado. Falhas estão em `data/quarantine/{run_id}/issues.parquet`, com regra e JSON da staging. Número de falhas soma observações por regra, não pessoas ou registros únicos.

Inversões de eventos não comprovam erro físico: confirmação sistêmica pode ser posterior à coleta. Intervalos finais inválidos viram NULL; SLA exige entrega válida. Categoria ausente vira unknown; tradução ausente preserva português. Comentários opcionais vazios aparecem no profiling e não falham completude obrigatória. Causa raiz financeira não é identificável a partir dos CSVs; pagamentos são conciliados por pedido com itens mais frete e tolerância de R$ 0,01, sem multiplicar parcelas.

Geolocalização repetida é mantida, não usada como dimensão diretamente; regiões são obtidas via UF do comprador na API IBGE. Score descreve o snapshot histórico, sem falso alerta de desatualização de produção. O histórico registra execuções reais, não evolução temporal da qualidade operacional da Olist.
""",
        encoding="utf-8",
    )
    profile_rows = [
        {k: p[k] for k in ["table", "rows", "column_count", "size_bytes", "exact_duplicates"]}
        for p in profiles
    ]
    (root / "reports/profiling/summary.md").write_text(
        "# Raw profiling\n\n"
        + markdown_table(profile_rows)
        + "\n\nPerfis de tipo, NULL por coluna e encoding em raw_profile.json (gerado localmente). SHA-256 em data/source_manifest.json.\n",
        encoding="utf-8",
    )
