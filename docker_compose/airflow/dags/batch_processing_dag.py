"""
Batch Processing DAG
Мониторит появление новых файлов в бакете input-data S3,
обрабатывает их с использованием модели и сохраняет результаты в бакет processed-data.
"""

from datetime import datetime, timedelta
import os
import json
import requests
from typing import List, Dict, Any

from airflow.decorators import dag, task
from airflow.models import Variable
from airflow.providers.amazon.aws.hooks.s3 import S3Hook

# Настройки DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=2),
}

# Имена бакетов
INPUT_BUCKET = "input-data"
OUTPUT_BUCKET = "processed-data"
# URL сервиса модели
MODEL_SERVICE_URL = "http://model_service:8001/predict"

@task
def list_new_files() -> List[str]:
    """Получает список новых файлов из S3 бакета, которые ещё не были обработаны"""
    s3_hook = S3Hook(aws_conn_id="minio_default")
    
    # Получаем список всех входных файлов
    input_files = s3_hook.list_keys(bucket_name=INPUT_BUCKET)
    if not input_files:
        return []
    
    # Получаем список всех обработанных файлов
    processed_files = s3_hook.list_keys(bucket_name=OUTPUT_BUCKET) or []
    
    # Определяем новые файлы (предполагаем, что имена файлов сохраняются)
    new_files = []
    
    for file_name in input_files:
        # Проверяем наличие файла в выходном бакете
        if file_name not in processed_files:
            new_files.append(file_name)
            
    return new_files

@task
def process_file(file_name: str) -> Dict[str, Any]:
    """Обрабатывает файл с помощью модели"""
    s3_hook = S3Hook(aws_conn_id="minio_default")
    
    # Получаем содержимое файла из S3
    file_content = s3_hook.read_key(
        key=file_name,
        bucket_name=INPUT_BUCKET
    )
    
    # Парсим JSON данные
    data = json.loads(file_content)
    
    # Вызываем модельный сервис
    try:
        response = requests.post(
            MODEL_SERVICE_URL,
            json={"text": data.get("text", "")},
            timeout=10
        )
        
        if response.status_code == 200:
            prediction_result = response.json()
            
            # Добавляем результат предсказания к исходным данным
            data["prediction"] = prediction_result
            data["processed_timestamp"] = datetime.now().isoformat()
            
            # Сохраняем результат обратно в S3
            s3_hook.load_string(
                string_data=json.dumps(data),
                key=file_name,
                bucket_name=OUTPUT_BUCKET
            )
            
            return {
                "file_name": file_name,
                "status": "success",
                "message": "Файл успешно обработан"
            }
        else:
            return {
                "file_name": file_name,
                "status": "error",
                "message": f"Ошибка от модельного сервиса: {response.status_code}, {response.text}"
            }
    except Exception as e:
        return {
            "file_name": file_name,
            "status": "error",
            "message": f"Ошибка при обработке файла: {str(e)}"
        }

@task
def log_results(results: List[Dict[str, Any]]) -> None:
    """Логирует результаты обработки файлов"""
    for result in results:
        file_name = result.get("file_name")
        status = result.get("status")
        message = result.get("message")
        
        if status == "success":
            print(f"✅ Файл {file_name} успешно обработан")
        else:
            print(f"❌ Ошибка при обработке файла {file_name}: {message}")

@dag(
    default_args=default_args,
    dag_id='batch_model_processing',
    description='Обработка входных файлов в S3 с использованием модели',
    schedule_interval='*/15 * * * *',  # Запуск каждые 15 минут
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['batch', 'model', 's3'],
)
def batch_model_processing_dag():
    # Получаем список новых файлов
    new_files = list_new_files()
    
    # Обрабатываем каждый файл
    processed_results = process_file.expand(file_name=new_files)
    
    # Логируем результаты
    log_results(processed_results)

# Создаем экземпляр DAG
batch_processing_dag = batch_model_processing_dag() 