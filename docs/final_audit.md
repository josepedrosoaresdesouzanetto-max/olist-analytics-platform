# Auditoria final

Auditoria local em 09/09/2026, após retomada do checkpoint, sem reconstruir componentes concluídos.

## Execução e evidências

| Controle | Resultado |
|---|---|
| Pipeline completo | `504f66ac26ec459e8d5fd1a5448f0d81`, `SUCCESS_WITH_WARNINGS`, 21,67 segundos |
| Registros brutos | 1.550.922, dos nove CSVs, preservados com SHA-256 |
| Qualidade | 72 regras; 11 com ocorrências; zero falha crítica |
| Suíte completa local | 36 testes aprovados em 10,02 segundos; zero falha |
| Lint e dependências | Ruff aprovado; `pip check` sem dependências incompatíveis |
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

O workflow versionado executa lint e fixtures em Python 3.11 e 3.13. A [execução 34407724789](https://github.com/josepedrosoaresdesouzanetto-max/olist-analytics-platform/actions/runs/34407724789), do commit `4a8a7dc`, terminou com sucesso nos dois ambientes: **23 testes aprovados e 13 pulados por ambiente**, além de lint aprovado. Os 13 testes dependentes do warehouse real passaram localmente. O repositório está público e seu acesso sem autenticação retornou HTTP 200. Execuções de commits posteriores ficam registradas no [GitHub Actions](https://github.com/josepedrosoaresdesouzanetto-max/olist-analytics-platform/actions/workflows/tests.yml).

A preparação Power BI foi auditada quanto a contratos e referências. **A execução nativa de M/DAX e a montagem do PBIX permanecem pendentes exclusivamente da disponibilidade de Power BI Desktop.** A figura publicada foi calculada com Python. O [guia Power BI](powerbi_guide.md) documenta importação, relacionamentos, medidas, páginas e verificações finais no Desktop.

## Reprodução

Após executar o pipeline e a suíte, rode `python scripts/audit_project.py`. A auditoria completa requer os dados locais, exportações e notebook; não é substituída pelo CI de fixtures. Os tempos registrados são observações desta máquina e desta execução, não benchmarks comparáveis entre ambientes.
