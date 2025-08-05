import pandas as pd
import json
import boto3
from io import BytesIO


# Читаем CSV-файл
url_df = pd.read_csv(r'..\data\mlops_url_dataset.csv')

# Преобразуем DataFrame в JSON
json_data = url_df.to_json(orient='records', force_ascii=False, indent=4)

# Сохраняем JSON в файл (если нужно)
with open("urls.json", "w", encoding="utf-8") as f:
    f.write(json_data)

# Вывод JSON для проверки
print(json_data)
# Настройки MinIO (замени на свои)
minio_config = {
    "endpoint_url": "http://localhost:9000",  # Адрес MinIO
    "aws_access_key_id": "38bC9BH58N7BY69687Dy",  # Ваш ключ доступа
    "aws_secret_access_key": "TGG9YTo1DSmTdpgUgjcaptSoOdJAO8ix1Ytk8Tmb",  # Ваш секретный ключ
}

# Создаем сессию с MinIO
s3_client = boto3.client("s3", **minio_config)

# Указываем название бакета и объекта
bucket_name = "labelstudio-input"
object_name = "urls.json"

# Загружаем JSON в MinIO
s3_client.put_object(Bucket=bucket_name, Key=object_name, Body=json_data, ContentType="application/json")

print(f"Файл {object_name} загружен в бакет {bucket_name}")
