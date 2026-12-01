FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

# Instala build-essential (gcc, g++ e outras ferramentas) + libpq-dev para psycopg2.
# gcc/g++/python3 sao necessarios em runtime para compilar e executar as submissoes.
RUN apt-get update && apt-get install -y gcc g++ libpq-dev && \
    pip install --no-cache-dir -r requirements.txt && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

COPY . .

# PORT e injetado pela plataforma (ex.: Render). Em local cai no 5000.
ENV PORT=5000
EXPOSE 5000

# gunicorn em producao; 1 worker + varias threads para nao multiplicar os
# processos de judge. shell form para expandir ${PORT}.
CMD gunicorn --bind 0.0.0.0:${PORT} --workers 1 --threads 4 --timeout 120 app:app
