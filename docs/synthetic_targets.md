# Metas sintéticas: metodologia e cobertura

**source_type = SYNTHETIC_BUSINESS_TARGET; real_olist_target = false.**

A planilha representa uma entrada corporativa auxiliar de Excel. Não contém metas reais da Olist e não é usada como evidência de desempenho real.

## Baseline e premissa

Para cada macroregião do comprador e mês civil de 2017, somar o preço dos itens dos pedidos cujo status final observado é delivered. A competência é o mês da compra; a UF do cliente é associada à macroregião oficial do IBGE. Frete não entra no GMV-base. O mês alvo é o mesmo mês civil de 2018.

`target_gmv_brl = ROUND(baseline_gmv_brl × (1 + target_growth_pct), 2)`.

**Crescimento de 10% é uma premissa ilustrativa editável de cenário.** Não foi estimado estatisticamente, não é compromisso corporativo, meta da Olist ou previsão. `scenario_type = BASE_GROWTH_10PCT`. A fórmula fica visível na coluna F e a premissa de crescimento na E. Alterações da premissa devem manter identificação coerente do cenário.

A comparação é retrospectiva, porque o status final de entrega foi observado depois das compras. Não apresentar esse cenário como um backtest de previsão ex ante.

## Validação antes do atingimento

Cada execução recalcula a cobertura em `analysis_month_coverage` e `mart_targets`:

1. O mês de baseline precisa iniciar depois ou na primeira compra observada e terminar antes ou na última compra observada.
2. Deve existir ao menos uma compra em **cada dia civil no conjunto geral**, sem exigir compra diária em toda região. Esse critério conservador não distingue ausência de dados de um dia genuinamente sem vendas; sinaliza insuficiência de evidência de cobertura completa, não corrupção comprovada.
3. A região deve ter pelo menos **30 pedidos entregues** no mês. É uma proteção explícita de volume, coerente com o piso de comparação de sellers, não garantia de precisão estatística.
4. O baseline Excel deve reconciliar exatamente com o GMV regional recalculado.
5. O mês alvo deve estar na janela conservadora de comparação: fevereiro/2017 a julho/2018, limitada aos meses de 2018 existentes na planilha.

Se uma condição falhar, baseline e meta permanecem visíveis; `attainment_scenario` é NULL e o motivo é exposto. Janeiro/2017 tem compras registradas em **27 de 31 dias**, excluindo os cinco cenários regionais de janeiro/2018. Norte também tem somente **17 entregas** no baseline de janeiro. Os outros **55 baselines** atendem aos critérios declarados, sem provar completude de todos os marketplaces. Agosto–dezembro/2018 também ficam fora do atingimento pelo corte do período alvo.

A aba `scenario_metadata` documenta método, finalidade, premissa, `real_olist_target=false`, piso de volume e as 60 verificações históricas. O SQL revalida a cobertura a cada execução; a planilha é o snapshot revisado da fonte auxiliar.

## Lineage e atualização

Pedidos + itens + clientes Olist + UFs IBGE → `scripts/target_baseline.py` → `target_baseline.json` → inputs/fórmulas Excel → `read_targets()` → `ext_targets` → `fact_targets` → `mart_targets` com cobertura validada → painel isolado de cenário no Power BI.

Após o download, `python scripts/target_baseline.py` recalcula os inputs históricos. A planilha versionada é a entrada corporativa; o pipeline a lê e nunca a reescreve. Para mudar premissas, editar no Excel, recalcular/salvar, executar o pipeline e conferir validações. Nunca substituir vendas reais por números simulados. Nenhuma recomendação do relatório depende do atingimento sintético.
