
# Imagem base com Python 3.13
FROM python:3.13-slim

# Diretório de trabalho
WORKDIR /app

# Instala o Poetry
RUN pip install --no-cache-dir poetry

# Copia os arquivos de dependências
COPY pyproject.toml poetry.lock ./

# Instala somente as dependências principais
RUN poetry config virtualenvs.create false \
    && poetry install --only main --no-root --no-interaction --no-ansi

# Copia o código-fonte
COPY src/ ./src/

# Disponibiliza o pacote mlops
ENV PYTHONPATH=/app/src

# Porta da API
EXPOSE 8000

# Inicializa a FastAPI
CMD ["uvicorn", "mlops.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
