# Arquitetura

```mermaid
flowchart TD
  CSV[Olist CSV / Kaggle] --> I[Ingestion + SHA-256]
  API[IBGE REST / 27 UFs] --> CACHE[Validated reference cache]
  XLS[Excel / synthetic historical scenarios] --> XVAL[Schema + formula validation]
  I --> RAW[Immutable RAW]
  RAW --> STG[Typed staging / DuckDB]
  CACHE --> STG
  XVAL --> STG
  STG --> DQ[72 scoped quality checks]
  DQ -->|Critical failure| Q[Evidence quarantine + rollback]
  DQ -->|Pass with documented warnings| INT[Aggregate child tables by order]
  INT --> STAR[Conformed dimensions + facts]
  STAR --> MART[Commercial / CX / Logistics / Sellers / Quality marts]
  STAR --> CHECK[Independent CSV + Decimal reconciliation]
  CHECK --> EXPORT[Versioned CSV + Parquet exports]
  MART --> EXPORT
  EXPORT --> BI[Power BI import / M / DAX / six-page specification]
  MART --> REPORT[SQL analyses + executive report]
  REPORT --> DEC[Business hypotheses and measured follow-up]
```

## Execução e tecnologias

Python 3.11+ coordena a validação de fontes imutáveis, REST com requests, **leitura** de Excel com openpyxl e transformações SQL no DuckDB. Valores monetários usam `DECIMAL(18,2)`. O DuckDB lê os CSVs diretamente; pandas e matplotlib são reservados à exploração e às figuras. Parquet mantém tipos e comprime exportações e quarentena, sem exigir pyarrow na produção.

DuckDB é o único motor analítico. PostgreSQL/Docker eram opcionais e não foram adicionados porque o volume local não exige um servidor. A configuração usa TOML da biblioteca padrão em lugar de YAML para evitar uma dependência adicional. O pacote é instalado em modo editável; SQL e configurações permanecem no repositório.

`database/analytics.duckdb` reúne snapshots raw, staging, intermediários, dimensões, fatos, marts e histórico. A atualização completa usa uma transação. Falhas antes do commit desfazem as alterações analíticas e preservam o registro da execução. Exportações recebem run_id e o ponteiro `data/processed/latest.json` só é atualizado depois de exportar e confirmar a transação. Cada importação consome uma pasta completa; pastas forenses de execuções malsucedidas não substituem o último snapshot publicado.

Não há serviço em nuvem implantado. O warehouse admite um escritor por vez, protegido pelo bloqueio do DuckDB. Retenção de pastas locais é manual; dados brutos nunca são apagados automaticamente.
