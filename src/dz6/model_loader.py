import os
import boto3
import logging
import time
import sys
import shutil

# Настроить логгирование
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("model_loader")

# Конфигурация MinIO
MINIO_HOST = os.environ.get("MINIO_HOST", "minio")
MINIO_PORT = os.environ.get("MINIO_PORT", "9000")
ENDPOINT_URL = f"http://{MINIO_HOST}:{MINIO_PORT}"
ACCESS_KEY = os.environ.get("MINIO_ACCESS_KEY", "minio_admin")
SECRET_KEY = os.environ.get("MINIO_SECRET_KEY", "minio_password")

# Конфигурация модели
BUCKET = os.environ.get("MODEL_BUCKET", "image-classifier-repo")
MODEL_PREFIX = os.environ.get("MODEL_PREFIX", "standalone/vit/1/")
MODEL_REPOSITORY = os.environ.get("MODEL_REPOSITORY", "/models")
MODEL_NAME = "vit"
ENABLE_ENSEMBLE = os.environ.get("ENABLE_ENSEMBLE", "true").lower() == "true"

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
            logger.info(f"MinIO доступен по адресу {ENDPOINT_URL}")
            return s3
        except Exception as e:
            logger.warning(f"Попытка {attempt+1}/{max_retries} подключения к MinIO: {e}")
            if attempt < max_retries - 1:
                logger.info(f"Повторная попытка через {retry_interval} секунд...")
                time.sleep(retry_interval)
            else:
                logger.error("Не удалось подключиться к MinIO после нескольких попыток")
                raise

def download_model_files(s3):
    """Загрузка файлов модели из MinIO"""
    # Создаем основной каталог для модели (например, /models/vit)
    model_base_dir = f"{MODEL_REPOSITORY}/{MODEL_NAME}"
    os.makedirs(model_base_dir, exist_ok=True)

    # Создаем подкаталог для версии модели (например, /models/vit/1)
    # Файлы модели (кроме config.pbtxt) будут здесь
    model_version_specific_dir = f"{model_base_dir}/1"
    os.makedirs(model_version_specific_dir, exist_ok=True)
    
    # Получаем список файлов для загрузки
    try:
        objects = s3.list_objects_v2(Bucket=BUCKET, Prefix=MODEL_PREFIX)
        if 'Contents' not in objects:
            logger.error(f"В бакете {BUCKET} с префиксом {MODEL_PREFIX} нет объектов")
            return False
        
        files_to_download = [obj['Key'] for obj in objects['Contents'] if not obj['Key'].endswith('/')] # Исключаем "папки"
        
        for file_key in files_to_download:
            original_file_name = os.path.basename(file_key)
            
            if original_file_name == "config.pbtxt":
                # config.pbtxt кладется в базовую директорию модели
                download_path = f"{model_base_dir}/{original_file_name}"
                target_file_name_log = original_file_name
            elif original_file_name.endswith((".onnx", ".pt", ".pb", ".plan")):
                # Файл модели переименовывается в model.<ext> и кладется в директорию версии
                target_model_file_name = f"model{os.path.splitext(original_file_name)[1]}"
                download_path = f"{model_version_specific_dir}/{target_model_file_name}"
                target_file_name_log = target_model_file_name
            else:
                # Другие файлы (если есть) кладутся в директорию версии без переименования
                download_path = f"{model_version_specific_dir}/{original_file_name}"
                target_file_name_log = original_file_name
            
            logger.info(f"Загрузка {file_key} -> {download_path}")
            s3.download_file(BUCKET, file_key, download_path)
            logger.info(f"Файл {target_file_name_log} успешно загружен")
        
        return True
    except Exception as e:
        logger.error(f"Ошибка при загрузке файлов модели: {e}")
        return False

def setup_ensemble():
    """Настройка ансамблирования моделей"""
    ensemble_name = "vit_ensemble"
    ensemble_dir = f"{MODEL_REPOSITORY}/{ensemble_name}"
    ensemble_version_dir = f"{ensemble_dir}/1"
    ensemble_config = f"{ensemble_dir}/config.pbtxt"
    
    # Создаем каталог для ансамбля
    os.makedirs(ensemble_version_dir, exist_ok=True)
    
    # Проверяем, есть ли файл конфигурации для ансамбля в текущем каталоге
    local_config = "/opt/tritonserver/ensemble_config.pbtxt"
    if os.path.exists(local_config):
        logger.info(f"Копирование конфигурации ансамбля {local_config} -> {ensemble_config}")
        shutil.copy(local_config, ensemble_config)
        return True
    else:
        # Создаем базовую конфигурацию ансамбля
        ensemble_config_content = f"""
name: "{ensemble_name}"
platform: "ensemble"
max_batch_size: 8

input [
  {{
    name: "ensemble_image"
    data_type: TYPE_FP32
    dims: [ 3, 224, 224 ]
  }}
]

output [
  {{
    name: "ensemble_output"
    data_type: TYPE_FP32
    dims: [ 1000 ]
  }}
]

ensemble_scheduling {{
  step [
    {{
      model_name: "{MODEL_NAME}"
      model_version: -1
      input_map {{
        key: "pixel_values"
        value: "ensemble_image"
      }}
      output_map {{
        key: "logits"
        value: "ensemble_output"
      }}
    }}
  ]
}}
"""
        with open(ensemble_config, "w") as f:
            f.write(ensemble_config_content)
        
        logger.info(f"Создана конфигурация ансамбля: {ensemble_config}")
        return True

def main():
    logger.info("Запуск загрузчика моделей для Triton Inference Server")
    
    try:
        # Ожидаем доступности MinIO
        s3 = wait_for_minio()
        
        # Скачиваем файлы модели
        success = download_model_files(s3)
        
        if success and ENABLE_ENSEMBLE:
            # Настраиваем ансамблирование
            setup_ensemble()
            logger.info("Ансамблирование моделей настроено")
        
        if success:
            logger.info("Модель успешно загружена из MinIO. Готова к использованию в Triton Server.")
            return 0
        else:
            logger.error("Не удалось загрузить модель из MinIO")
            return 1
    except Exception as e:
        logger.error(f"Произошла ошибка: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 