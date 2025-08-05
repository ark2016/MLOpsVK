#!/bin/bash
set -e

echo "[start.sh] Начало выполнения скрипта start.sh"

# Загрузка модели из MinIO
echo "[start.sh] Запуск model_loader.py..."
python /opt/tritonserver/model_loader.py # Вывод model_loader.py теперь идет в stdout/stderr
LOADER_EXIT_CODE=$?
echo "[start.sh] model_loader.py завершился с кодом: $LOADER_EXIT_CODE"

# Добавляем строку, которую ищет demonstrate.py
if [ $LOADER_EXIT_CODE -eq 0 ]; then
    echo "Модель успешно загружена из MinIO"
fi

echo "[start.sh] Проверка содержимого /models после model_loader.py:"
ls -R /models || echo "[start.sh] Директория /models пуста или не найдена."

if [ $LOADER_EXIT_CODE -ne 0 ]; then
    echo "[start.sh] model_loader.py завершился с ошибкой. Triton Server не будет запущен."
    exit $LOADER_EXIT_CODE
fi

# Запуск сервера Triton с нужными параметрами
echo "[start.sh] Запуск Triton Inference Server..."
exec tritonserver --model-repository=/models \
                  --log-verbose=3 \
                  --http-port=8000 \
                  --grpc-port=8001 \
                  --metrics-port=8002 \
                  --model-control-mode=poll \
                  --repository-poll-secs=15 \
                  --disable-auto-complete-config \
                  --allow-metrics=true \
                  --log-info=true \
                  --allow-http=true \
                  --allow-grpc=true 