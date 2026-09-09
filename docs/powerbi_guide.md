# Montagem do relatório no Power BI Desktop

O ambiente não tinha Power BI Desktop em execução ou na instalação padrão. Por isso, o PBIX nativo não foi produzido nem testado. O repositório fornece dados processados reais e instruções completas de implementação; a sintaxe Power BI passou por revisão estática, sem execução nativa.

1. Execute o pipeline e abra `data/processed/latest.json`. Ele aponta para uma única pasta de execução bem-sucedida. Importe somente essa versão dos dados.
2. Crie um relatório em branco. Em **Transformar dados → Gerenciar parâmetros → Novo parâmetro**, crie `pDataFolder`, tipo Texto, com o caminho absoluto da pasta da execução, incluindo a barra final. Os arquivos de código não dependem do caminho da máquina original.
3. Para cada tabela necessária, abra **Nova fonte → Consulta nula → Editor avançado**, cole `powerbi/queries/<table>.pq` e renomeie a consulta com o nome da tabela. O código M aplica os tipos exatos e leitura numérica en-US; a apresentação pode usar pt-BR. Os CSVs usam UTF-8 e tratamento padrão de aspas.
4. Carregue as seis dimensões, fatos e tabelas de marts/análises/qualidade necessárias à especificação visual. `data_quality_issues` é exportada somente em Parquet e contém evidência detalhada para inspeção local no DuckDB. Desabilite a carga apenas de consultas intermediárias que não devam integrar o modelo.
5. Desative Data/hora automática e detecção automática de relacionamentos. Crie exatamente os 15 relacionamentos de `powerbi/relationships.json`, todos um-para-muitos e unidirecionais. Não crie relações fato-fato ou cenário-realizado.
6. Marque `dim_date` como tabela de datas usando a coluna `date`. Ordene month por month_number; year_month tem ordem cronológica no formato YYYY-MM. Oculte IDs e colunas técnicas e prefira medidas explícitas às agregações implícitas.
7. Adicione individualmente as medidas de `powerbi/dax_measures.md`: moeda BRL com duas casas, percentuais com uma ou duas, dias com uma e contagens inteiras. Cada definição deve ser inserida como uma medida separada.
8. Importe o tema JSON e construa as seis páginas de `powerbi/dashboard_specification.md`. Configure as interações dos filtros, especialmente nos painéis desconectados de cenário e snapshots. Título do painel: **Cenário de portfólio — não são metas reais da Olist**.
9. Reconcilie os cartões sem filtros com o JSON de métricas; teste filtros de estado/data/categoria/seller e os casos de borda documentados. Salve o PBIX após essas verificações. Publicação opcional no Power BI Service depende de conta/licença própria e está fora da montagem local.
10. Para atualizar, reexecute o pipeline, aponte pDataFolder para o novo snapshot bem-sucedido e atualize todas as tabelas juntas. Atualização de CSV local no Service exige gateway ou armazenamento configurado; uma pasta local não fica automaticamente acessível na nuvem.

Referências: [fontes de dados Microsoft](https://learn.microsoft.com/en-us/power-bi/connect-data/desktop-data-sources), [relacionamentos](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-relationships-understand), [TREATAS](https://learn.microsoft.com/en-us/dax/treatas-function-dax).
