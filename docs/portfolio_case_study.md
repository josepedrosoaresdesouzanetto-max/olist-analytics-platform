# Olist Analytics Platform — case independente de portfólio

## Problema
Arquivos operacionais de e-commerce têm granularidades diferentes, eventos opcionais e divergências financeiras e de qualidade. Joins sem controle de granularidade podem inflar métricas comerciais e comprometer decisões.

## Minha atuação
Implementação independente de portfólio envolvendo Analytics Engineering, análise de dados, Data Quality e preparação de BI. Não representa vínculo empregatício nem prestação de serviços para a Olist.

## Solução e arquitetura
Ingestão Python e validação estrita de schemas → raw imutável → staging tipada no DuckDB → 72 regras de qualidade → fatos dimensionais → marts → métricas reconciliadas e pacote de importação Power BI. O IBGE acrescenta macroregiões; o Excel representa uma entrada corporativa de planejamento, com cenário sintético documentado e baseado no histórico.

## Principais desafios
Evitar multiplicação de linhas entre itens, pagamentos e reviews; distinguir as identidades de cliente; selecionar uma avaliação por pedido; interpretar ausências legítimas; excluir baselines históricos parciais do atingimento de cenário, preservando os registros originais.

## O que foi construído
Scripts reutilizáveis, camadas SQL, reconciliação independente com Decimal, quarentena, rollback transacional, atualização idempotente, observabilidade de execuções, testes e CI, dicionários, registro de decisões, especificação de seis páginas de BI, DAX, tema e consultas de importação tipadas.

## Tecnologias
Python, SQL, DuckDB, API REST, Excel, CSV, Parquet, pytest, GitHub Actions, modelagem dimensional, Power Query e DAX. A visualização no Power BI Desktop está especificada para montagem local; a entrega não contém PBIX nativo.

## Resultados e insights de negócio
Os dados processados contêm 99.441 pedidos e R$ 13.221.498,11 de GMV de itens entregues. Entre as entregas elegíveis, 93,23% chegaram no prazo segundo a regra de data civil. Entregas atrasadas apresentam avaliações menores; a associação não comprova causalidade. Números, denominadores e recomendações estão no [relatório executivo](../reports/business/executive_summary.md).

## Aprendizados
Definir granularidade e denominadores é essencial para indicadores confiáveis. Anomalias exigem interpretação documentada; aritmética decimal exata muda a contagem de divergências financeiras; um score médio alto não dispensa a investigação de exceções críticas. Cenários de planejamento precisam de cobertura validada e identificação explícita. O crescimento de 10% é uma premissa de portfólio, sem representar metas reais da Olist.
