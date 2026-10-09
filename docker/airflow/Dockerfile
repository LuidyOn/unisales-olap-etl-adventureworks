# Imagem do Airflow usada pelo projeto: a imagem oficial da disciplina acrescida
# da biblioteca yfinance (cotações do domínio B3). pandas já faz parte da imagem.
# Construída uma única vez com "docker compose build"; nada é instalado na
# inicialização dos containers.
FROM apache/airflow:3.3.1

COPY requirements.txt /tmp/requirements-b3.txt
RUN pip install --no-cache-dir -r /tmp/requirements-b3.txt
