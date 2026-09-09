# Contrato operacional de qualidade

O catálogo executável está em [quality_checks.json](../config/quality_checks.json). Cada regra define tabela, colunas, dimensão, severidade, população elegível, condição de falha, interpretação e inclusão no score. O [relatório calculado](../reports/data_quality/quality_report.md) traz contagens e taxas reais; a evidência por registro é gerada em data/quarantine.

## Distinções necessárias

- Linhas totalmente repetidas são diferentes de chaves de negócio duplicadas. review_id pode se repetir entre pedidos; a chave observada é composta. Geolocalização não possui chave única declarada.
- Comentários opcionais ausentes aparecem no profiling, sem falhar a completude obrigatória.
- Ordenação temporal é verificada apenas quando ambos os eventos existem. Coleta anterior à aprovação registrada exige investigação da semântica da fonte, sem pressupor impossibilidade física.
- Conciliação financeira compara pagamentos agregados com itens mais frete, usando decimal exato e tolerância de R$ 0,01. Nunca multiplica pagamentos por parcelas.
- Categorias ausentes mantêm membro unknown e traduções ausentes preservam o português. Não há exclusão silenciosa de produto ou pedido.
- Quarentena mantém cópia do registro staging com source_row e JSON. Uma linha pode falhar em mais de uma regra; contagens de problemas não representam registros únicos.

## Score e severidade

Completude, validade, unicidade, integridade e consistência têm pesos iguais. Cada dimensão calcula a média de `1 - records_failed / records_checked` nas regras elegíveis incluídas, multiplicada por 100. O score geral é a média das cinco dimensões. Diagnósticos e regras sem população ficam de fora. Essa ponderação é uma convenção declarada de monitoramento, não uma estimativa estatística de qualidade. Mostrar sempre exceções e severidades ao lado do score e versionar mudanças no catálogo.

CRITICAL bloqueia a transação por risco a chave, grão, referência ou valor essencial. HIGH indica ausência localizada com impacto relevante. MEDIUM indica anomalia a investigar com exclusões analíticas explícitas. LOW representa cobertura auxiliar ou diagnóstico de granularidade. A severidade não altera pesos do score.

`raw_null_rate` = células nulas / todas as células, incluindo texto opcional. `raw_duplicate_rate` = excesso de linhas idênticas / total de linhas; geolocalização domina esse diagnóstico. `duplicate_key_rate` mede linhas afetadas por quebra das chaves declaradas. `completeness_failure_rate` usa observações de regras e não equivale à taxa de células NULL. O score de integridade inclui cobertura de tradução além das FKs críticas.

O histórico registra execuções reais, frequentemente sobre o mesmo snapshot; não representa melhoria operacional histórica da Olist. Testes com dados reais rodam localmente; CI usa fixtures sintéticas com corrupções deliberadas para exercitar as regras sem distribuir o dataset.
