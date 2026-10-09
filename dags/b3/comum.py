"""Constantes e funções compartilhadas pelas DAGs b3_cotacoes_incremental e b3_financeiro_incremental."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from airflow.providers.postgres.hooks.postgres import PostgresHook

# Conexão criada pela variável AIRFLOW_CONN_B3_DB (docker-compose.yml) ou em Admin > Connections.
POSTGRES_CONN_ID = "b3_db"

RAIZ = Path(__file__).resolve().parents[2]      # /opt/airflow no container (raiz do projeto fora dele)
SQL_DIR = RAIZ / "sql" / "b3"
DATA_DIR = RAIZ / "data"
FUSO = ZoneInfo("America/Sao_Paulo")


def get_hook() -> PostgresHook:
    # log_sql=False: não repete o texto de cada comando SQL no log da task.
    return PostgresHook(postgres_conn_id=POSTGRES_CONN_ID, log_sql=False)


def agora() -> datetime:
    """Data/hora local (America/Sao_Paulo), sem fuso, para data_coleta e last_run_at."""
    return datetime.now(FUSO).replace(tzinfo=None, microsecond=0)


def criar_estruturas(hook: PostgresHook) -> None:
    """Executa os scripts idempotentes que criam o DW (dw) e a staging (stg)."""
    for script in ("01_create_dw.sql", "02_create_staging.sql"):
        hook.run((SQL_DIR / script).read_text(encoding="utf-8"))


def sql_load_dim_data(origem: str) -> str:
    """SQL que insere em dw.dim_data as datas distintas devolvidas pela consulta `origem` (coluna d)."""
    return f"""
INSERT INTO dw.dim_data (data_key, data, dia, mes, nome_mes, trimestre, ano)
SELECT DISTINCT
    TO_CHAR(d, 'YYYYMMDD')::INTEGER,
    d,
    EXTRACT(DAY FROM d)::SMALLINT,
    EXTRACT(MONTH FROM d)::SMALLINT,
    (ARRAY['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
           'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'])[EXTRACT(MONTH FROM d)::INTEGER],
    EXTRACT(QUARTER FROM d)::SMALLINT,
    EXTRACT(YEAR FROM d)::SMALLINT
FROM ({origem}) AS datas
ON CONFLICT (data_key) DO NOTHING
"""
