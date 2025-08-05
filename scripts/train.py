import sys
import os
import pandas as pd
import ast
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import LabelEncoder
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient
import boto3
from botocore.exceptions import ClientError

def create_bucket_if_not_exists(bucket_name, endpoint_url):
    s3 = boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"]
    )
    try:
        s3.head_bucket(Bucket=bucket_name)
        print(f"Bucket '{bucket_name}' exists.")
    except ClientError as e:
        error_code = int(e.response['Error']['Code'])
        if error_code == 404:
            s3.create_bucket(Bucket=bucket_name)
            print(f"Bucket '{bucket_name}' created.")
        else:
            raise

def extract_text(site_info_str):
    try:
        info = ast.literal_eval(site_info_str)
    except Exception:
        info = {}
    parts = []
    if info.get("title"):
        parts.append(info.get("title"))
    if info.get("description"):
        parts.append(info.get("description"))
    return ". ".join(parts)

def main(input_csv, model_path):
    # Устанавливаем переменные окружения для доступа к S3 (Minio)
    os.environ["AWS_ACCESS_KEY_ID"] = "minio_admin"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "minio_password"
    # Используем localhost, так как из Windows minio доступен по localhost
    os.environ["MLFLOW_S3_ENDPOINT_URL"] = "http://localhost:9000"
    
    mlflow.set_tracking_uri("http://localhost:5001")
    
    # Перед логированием модели создаем бакет, если его нет
    create_bucket_if_not_exists("mlflow", os.environ["MLFLOW_S3_ENDPOINT_URL"])
    
    mlflow.start_run(run_name="Training - Logistic Regression")
    
    # Загружаем размеченный датасет и извлекаем текст
    df = pd.read_csv(input_csv)
    df = df.dropna(subset=["taxonomy_label"])
    df["text"] = df["site_info"].apply(extract_text)
    
    X = df["text"]
    y = df["taxonomy_label"]
    
    # Кодируем метки в числовой формат
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
   
    # Создаем pipeline: TF-IDF + логистическая регрессия (multinomial)
    clf = make_pipeline(
        TfidfVectorizer(max_features=15000),
        LogisticRegression(multi_class="multinomial", solver="lbfgs", max_iter=2000)
    )
    
    clf.fit(X, y_encoded)
    
    train_acc = clf.score(X, y_encoded)
    train_acc = clf.score(X, y_encoded)
    mlflow.log_param("model_type", "LogisticRegression_multinomial")
    mlflow.log_metric("train_accuracy", train_acc)
    
    # Пример входных данных для логирования модели
    input_example = [X.iloc[0]]
    mlflow.sklearn.log_model(clf, "model", input_example=input_example)
    
    # Сохраняем модель и энкодер
    joblib.dump({"model": clf, "label_encoder": le}, model_path)
    
    run_id = mlflow.active_run().info.run_id
    mlflow.end_run()
    
    # Автоматическая регистрация модели в MLflow Model Registry
    model_uri = f"runs:/{run_id}/model"
    client = MlflowClient()
    try:
        registered_model = mlflow.register_model(model_uri, "MyModel")
        # Переход модели в стадию Production
        client.transition_model_version_stage(
            name="MyModel",
            version=registered_model.version,
            stage="Production"
        )
        print(f"Model registered as 'MyModel' version {registered_model.version} and transitioned to Production.")
    except Exception as e:
        print(f"Model registration failed: {e}")
    
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python scripts/train.py <input_csv> <model_path>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
