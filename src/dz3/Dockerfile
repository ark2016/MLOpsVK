FROM python:3.11-slim

WORKDIR /app

# Устанавливаем необходимые инструменты (git, build-essential)
RUN apt-get update && apt-get install -y \
    git \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

# Копируем файл зависимостей из корня проекта
COPY ../requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код сервиса из папки src/dz3
COPY src/dz3/ /app

# Копируем данные (папку data) из корня проекта в контейнер
COPY ../../data/ /app/data

EXPOSE 5000

CMD ["python", "app.py"]
