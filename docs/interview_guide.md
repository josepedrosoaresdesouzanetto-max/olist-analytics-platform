# Guia de entrevista técnica

Respostas descrevem a implementação real e seus limites. Números detalhados são verificáveis nos relatórios executados.

## 1. Por que DuckDB?

O dataset cabe em um ambiente local e exige agregações, joins, janelas e exportação colunar. DuckDB oferece essas operações, DECIMAL e transações sem manter servidor. Não estou afirmando que substitui uma plataforma distribuída para qualquer escala.

## 2. Como evitou double counting?

Agreguei itens e pagamentos separadamente a uma linha por pedido e selecionei uma resposta por pedido antes do join de int_orders. As tabelas de detalhe continuam separadas. Reconciliei os totais contra leitura CSV com Decimal e entre marts, incluindo fixture com dois itens e dois pagamentos.

## 3. Qual é o grão de fact_orders?

Uma linha por order_id, incluindo pedidos sem itens ou pagamento. Esse grão suporta volume operacional e componentes de KPIs sem multiplicação. Unicidade é gate crítico e teste automatizado.

## 4. Qual a diferença entre customer_id e customer_unique_id?

customer_id identifica o registro de cliente ligado ao pedido, enquanto customer_unique_id permite observar compras repetidas do mesmo cliente anonimizado. Recorrência usa a segunda chave, mas o dataset não comprova todo o histórico de relacionamento.

## 5. Como escolheu a chave de reviews?

Examinei contagens e duplicidades. review_id isolado se repete, mas (order_id, review_id) é único no arquivo recebido. Usei essa chave composta e mantive todas as respostas; a última por pedido alimenta CX.

## 6. Como validou integridade referencial?

As regras contam chaves filhas nulas ou ausentes na tabela pai. Cobrem pedidos→clientes, itens→pedidos/produtos/sellers e pagamentos/reviews→pedidos. Orfandade nessas relações é crítica porque um join poderia perder fatos.

## 7. Como definiu atraso?

Em pedidos entregues com intervalo compra–entrega válido e promessa presente, comparo a data civil da entrega com a prometida. Entrega às 23:59 no mesmo dia continua pontual. Datas ausentes não entram no denominador e não são tratadas como on time.

## 8. O que é GMV aqui?

Soma dos preços dos itens de pedidos cujo status final é delivered, pela data da compra. Exclui frete e não representa receita da plataforma, comissão ou lucro. Pagamentos ficam em métrica separada.

## 9. Como calcula ticket médio?

Divido GMV entregue pelo número de pedidos entregues no mesmo escopo, sem frete. Em análises de categoria/seller, o denominador é o número distinto de pedidos contendo os itens selecionados; a parcela monetária continua restrita aos itens do segmento.

## 10. Por que não somar pagamentos e multiplicar parcelas?

payment_value já é o valor do registro de pagamento; payment_installments é uma condição do instrumento. Multiplicar pelo número de parcelas inflaria o total. Vários registros de pagamento no mesmo pedido são somados uma vez cada.

## 11. Por que as divergências financeiras mudaram após usar DECIMAL?

A exploração inicial usava ponto flutuante, que pode representar uma diferença de um centavo como ligeiramente maior que 0,01. A regra final usa DECIMAL(18,2), compara pagamentos versus itens mais frete e considera divergência somente acima de um centavo. O resultado executado é 303 pedidos pareados sinalizados.

## 12. Como reage a schema drift?

Antes de transformar, comparo cabeçalhos e ordem das colunas, detecto arquivo vazio e tento converter campos não vazios ao tipo contratado. Coluna extra/ausente ou cast inválido gera mensagem específica e falha; não faço ignore_errors no leitor CSV.

## 13. Por que não apagar dados ruins?

Uma anomalia pode refletir semântica legítima, latência de registro ou falta de contexto. Copio os registros para quarentena com regra, severidade e JSON. A camada analítica preserva fatos e usa elegibilidade/NULL quando a métrica exige um intervalo válido.

## 14. Toda inversão temporal é impossível?

Não. Por exemplo, confirmação de aprovação no sistema pode ser posterior à coleta registrada. Verifico pares de eventos existentes e classifico a inversão como inconsistência a investigar, sem afirmar causa. Cancelados sem entrega não falham por simplesmente não ter o evento.

## 15. Como construiu o score de qualidade?

Calculo aprovação por regra com seu denominador; tiro a média dentro de cada uma das cinco dimensões e depois a média das dimensões. Diagnósticos e regras sem população não entram. É uma convenção transparente de monitoramento, não uma probabilidade nem substituto para gates críticos.

## 16. Como a API agrega valor?

Uma única coleta da API de UFs do IBGE fornece códigos, nomes e macroregiões para validação e segmentação regional. Isso permite análises logísticas regionais e baselines do Excel sem inferir município por texto de cidade.

## 17. Como trata falhas da API?

Há timeouts, duas tentativas adicionais controladas para falhas transitórias, validação do JSON e cache de 30 dias. Cache vencido validado pode ser usado após erro com log explícito; sem cache utilizável a carga falha. Não existem milhares de chamadas por pedido.

## 18. O que representa a fonte Excel?

Uma entrada corporativa sintética: GMV mensal regional entregue de 2017 como baseline para o mesmo mês de 2018. O crescimento de 10% é premissa ilustrativa do cenário. source_type e metadata afirmam que não são metas reais da Olist.

## 19. Como valida cobertura do baseline?

Exijo mês dentro dos limites observados, compra registrada em todos os dias no conjunto geral, no mínimo 30 entregas regionais e reconciliação exata do GMV-base. Janeiro/2017 tem apenas 27 dias observados e é excluído do atingimento, embora seus valores continuem visíveis. Esse critério é conservador e não prova falha nos dias sem compra.

## 20. Por que escolheu 10% de crescimento?

Não foi estimado como previsão. É uma hipótese explícita de planejamento para tornar a transformação e análise de cenário verificáveis. Mudá-la altera somente metas e atingimento do cenário; nenhuma recomendação real deve depender desse valor.

## 21. Por que geolocation não entra diretamente no modelo estrela?

O arquivo tem múltiplas observações por prefixo e duplicatas exatas. Unir isso aos clientes por ZIP poderia multiplicar linhas e trazer atribuições ambíguas. Mantive profiling e evidência, mas usei UF e macroregião para o modelo governado.

## 22. Como garantiu idempotência?

As tabelas analíticas são reconstruídas com CREATE OR REPLACE dentro de uma transação; os fatos não recebem append por execução. Apenas histórico de runs e qualidade acumula. Testes executam duas vezes e confirmam grão, totais e nova identificação de run.

## 23. O que acontece se uma regra crítica falhar?

As evidências de qualidade são salvas para investigação e a transação analítica sofre rollback. O último snapshot válido permanece apontado em latest.json e o run recebe FAILED com log. Há teste de corrupção deliberada de fixture que confirma a preservação dos fatos anteriores.

## 24. Por que exportar Parquet e CSV?

Parquet mantém tipos e comprime bem evidência e fatos; CSV oferece importação simples para Power BI e inspeção humana. Ambos pertencem a um mesmo run_id. Não misturo arquivos de runs diferentes em um refresh.

## 25. Como escolheu as dependências?

DuckDB processa dados, requests consome REST e openpyxl lê Excel. TOML, JSON, csv, Decimal e logging vêm da biblioteca padrão. Pandas e matplotlib são ferramentas de desenvolvimento/EDA; não carregam a geolocalização inteira para a transformação de produção.

## 26. Como o calendário trata bordas?

A dimensão cobre anos completos de todos os eventos observados. Métricas de crescimento usam janela conservadora a partir de fevereiro/2017 até julho/2018; janeiro tem cobertura insuficiente e o fim da série é censurado. A dimensão existir não implica cobertura analítica do mês.

## 27. Pode afirmar sazonalidade?

Posso mostrar concentração mensal e comparações dos meses observados, mas a janela curta e o crescimento da amostra não sustentam uma sazonalidade estável ou causal. Não transformo um pico de novembro automaticamente em efeito comprovado de campanha.

## 28. Como interpretou atraso versus review?

Usei uma resposta por pedido e comparei grupos com denominadores explícitos, além de correlações descritivas. Mix de produtos, região e seleção de respondentes podem confundir a associação. Uma ação operacional precisaria de piloto ou desenho causal para medir efeito.

## 29. Como compara sellers de forma justa?

Exijo mínimo de volume e, para CX/SLA, quantidade suficiente de avaliações/entregas elegíveis. Agrego itens ao grão pedido-seller antes de anexar o resultado do pedido. Pedidos multiseller são expostos como limitação; os rankings são triagem, não julgamento causal.

## 30. Como funciona a coorte?

Identifico o primeiro mês de compra entregue observado pelo customer_unique_id e marco presença por cliente-mês. A matriz cria zeros apenas em células observáveis, deixando futuro fora. Chamo isso recompra observada na amostra e não retenção total ou churn.

## 31. Como trata outliers?

Uso limite superior Q3 + 1,5×IQR para valor, frete e prazo como diagnóstico. Não removo outliers automaticamente: pedidos altos ou entregas longas podem ser eventos reais importantes para o negócio. A média é interpretada com essa limitação.

## 32. Por que não criou relações entre fatos no Power BI?

As tabelas têm grãos diferentes. Uso dimensões compartilhadas com filtro único; quando uma seleção de produto precisa afetar CX de pedido, transfiro IDs distintos com TREATAS. Isso explicita a semântica e evita bidirecionalidade ambígua.

## 33. As medidas DAX foram executadas?

Não neste ambiente, pois Power BI Desktop não estava disponível. As medidas foram escritas contra schemas reais, com instruções de validação e controle de resultados. A entrega não inclui um PBIX inventado e declara a validação nativa pendente.

## 34. O que roda no CI sem dataset?

Lint e testes de fontes, schema, transforms, chaves, valores financeiros, falhas críticas e idempotência com fixture sintética pequena. Testes do dataset completo rodam localmente após o pipeline e são explicitamente pulados no CI sem CSVs.

## 35. Como reconciliou métricas de forma independente?

Python csv e Decimal calculam pedidos, clientes, itens, valores, frete, pagamentos e reviews diretamente dos brutos. Comparo esses controles com o warehouse e ainda comparo GMV entre marts. Usar o mesmo SQL dos fatos como único teste não seria independente.

## 36. Quais limitações impedem calcular lucro?

Não há custos completos, margens, comissões, CAC, taxas ou devoluções suficientemente detalhadas. GMV e frete não bastam. Qualquer lucro ou impacto monetizado seria inventado, por isso não é calculado.

## 37. Como protege credenciais e licença?

Não existem credenciais embutidas. Git ignora .env, dados brutos, bancos e ambientes virtuais; a autenticação GitHub usa acesso já autorizado. Código original usa MIT, enquanto dados e derivados preservam atribuição e condições CC BY-NC-SA 4.0 da Olist.

## 38. O que faria em uma evolução real?

Confirmaria semântica dos eventos e cobertura com os donos dos sistemas, adicionaria custos e transportadora quando disponíveis e só então desenharia novos KPIs. Para maior escala, avaliaria ingestão incremental, contratos versionados e orquestração; não adicionaria infraestrutura apenas para aparência.
