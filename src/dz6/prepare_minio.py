import boto3
import os
import time
import io
from PIL import Image
import torch
from torch import nn
import numpy as np

# Конфигурация MinIO
MINIO_HOST = os.environ.get("MINIO_HOST", "localhost")
MINIO_PORT = os.environ.get("MINIO_PORT", "9000")
ENDPOINT_URL = f"http://{MINIO_HOST}:{MINIO_PORT}"
ACCESS_KEY = os.environ.get("MINIO_ACCESS_KEY", "minio_admin")
SECRET_KEY = os.environ.get("MINIO_SECRET_KEY", "minio_password")

# Конфигурация модели
BUCKET = "image-classifier-repo"
MODEL_PREFIX = "standalone/vit/1/"

# Ожидание доступности MinIO
def wait_for_minio():
    """Ожидание доступности сервера MinIO"""
    max_retries = 10
    retry_interval = 5  # секунд
    
    for attempt in range(max_retries):
        try:
            s3 = boto3.client(
                "s3",
                endpoint_url=ENDPOINT_URL,
                aws_access_key_id=ACCESS_KEY,
                aws_secret_access_key=SECRET_KEY,
            )
            s3.list_buckets()
            print(f"MinIO доступен по адресу {ENDPOINT_URL}")
            return s3
        except Exception as e:
            print(f"Попытка {attempt+1}/{max_retries} подключения к MinIO: {e}")
            if attempt < max_retries - 1:
                print(f"Повторная попытка через {retry_interval} секунд...")
                time.sleep(retry_interval)
            else:
                print("Не удалось подключиться к MinIO после нескольких попыток")
                raise

# Создание тестовой модели ONNX
def create_dummy_onnx_model():
    """Создание упрощенной модели ONNX для тестирования"""
    print("Создание простой ONNX модели...")
    
    # Создаем простую модель для классификации
    class SimpleModel(nn.Module):
        def __init__(self):
            super(SimpleModel, self).__init__()
            self.conv = nn.Conv2d(3, 16, kernel_size=3, padding=1)
            self.pool = nn.MaxPool2d(2, 2)
            self.fc = nn.Linear(16 * 112 * 112, 1000)
            
        def forward(self, x):
            x = self.pool(torch.relu(self.conv(x)))
            x = x.view(-1, 16 * 112 * 112)
            x = self.fc(x)
            return x
    
    model = SimpleModel()
    model.eval()

    # Создаем тестовые входные данные
    dummy_input = torch.randn(1, 3, 224, 224)
    
    # Создаем temp file для сохранения модели ONNX
    temp_onnx_file = "simple_model.onnx"
    
    # Экспорт в ONNX
    torch.onnx.export(
        model,
        dummy_input,
        temp_onnx_file,
        input_names=["pixel_values"],
        output_names=["logits"],
        dynamic_axes={"pixel_values": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=13
    )
    
    print(f"Модель ONNX сохранена в {temp_onnx_file}")
    return temp_onnx_file

# Создание конфигурации для Triton
def create_triton_config():
    """Создание конфигурационного файла для Triton"""
    config = """\
name: "vit"
platform: "onnxruntime_onnx"
max_batch_size: 8

input [
  { name: "pixel_values", data_type: TYPE_FP32, dims: [3,224,224] }
]

output [
  { name: "logits", data_type: TYPE_FP32, dims: [1000] }
]

dynamic_batching {
  preferred_batch_size: [ 4, 8 ]
  max_queue_delay_microseconds: 100
}
"""
    
    with open("config.pbtxt", "w") as f:
        f.write(config)
    
    print("Файл конфигурации Triton создан: config.pbtxt")
    return "config.pbtxt"

# Загрузка файлов в MinIO
def upload_to_minio(s3, file_list):
    """Загрузка файлов в MinIO"""
    # Проверяем существование бакета
    try:
        s3.head_bucket(Bucket=BUCKET)
        print(f"Бакет {BUCKET} уже существует")
    except:
        # Создаем бакет
        s3.create_bucket(Bucket=BUCKET)
        print(f"Создан бакет {BUCKET}")
    
    # Загружаем файлы
    for file_path in file_list:
        key = MODEL_PREFIX + os.path.basename(file_path)
        s3.upload_file(file_path, BUCKET, key)
        print(f"Загружен файл {file_path} -> s3://{BUCKET}/{key}")

# Главная функция
def main():
    print("Запуск подготовки MinIO для Triton...")
    
    try:
        # Подключение к MinIO
        s3 = wait_for_minio()
        
        # Создание модели и конфигурации
        onnx_model = create_dummy_onnx_model()
        config_file = create_triton_config()
        
        # Загрузка файлов в MinIO
        upload_to_minio(s3, [onnx_model, config_file])
        
        print("Подготовка MinIO для Triton успешно завершена")
        return 0
    except Exception as e:
        print(f"Ошибка при подготовке MinIO: {e}")
        return 1

if __name__ == "__main__":
    main() 