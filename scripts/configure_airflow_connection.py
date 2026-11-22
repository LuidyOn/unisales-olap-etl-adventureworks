import os

from airflow.models.connection import Connection
from airflow.utils.session import create_session


def main():
    with create_session() as session:
        connection = session.query(Connection).filter_by(conn_id="adventureworks_db").one_or_none()
        if connection is None:
            connection = Connection(conn_id="adventureworks_db")
            session.add(connection)
        connection.conn_type = "postgres"
        connection.host = "postgres"
        connection.port = 5432
        connection.schema = "Adventureworks"
        connection.login = os.environ["POSTGRES_USER"]
        connection.password = os.environ["POSTGRES_PASSWORD"]
    print("Conexao adventureworks_db cadastrada no metadatabase do Airflow.")


if __name__ == "__main__":
    main()
