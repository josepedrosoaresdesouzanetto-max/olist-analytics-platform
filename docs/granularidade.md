# Quando um pedido aparece mais de uma vez

Um pedido de dois itens pode ter dois meios de pagamento. Ao cruzar essas tabelas por pedido, cada item aparece duas vezes. A soma passa a medir a combinação de itens e pagamentos.

## Experimento reproduzível

Na raiz do projeto, depois de instalar o pacote com `python -m pip install -e .`, execute `python -m olist.cli demo`. O comando cria uma pasta temporária e executa o pipeline sem rede. A [amostra sintética](../src/olist/sample.py) contém três pedidos, incluindo um cancelado.

| Pedido | Itens | Pagamentos com frete | Soma direta dos itens | Soma por pedido |
|---|---:|---:|---:|---:|
| Entregue A | 100 + 50 | 100 + 65 | 300 | 150 |
| Entregue B | 200 | 220 | 200 | 200 |
| Total entregue | | | **500** | **350** |

Para o GMV, somo o preço dos itens entregues, sem frete. O pagamento de R$ 165 do primeiro pedido inclui R$ 15 de frete. Somá-lo como venda de mercadorias mudaria a definição do indicador.

## Resultado no histórico

Rode `python -m olist.cli verify` após o pipeline completo. A [consulta de comparação](../src/olist/evidence.py) mantém os pedidos sem pagamento com `LEFT JOIN`. Assim, a ausência de um pagamento não exclui uma venda. A consulta também confere os 33 cabeçalhos CSV contra os arquivos M e rejeita uma exportação de outra execução.

| Método | GMV em reais |
|---|---:|
| Junção direta por pedido entre itens e pagamentos | 13.813.963,68 |
| Itens e pagamentos agregados separadamente | 13.221.498,11 |
| Excesso na primeira consulta | **592.465,57** |

A diferença de **4,48%** é relativa ao valor reconciliado. O experimento mede o efeito de uma consulta sobre o histórico público. Nenhuma recuperação financeira foi atribuída ao projeto.

## Decisão de arquitetura

O [modelo intermediário](../sql/intermediate/int_orders.sql) mantém uma linha por pedido e seleciona a avaliação mais recente. Os fatos de itens, pagamentos e avaliações permanecem disponíveis para análises detalhadas. `SUM(DISTINCT price)` descartaria itens diferentes de mesmo preço. Usar uma junção interna também eliminaria pedidos sem pagamento registrado.

O custo é manter agregações intermediárias e processar novamente as fontes a cada carga. A atualização completa simplifica a reconciliação neste volume. Se o tempo de carga ficar incompatível com a janela de atualização, a próxima comparação seria entre recarga completa e reprocessamento dos pedidos que receberam novos eventos, mantendo o mesmo teste de reconciliação.

## Ensaio de escala

`python scripts/benchmark_grain.py` gera três itens e dois pagamentos por pedido em memória. O ensaio usa DuckDB 1.4.4 com uma thread, uma execução de aquecimento e cinco medições por tamanho. A medição inclui o agrupamento, a junção e a soma. A geração das entradas fica de fora. Cada repetição valida a contagem e os dois totais monetários.

| Pedidos sintéticos | Linhas de entrada | Mediana local |
|---:|---:|---:|
| 10.000 | 50.000 | 3,206 ms |
| 100.000 | 500.000 | 15,660 ms |
| 1.000.000 | 5.000.000 | 209,121 ms |

[Resultados, mínimos e máximos](../reports/grain.csv) · [Script](../scripts/benchmark_grain.py) · [Testes de regressão](../tests/integration/test_evidence.py)

Medição local em Windows com Python 3.13.5. A distribuição uniforme favorece a comparação entre tamanhos. Não mede concorrência, leitura dos CSVs, distribuição desigual de pagamentos ou latência do pipeline completo.

Fonte histórica [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). [Atribuição e licença dos dados](../DATA_LICENSE.md).
