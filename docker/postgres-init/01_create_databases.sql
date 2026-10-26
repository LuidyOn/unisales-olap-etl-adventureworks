-- Executado automaticamente pelo container PostgreSQL somente na PRIMEIRA
-- inicialização (volume vazio). O banco de metadados do Airflow (POSTGRES_DB)
-- é criado pela própria imagem; aqui é criado o banco do projeto.

-- AdventureWorks OLTP (schemas sales, production, person...)
-- + Data Warehouse de vendas (schemas dw e stg).
CREATE DATABASE "Adventureworks";
