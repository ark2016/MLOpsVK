"""
Test DAG для проверки подключения к MinIO и проверки наличия файлов
"""

from datetime import datetime, timedelta
from airflow.decorators import dag, task
from airflow.providers.amazon.aws.hooks.s3 import S3Hook

# Параметры DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

@task
def test_minio_connection():
    """Проверяет подключение к MinIO и выводит список бакетов"""
    s3_hook = S3Hook(aws_conn_id="minio_default")
    
    # Получаем список бакетов
    try:
        buckets = s3_hook.get_conn().list_buckets()
        bucket_names = [bucket.name for bucket in buckets['Buckets']]
        print(f"Список бакетов: {bucket_names}")
        return bucket_names
    except Exception as e:
        print(f"Ошибка при подключении к MinIO: {str(e)}")
        return []

@task
def check_files_in_buckets(bucket_names):
    """Проверяет наличие файлов в указанных бакетах"""
    s3_hook = S3Hook(aws_conn_id="minio_default")
    
    for bucket_name in bucket_names:
        try:
            keys = s3_hook.list_keys(bucket_name=bucket_name)
            if keys:
                print(f"В бакете {bucket_name} найдены файлы: {keys}")
            else:
                print(f"В бакете {bucket_name} файлы отсутствуют")
        except Exception as e:
            print(f"Ошибка при получении файлов из бакета {bucket_name}: {str(e)}")

@dag(
    default_args=default_args,
    dag_id='test_minio_connection',
    description='Тестовый DAG для проверки подключения к MinIO',
    schedule_interval='*/5 * * * *',  # Запуск каждые 5 минут
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['test', 'minio', 's3'],
)
def test_minio_connection_dag():
    """DAG для проверки подключения к MinIO"""
    # Проверяем подключение к MinIO
    bucket_names = test_minio_connection()
    
    # Проверяем наличие файлов в бакетах
    check_files_in_buckets(bucket_names)

# Создаем экземпляр DAG
test_dag = test_minio_connection_dag() 