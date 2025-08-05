import boto3, json, time, os, random
from datetime import datetime
from minio import Minio

def create_sample_file():
    """Создаем тестовый файл с разметкой"""
    data = {
        "id": random.randint(1000, 9999),
        "timestamp": datetime.now().isoformat(),
        "text": "Образец текста для разметки " + str(random.randint(1, 100)),
        "labels": ["категория_" + str(random.randint(1, 5))]
    }
    filename = f"sample_{int(time.time())}.json"
    with open(filename, "w") as f:
        json.dump(data, f)
    return filename

def main():
    print("Запуск генератора тестовых данных...")
    
    # Ждем, пока MinIO будет доступен
    print("Ожидание доступности MinIO...")
    time.sleep(15)
    
    # Подключаемся к MinIO
    print("Подключение к MinIO...")
    client = Minio(
        "minio:9000",
        access_key="minio_admin",
        secret_key="minio_password",
        secure=False
    )
    
    # Создаем бакеты, если их нет
    for bucket in ["input-data", "processed-data"]:
        found = client.bucket_exists(bucket)
        if not found:
            client.make_bucket(bucket)
            print(f"Создан бакет {bucket}")
        else:
            print(f"Бакет {bucket} уже существует")
    
    # Генерируем тестовые файлы каждые 5 минут
    print("Начинаю генерацию файлов...")
    while True:
        filename = create_sample_file()
        client.fput_object(
            "input-data", 
            filename, 
            filename
        )
        print(f"Загружен файл {filename} в бакет input-data")
        os.remove(filename)
        
        # Ждем 5 минут перед созданием следующего файла
        print(f"Ожидание 5 минут перед генерацией следующего файла...")
        time.sleep(300)

if __name__ == "__main__":
    main() 