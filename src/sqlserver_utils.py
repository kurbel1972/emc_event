# src/sqlserver_utils.py
import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

# Connection strings from .env
SQLSERVER1_CONN = os.getenv("SQLSERVER1_CONN")
SQLSERVER2_CONN = os.getenv("SQLSERVER2_CONN")


def get_sqlserver_connection(conn_str: str):
    """
    Returns a pyodbc connection using the given connection string.
    """
    return pyodbc.connect(conn_str, autocommit=True)


def get_data_evento_c(numero_cpa: str) -> str:
    """
    Query the first SQL Server DB for data_evento_c by numero_cpa.
    Returns the date string if found, else None.
    """
    conn = get_sqlserver_connection(SQLSERVER1_CONN)
    cursor = conn.cursor()
    cursor.execute("SELECT data_evento_c FROM tabela_eventos WHERE numero_cpa = ?", numero_cpa)
    row = cursor.fetchone()
    conn.close()
    return row.data_evento_c if row and row.data_evento_c else None


def get_data_ndga(numero_cpa: str) -> str:
    """
    Query the second SQL Server DB for data_ndga by numero_cpa.
    Returns the nvarchar value if found, else None.
    """
    conn = get_sqlserver_connection(SQLSERVER2_CONN)
    cursor = conn.cursor()
    cursor.execute("SELECT data_ndga FROM tabela_ndga WHERE numero_cpa = ?", numero_cpa)
    row = cursor.fetchone()
    conn.close()
    return row.data_ndga if row and row.data_ndga else None
