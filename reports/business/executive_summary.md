# Executive Summary

Projeto independente de portfólio com o dataset público Olist. Execução `01913ea0a38c4cd18634d6a0f9c11a53`.
Escopo comercial: pedidos com status final `delivered`, pela data da compra. GMV soma preço dos itens, sem frete; não é receita da plataforma nem lucro.

## Key Findings

- 99,441 pedidos observados; 96,478 entregues e GMV entregue de R$ 13,221,498.11.
- Ticket médio de R$ 137.04; pontualidade de 93.23% entre 96,470 pedidos elegíveis. Atraso compara datas civis, incluindo todo o dia prometido.
- Avaliação média de 4.29 nos pedidos pontuais e 2.27 nos atrasados: diferença descritiva de 2.02 pontos, com 89,443 e 6,381 avaliações respectivamente. Associação não demonstra causalidade.
- 533 de 2970 sellers com entrega respondem por pelo menos 80% do GMV. O seller que cruza 80% está incluído.
- 2,801 clientes apresentam mais de uma compra entregue observada, identificados por `customer_unique_id`; isso não mede retenção completa da Olist.

## Business Impact

A diferença de satisfação sugere priorizar investigação logística e comunicação de prazo. Não há dados de margem, CAC ou custo operacional para monetizar impacto. Concentração do GMV indica onde começar avaliações operacionais com maior cobertura comercial.

## Recommendations

| Evidence | Finding | Business interpretation | Recommended action | Expected impact | How to measure success |
|---|---|---|---|---|---|
| Reviews: pontual 4.29; atraso 2.27; n=89443/6381 | Satisfação menor nos atrasados | Investigar cumprimento e comunicação de prazo, com controles por região/categoria | Piloto com alerta antes da promessa e revisão das rotas prioritárias | Hipótese de reduzir atraso e avaliações negativas; magnitude não estimada | Comparar SLA e reviews negativos em grupos comparáveis ou piloto randomizado |
| Região Nordeste: atraso 12.72%, n elegível=9044 | Maior taxa regional observada | Distância, mix e transportadoras podem explicar parte do resultado | Estratificar por rota, categoria e prazo prometido antes de alterar SLAs | Melhor calibração de prazo e previsibilidade | Erro entre prazo prometido e real por rota; controlar composição |
| 533 sellers concentram ao menos 80% do GMV | Exposição comercial concentrada | Revisão operacional desses sellers cobre parcela relevante do negócio | Começar pelos sellers de volume mínimo e sinal Investigate; verificar pedidos multiseller | Reduzir exposição a falhas sem penalizar sellers pequenos | Taxa de atraso, volume e reviews por seller após investigação |
| Exceções detalhadas no relatório de qualidade | Eventos e fontes não conciliam perfeitamente | Métricas precisam explicitar elegibilidade e conflitos | Encaminhar divergências financeiras e eventos invertidos à fonte, preservando evidência | Maior explicabilidade; nenhum ajuste financeiro presumido | Falhas por regra e conciliação por pedido ao longo das execuções |

## Risks

Avaliação é ordinal e opcional. Última resposta por pedido é uma convenção analítica, não a única interpretação possível. Status final observado causa censura nos meses mais recentes. Métricas associadas ao seller não provam responsabilidade individual pelo atraso do pedido.

## Limitations

Período observado: 2016-09-04 a 2018-10-17. Dados históricos e anonimizados, com cobertura amostral de marketplaces. Não há custos completos, devoluções, comissões ou identificação civil. Não se estima lucro, desempenho atual, efeito causal nem retenção total. Comparações temporais usam fevereiro/2017 a julho/2018 como janela conservadora; agosto/2018 e bordas continuam disponíveis, marcados fora das comparações. Não é prova de ausência de censura na janela escolhida.

Metas de Excel são `SYNTHETIC_BUSINESS_TARGET`: baseline mensal regional observado em 2017 × (1 + crescimento assumido de 10%). São cenário retrospectivo de portfólio para 2018, não metas reais nem previsão ex ante. Nenhuma conclusão ou recomendação acima usa atingimento dessas metas.

## Next Steps

Validar semântica dos eventos com o sistema operacional, adicionar custo/transportadora quando disponíveis, aplicar desenho de experimento para testar ações e construir as seis páginas no Power BI Desktop conforme especificação.

## Evidence tables

### Experiência por entrega
| delivery_group | orders | reviewed_orders | average_review | negative_review_rate | review_standard_error |
| --- | --- | --- | --- | --- | --- |
| Late | 6534 | 6381 | 2.2705 | 0.6242 | 0.0197 |
| On time | 89936 | 89443 | 4.2904 | 0.0927 | 0.0038 |
| Unknown | 8 | 8 | 4.5000 | 0.1250 | 0.5000 |

### Regiões
| region | orders | eligible | late_rate | gmv |
| --- | --- | --- | --- | --- |
| Nordeste | 9044 | 9044 | 0.1272 | 1497083.78 |
| Norte | 1796 | 1796 | 0.0857 | 327074.95 |
| Centro-Oeste | 5624 | 5624 | 0.0653 | 846956.70 |
| Sudeste | 66200 | 66193 | 0.0612 | 8648409.57 |
| Sul | 13814 | 13813 | 0.0590 | 1901973.11 |

### Estados por GMV
| state_code | gmv |
| --- | --- |
| SP | 5067633.16 |
| RJ | 1759651.13 |
| MG | 1552481.83 |
| RS | 728897.47 |
| PR | 666063.51 |
| SC | 507012.13 |
| BA | 493584.14 |
| DF | 296498.41 |
| GO | 282836.70 |
| ES | 268643.45 |

### Categorias (mínimo 30 pedidos)
| category_key | orders | items | gmv | freight | average_delivery_days | average_review | reviewed_orders | late_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| beleza_saude | 8647 | 9465 | 1233131.72 | 178957.81 | 12.0752 | 4.2293 | 8601 | 0.0751 |
| relogios_presentes | 5495 | 5859 | 1166176.98 | 98156.14 | 12.8060 | 4.1212 | 5454 | 0.0739 |
| cama_mesa_banho | 9272 | 10953 | 1023434.76 | 201774.50 | 12.9902 | 3.9989 | 9177 | 0.0743 |
| esporte_lazer | 7530 | 8431 | 954852.55 | 163404.36 | 12.2390 | 4.2275 | 7486 | 0.0657 |
| informatica_acessorios | 6530 | 7644 | 888724.61 | 143999.16 | 13.1721 | 4.0811 | 6499 | 0.0639 |
| moveis_decoracao | 6307 | 8160 | 711927.69 | 168402.23 | 13.0745 | 4.0575 | 6260 | 0.0712 |
| utilidades_domesticas | 5743 | 6795 | 615628.69 | 142763.56 | 11.0862 | 4.1930 | 5709 | 0.0536 |
| cool_stuff | 3559 | 3718 | 610204.10 | 81476.79 | 12.3785 | 4.2175 | 3531 | 0.0590 |
| automotivo | 3810 | 4140 | 578966.65 | 90488.10 | 12.3306 | 4.1453 | 3792 | 0.0730 |
| brinquedos | 3804 | 4030 | 471286.48 | 75774.58 | 11.7318 | 4.2377 | 3774 | 0.0639 |

### Sellers por GMV (mínimo 30 pedidos)
| seller_id | delivered_orders | gmv | late_rate | average_review | operational_flag |
| --- | --- | --- | --- | --- | --- |
| 4869f7a5dfa277a7dca6462dcf3b52b2 | 1124 | 226987.93 | 0.1050 | 4.1505 | Monitor |
| 53243585a1d6dc2643021fd1853d8905 | 348 | 217940.44 | 0.0345 | 4.1936 | Monitor |
| 4a3ca9315b744ce9f8e9374361493884 | 1772 | 196882.12 | 0.0971 | 3.8534 | Monitor |
| fa1c13f2614d7b5c4749cbc52fecda94 | 578 | 190917.14 | 0.0917 | 4.3728 | Monitor |
| 7c67e1448b00f6e969d365cea6b010ab | 973 | 186570.05 | 0.0915 | 3.4984 | Investigate |
| 7e93a43ef30c4f03f38b393420bc753a | 319 | 165981.49 | 0.0470 | 4.3648 | Monitor |
| da8622b14eb17ae2831f4ac5b9dab84a | 1311 | 159816.87 | 0.0664 | 4.1808 | Monitor |
| 7a67c85e85bb2ce8582c35f2203ad736 | 1145 | 139658.69 | 0.0524 | 4.2762 | Monitor |
| 1025f0e2d44d7041d6cf58b6550e0bfa | 910 | 138208.56 | 0.0791 | 4.0067 | Monitor |
| 955fee9216a65b617aa5c0531780ce60 | 1261 | 131836.71 | 0.0611 | 4.2011 | Monitor |

### Sellers para investigação (associação no pedido)
| seller_id | delivered_orders | gmv | late_rate | average_review |
| --- | --- | --- | --- | --- |
| 7c67e1448b00f6e969d365cea6b010ab | 973 | 186570.05 | 0.0915 | 3.4984 |
| 712e6ed8aa4aa1fa65dab41fed5737e4 | 77 | 39385.00 | 0.2078 | 3.3947 |
| 2eb70248d66e0e3ef83659f71b244378 | 187 | 38990.72 | 0.1123 | 2.7935 |
| 06a2c3af7b3aee5d69171b0e14f0ee87 | 389 | 36097.98 | 0.1902 | 4.0130 |
| 88460e8ebdecbfecb5f9601833981930 | 246 | 31320.40 | 0.1707 | 3.4327 |
| 710e3548e02bc1d2831dfc4f1b5b14d4 | 131 | 22369.25 | 0.0382 | 3.4308 |
| 8444e55c1f13cd5c179851e5ca5ebd00 | 92 | 21480.96 | 0.0652 | 3.3696 |
| cd68562d3f44870c08922d380acae552 | 122 | 18119.70 | 0.1557 | 4.0165 |
| abe42c5d03695b4257b5c6cbf4e6784e | 49 | 17000.00 | 0.1633 | 3.9583 |
| 6039e27294dc75811c0d8a39069f52c0 | 63 | 13500.80 | 0.1746 | 3.7302 |

### Associações descritivas
| association | paired_orders | pearson_r |
| --- | --- | --- |
| freight vs review | 95832 | -0.0896 |
| delivery days vs review | 95824 | -0.3340 |
| delay days vs review | 95824 | -0.2632 |

### Evolução temporal
| month | orders | gmv | mom_growth | yoy_growth | comparable_month |
| --- | --- | --- | --- | --- | --- |
| 2016-09-01 | 4 | 134.97 | n/a | n/a | False |
| 2016-10-01 | 324 | 40325.11 | n/a | n/a | False |
| 2016-11-01 | 0 | 0.00 | n/a | n/a | False |
| 2016-12-01 | 1 | 10.90 | n/a | n/a | False |
| 2017-01-01 | 800 | 111798.36 | n/a | n/a | False |
| 2017-02-01 | 1780 | 234223.40 | n/a | n/a | True |
| 2017-03-01 | 2682 | 359198.85 | 0.5336 | n/a | True |
| 2017-04-01 | 2404 | 340669.68 | -0.0516 | n/a | True |
| 2017-05-01 | 3700 | 489338.25 | 0.4364 | n/a | True |
| 2017-06-01 | 3245 | 421923.37 | -0.1378 | n/a | True |
| 2017-07-01 | 4026 | 481604.52 | 0.1415 | n/a | True |
| 2017-08-01 | 4331 | 554699.70 | 0.1518 | n/a | True |
| 2017-09-01 | 4285 | 607399.67 | 0.0950 | n/a | True |
| 2017-10-01 | 4631 | 648247.65 | 0.0673 | n/a | True |
| 2017-11-01 | 7544 | 987765.37 | 0.5237 | n/a | True |
| 2017-12-01 | 5673 | 726033.19 | -0.2650 | n/a | True |
| 2018-01-01 | 7269 | 924645.00 | 0.2736 | n/a | True |
| 2018-02-01 | 6728 | 826437.13 | -0.1062 | 2.5284 | True |
| 2018-03-01 | 7211 | 953356.25 | 0.1536 | 1.6541 | True |
| 2018-04-01 | 6939 | 973534.09 | 0.0212 | 1.8577 | True |
| 2018-05-01 | 6873 | 977544.69 | 0.0041 | 0.9977 | True |
| 2018-06-01 | 6167 | 856077.86 | -0.1243 | 1.0290 | True |
| 2018-07-01 | 6292 | 867953.46 | 0.0139 | 0.8022 | True |
| 2018-08-01 | 6512 | 838576.64 | n/a | n/a | False |
| 2018-09-01 | 16 | 0.00 | n/a | n/a | False |
| 2018-10-01 | 4 | 0.00 | n/a | n/a | False |

Fonte: [Olist/Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce); [API IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/estados). SQL reproduzível em `sql/analytics/` e `sql/marts/`. Valores calculados por DuckDB; controles independentes em `reports/data_quality/reconciliation.json`.
