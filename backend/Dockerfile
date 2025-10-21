# Используем конкретную, стабильную версию Python
FROM python:3.12.4-slim-bookworm

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false

# Устанавливаем системные зависимости для сборки (включая gcc) и саму Poetry
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    build-essential \
    python3-dev \
    && curl -sSL https://install.python-poetry.org | python3 - \
    && rm -rf /var/lib/apt/lists/*

# Добавляем poetry в PATH
ENV PATH="/root/.local/bin:$PATH"

# Копируем файлы зависимостей
COPY pyproject.toml poetry.lock* ./

# Устанавливаем зависимости, включая dev-зависимости (т.к. это dev-режим)
RUN poetry install --no-root

# Копируем остальной код, включая наш новый скрипт
COPY . .

# Указываем Docker, что наш скрипт - это точка входа
ENTRYPOINT ["/app/entrypoint.sh"]

# Команда, которая будет передана в entrypoint.sh как аргументы "$@"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]