-- Executado automaticamente pelo container PostgreSQL somente na PRIMEIRA
-- inicialização (volume vazio). O banco de metadados do Airflow (POSTGRES_DB)
-- é criado pela própria imagem; aqui são criados os bancos do projeto.

-- Domínio 1: AdventureWorks OLTP (schemas sales, production, person...)
--            + Data Warehouse de vendas (schemas dw e stg).
CREATE DATABASE "Adventureworks";

-- Domínio 2: empresas brasileiras da B3 (dados da CVM e cotações).
CREATE DATABASE b3;
