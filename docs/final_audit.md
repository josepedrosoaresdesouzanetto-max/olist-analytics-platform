# Auditoria final

Execução local em 24/12/2026, com Python 3.13.5, DuckDB 1.4.4 e os nove CSVs do manifesto.

## Execução e evidências

| Controle | Resultado |
|---|---|
| Pipeline completo | `01913ea0a38c4cd18634d6a0f9c11a53`, `SUCCESS_WITH_WARNINGS`, 20,03 segundos |
| Registros brutos | 1.550.922, dos nove CSVs, preservados com SHA-256 |
| Qualidade | 72 regras; 11 com ocorrências; zero falha crítica |
| Suíte completa local | 40 testes aprovados, sem falhas ou testes omitidos |
| Análise de código | Ruff aprovado em src, scripts e tests |
| Reconciliação | Dez controles independentes CSV/Decimal aprovados |
| Auditoria automatizada | 132 verificações aprovadas; zero falha |
| Notebook | Dez células de código executadas, sem erro |

Evidências: [última execução](../reports/last_run.json), [testes JUnit](../reports/tests.xml), [auditoria detalhada](../reports/final_audit.json), [reconciliações](../reports/data_quality/reconciliation.json).

## Escopo verificado

O auditor confere schemas e contagens dos 34 conjuntos finais exportados, 33 mapeamentos Power Query, 15 relacionamentos com unicidade e integridade referencial, referências estáticas de colunas DAX, quarentena, ponteiro da última execução bem-sucedida, GMV entre marts, metas e baselines, notebook, testes, links locais e arquivos versionados. O código reproduzível está em [audit_project.py](../scripts/audit_project.py).

Os testes de integração exercitam pedidos com múltiplos itens e pagamentos, seleção de review, idempotência, limite civil da data prometida e rollback. Os totais financeiros são reconciliados com leitura independente dos CSVs e aritmética decimal; pagamentos e itens são agregados antes dos joins. A concordância dos marts com o fato de pedidos complementa esses controles contra double counting.

Os 60 cenários Excel preservam os campos aprovados, fórmulas e a identificação `SYNTHETIC_BUSINESS_TARGET`. A premissa de 10% é ilustrativa e `real_olist_target=false`. Os cinco baselines regionais de janeiro/2017 ficam inelegíveis por cobertura diária conservadora insuficiente; nenhum gera atingimento. As demais restrições de janela comparável continuam aplicadas aos meses alvo. Nenhum KPI histórico ou conclusão de negócio depende das metas sintéticas.

## Exceções preservadas

As ocorrências reais continuam rastreáveis, com denominadores e severidades. Incluem 303 divergências financeiras superiores a um centavo, 610 produtos sem categoria, 1.359 coletas anteriores à aprovação, 23 entregas anteriores à coleta e oito pedidos entregues sem timestamp de entrega. As 261.831 repetições de geolocalização são diagnóstico da fonte, sem join multiplicador por prefixo postal. Não houve exclusão silenciosa de evidências.

O score 99,9148/100 é uma média documentada de aprovação de regras, não uma garantia de exatidão dos dados. Consulte o [relatório de qualidade](../reports/data_quality/quality_report.md).

## Publicação e limites

O `.gitignore` exclui CSVs brutos, banco DuckDB, exports volumosos, quarentena, logs, ambientes e credenciais. A inspeção automatizada dos arquivos versionados não encontrou tokens nos padrões verificados nem arquivos acima de 10 MB. Isso descreve o alcance da inspeção, sem prometer detecção universal de secrets.

O [workflow](../.github/workflows/tests.yml) testa a demonstração sem rede, a reconciliação em duas escalas pequenas e a suíte com dados sintéticos no Python 3.11 e 3.13. Os testes do conjunto completo dependem do banco local. Veja o [histórico do CI](https://github.com/josepedrosoaresdesouzanetto-max/olist-analytics-platform/actions/workflows/tests.yml).

A verificação de M e DAX é estática. O [guia Power BI](powerbi_guide.md) cobre a montagem e a validação no Desktop. A [comparação de granularidade](granularidade.md) documenta o cálculo do erro e os limites do ensaio de escala.
