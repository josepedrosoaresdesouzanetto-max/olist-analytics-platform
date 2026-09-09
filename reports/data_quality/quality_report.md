# Data Quality Report

Run `019e1e980c3f4363b2f5e964fc7478a4`. 9 fontes CSV, 1,550,922 registros brutos.
Grãos: pedido; item/pedido; sequência de pagamento/pedido; review/pedido; cliente de pedido; produto; seller; tradução. Geolocalização contém observações sem chave única declarada.

## Score e denominadores
Score = média simples dos cinco scores de dimensão. Cada dimensão = 100 × média das taxas de aprovação de suas regras elegíveis. Regras sem população não contribuem. Diagnósticos de repetição legítima ficam fora. É uma convenção transparente de monitoramento, não uma probabilidade de o dado estar correto; severidade não altera pesos. Mudanças no catálogo quebram comparabilidade histórica e exigem versionamento.

| dimension | checks_executed | records_checked | records_failed | dimension_score |
| --- | --- | --- | --- | --- |
| completeness | 14 | 1076471 | 622 | 99.8669 |
| consistency | 6 | 587765 | 1685 | 99.7129 |
| integrity | 7 | 672842 | 13 | 99.9943 |
| uniqueness | 8 | 550759 | 0 | 100.0000 |
| validity | 27 | 5127928 | 2 | 99.9999 |

## Evidência das regras com ocorrências
| check_name | dimension | severity | records_checked | records_failed | failure_rate | description |
| --- | --- | --- | --- | --- | --- | --- |
| geolocation_exact_duplicates | diagnostic | LOW | 1000163 | 261831 | 0.2618 | Repeated geolocation observations, no declared PK. Do not classify as broken order grain. |
| reviews_reused_id | diagnostic | LOW | 99224 | 1603 | 0.0162 | ID reuse across orders is legitimate at observed composite grain; not included in DQ score. |
| carrier_before_approval | consistency | MEDIUM | 97644 | 1359 | 0.0139 | Observed timestamp inversion; operational event semantics need source-system investigation. |
| product_category_missing | completeness | MEDIUM | 32951 | 610 | 0.0185 | Unknown category retained as explicit unknown dimension member. |
| financial_reconciliation | consistency | MEDIUM | 98665 | 303 | 0.0031 | Compare sum(payment_value) with sum(price)+sum(freight) per order; discrepancies are observations, not assumed fraud or proven errors. |
| delivery_before_carrier | consistency | MEDIUM | 96475 | 23 | 0.0002 | Observed timestamp inversion; operational event semantics need source-system investigation. |
| category_translation_missing | integrity | LOW | 32341 | 13 | 0.0004 | Missing English translation falls back to original Portuguese label. |
| delivered_timestamp_required | completeness | HIGH | 96478 | 8 | 0.0001 | Delivered status without delivery timestamp is ineligible for delivery SLA metrics. |
| payment_unknown_method | completeness | MEDIUM | 103886 | 3 | 0.0000 | Undefined payment method reduces method-level interpretability. |
| installments_positive | validity | MEDIUM | 103886 | 2 | 0.0000 | Zero installments is unknown; exclude from known-installment averages. |
| orders_missing_payments | completeness | HIGH | 96478 | 1 | 0.0000 | Delivered order has no payment record; retain missing amount as NULL. |

## Impacto e decisão
CRITICAL bloqueia a transação por risco às chaves, joins ou valores essenciais. HIGH indica risco relevante localizado. MEDIUM solicita investigação da semântica/consistência. LOW indica cobertura auxiliar ou diagnóstico sem efeito sobre o grão principal. Nenhum registro é apagado. Falhas estão em `data/quarantine/019e1e980c3f4363b2f5e964fc7478a4/issues.parquet`, com regra e JSON da staging. Número de falhas soma observações por regra, não pessoas ou registros únicos.

Inversões de eventos não comprovam erro físico: confirmação sistêmica pode ser posterior à coleta. Intervalos finais inválidos viram NULL; SLA exige entrega válida. Categoria ausente vira unknown; tradução ausente preserva português. Comentários opcionais vazios aparecem no profiling e não falham completude obrigatória. Causa raiz financeira não é identificável a partir dos CSVs; pagamentos são conciliados por pedido com itens mais frete e tolerância de R$ 0,01, sem multiplicar parcelas.

Geolocalização repetida é mantida, não usada como dimensão diretamente; regiões são obtidas via UF do comprador na API IBGE. Score descreve o snapshot histórico, sem falso alerta de desatualização de produção. O histórico registra execuções reais, não evolução temporal da qualidade operacional da Olist.
