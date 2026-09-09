# Checkpoint de progresso

Checkpoint solicitado pelo usuário em 2026-09-09. Preservar este projeto e continuar a partir dele; não reiniciar nem descartar alterações válidas.

## Localização e GitHub

Diretório do projeto: `outputs/olist-analytics-platform` no workspace da tarefa. Branch `main`.
Repositório público criado: https://github.com/josepedrosoaresdesouzanetto-max/olist-analytics-platform . Remote `origin` configurado. A publicação dos commits ainda está pendente neste checkpoint.

## Concluído

- Download oficial dos nove CSVs Olist, sem necessidade de autenticação, com manifesto SHA-256 e raw imutável.
- Pipeline Python modular, SQL staging/intermediate/dimensions/facts/marts/analytics, DuckDB e exportações versionadas CSV/Parquet.
- 72 regras de qualidade com denominadores, severidades, score transparente, quarentena completa, logging e histórico de execução.
- Seis dimensões, seis fatos, sete marts e análises de coorte, Pareto, segmentos, outliers e associações de satisfação.
- REST IBGE com 27 UFs, timeout/retries/cache/fallback validado.
- Excel revisado conforme aprovação do usuário: baseline mensal regional de 2017, premissa explícita de crescimento de 10%, fórmulas para 2018, source_type SYNTHETIC_BUSINESS_TARGET e aba scenario_metadata com real_olist_target=false.
- Cobertura dos baselines: janeiro/2017 observado em 27 de 31 dias, cinco baselines regionais retidos mas excluídos do atingimento. Norte nesse mês tem 17 pedidos entregues. Demais 55 baselines passam os critérios definidos.
- Power BI: importações M tipadas, 15 relacionamentos de filtro único, DAX, tema JSON, especificação de seis páginas e guia de montagem. Não foi criado PBIX.
- Documentação de arquitetura, ETL, lineage, qualidade, 37 KPIs, dicionário de 34 tabelas finais, ADRs, case de portfólio, currículo e 38 perguntas de entrevista respondidas.
- Notebook de exploração executado de ponta a ponta, 10 células de código, com saídas reais.
- Figuras analíticas Python PNG/SVG geradas e inspecionadas visualmente.
- Configuração de pytest, lint, Makefile, pyproject e GitHub Actions.

## Validado

- Duas execuções completas bem-sucedidas do dataset real até este ponto, com 1.550.922 linhas brutas por execução.
- Última execução completa validada antes deste checkpoint: `019e1e980c3f4363b2f5e964fc7478a4`, SUCCESS_WITH_WARNINGS, 72 checks, 11 com ocorrências, zero regra crítica com falhas.
- Última suíte completa: **32 testes aprovados em 8,21 s**. Existem ajustes posteriores de validação de precisão numérica e posicionamento da geração dos relatórios ainda a retestar; não declarar esses ajustes cobertos pela execução anterior.
- Dez reconciliações independentes com Python csv/Decimal: pedidos, clientes, clientes distintos, itens, valor dos itens, GMV entregue, frete, pagamentos e reviews.
- Fixtures exercitaram idempotência, rollback após falha crítica, relações, domínios, schema drift, tipos e limite de dia na entrega.
- Lint passou antes dos últimos ajustes. Notebook e figuras foram executados e verificados.

## Resultados reais calculados

- 99.441 pedidos; 96.478 entregues; 112.650 itens; 103.886 registros de pagamento; 99.224 reviews.
- GMV entregue sem frete: R$ 13.221.498,11; ticket médio: R$ 137,04.
- Pontualidade: 93,2269% entre 96.470 entregas elegíveis; 6.534 atrasadas.
- Review médio: aproximadamente 4,29 nos pontuais e 2,27 nos atrasados; associação não causal.
- 533 de 2.970 sellers com entregas cobrem pelo menos 80% do GMV.
- 303 divergências financeiras acima de R$ 0,01 usando DECIMAL; não usar a contagem exploratória em ponto flutuante.
- Principais ocorrências: 610 produtos sem categoria, 1.359 coletas anteriores à aprovação, 23 entregas anteriores à coleta, 8 entregues sem timestamp de entrega, 1 entregue sem pagamento, 261.831 repetições de geolocalização (diagnóstico, não quebra de chave de pedido).

## Decisões importantes a preservar

Não unir itens, pagamentos e reviews diretamente para somar valores. customer_unique_id identifica recorrência observada; review usa chave composta. GMV é preço de itens entregues, sem frete, e não lucro/receita da plataforma. Nenhum outlier ou registro inconsistente foi apagado silenciosamente. Datas civis definem atraso; NULL é inelegível. A janela comparável passou a fevereiro/2017–julho/2018 por cobertura inicial insuficiente e censura no fim. Metas são apenas cenário de portfólio e não fundamentam conclusões reais. Os campos de baseline/crescimento/cenário aprovados pelo usuário devem permanecer.

## Pendente

1. Concluir testes de regressão dos últimos ajustes de precisão numérica, cache API e exclusão de baseline parcial; executar novamente lint e pytest.
2. Reexecutar o pipeline completo final e reconciliações. Atualizar documentação gerada e remover eventual texto antigo que ainda mencione janeiro/2017 como início comparável.
3. Escrever o README principal com arquitetura, resultados reais, screenshot da figura Python, execução e limites da entrega Power BI.
4. Auditar coerência entre código, dados, KPIs, DAX/M, documentação e relatórios; validar links e ausência de secrets/arquivos grandes no Git.
5. Commit final, topics, push para o repositório público, acompanhar e corrigir GitHub Actions, confirmar acesso público.
6. Criar pacote de código se útil e entregar resumo com link, branch, commits, último SHA, testes/CI, dados excluídos do Git e limitação externa do Power BI Desktop.

## Próxima etapa

Retomar os testes e a auditoria final, aproveitando integralmente o código já existente. O ambiente Python de execução desta sessão está em `work/venv`; no clone usar `python -m venv .venv` e `python -m pip install -e ".[dev]"`. Scripts de construção temporários estão em work, mas o pipeline de produção está completo em src/olist e sql. Não executar novamente os builders temporários antigos que poderiam sobrescrever as revisões aprovadas de metas e cobertura.

## Atualização após retomada — 09/09/2026

As seções anteriores registram o checkpoint histórico salvo no commit `176b8b9`. As pendências técnicas locais foram concluídas:

- Regressões de precisão numérica, fallback de API e cobertura de baseline implementadas. **36 testes aprovados em 10,02 segundos**, Ruff aprovado e `pip check` sem incompatibilidades.
- Pipeline completo reexecutado: `504f66ac26ec459e8d5fd1a5448f0d81`, 1.550.922 registros, 21,67 segundos, zero falha crítica. KPIs mantidos e dez reconciliações independentes aprovadas.
- README principal e documentação de arquitetura, negócio, qualidade e cenário finalizados em português. Janela comparável fevereiro/2017–julho/2018 documentada.
- Auditoria automatizada aprovada em 132 verificações: dados, exports, contratos Power Query, relacionamentos, referências DAX, metas, notebook, testes, links e higiene Git. Evidência e limites em [auditoria final](final_audit.md).
- Preparação Power BI revisada; ranking DAX alinhado ao SQL. Validação nativa de M/DAX e construção do PBIX exigem Power BI Desktop, indisponível neste ambiente.

Publicação concluída no repositório público autorizado, branch `main`. A execução [34407724789 do GitHub Actions](https://github.com/josepedrosoaresdesouzanetto-max/olist-analytics-platform/actions/runs/34407724789), correspondente ao commit `4a8a7dc`, passou em Python 3.11 e 3.13: **23 testes aprovados e 13 pulados em cada ambiente**, mais lint aprovado. Os 13 testes dependentes do warehouse real passaram localmente como parte da suíte de 36. O acesso público retornou HTTP 200 sem autenticação.

O case de portfólio e o guia de montagem Power BI foram traduzidos para português, mantendo nomes técnicos, fórmulas e resultados. O encerramento inclui um commit documental e verificação do CI desse último estado. Todos os arquivos válidos permanecem salvos no workspace; arquivos brutos e banco permanecem locais e fora do Git.

**Pendência externa:** abrir Power BI Desktop, seguir o guia, executar M/DAX, reconciliar cartões/filtros e salvar o PBIX. Não há outra pendência técnica conhecida após a auditoria. A próxima etapa de uso do portfólio é essa montagem nativa ou a apresentação dos artefatos já disponíveis; não reiniciar nem reconstruir o projeto.
