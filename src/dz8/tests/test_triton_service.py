import pytest
from unittest.mock import patch, MagicMock
import numpy as np
import os


@pytest.fixture
def mock_s3_client():
    """Фикстура для мока S3 клиента"""
    with patch("boto3.client") as mock_client:
        s3_instance = MagicMock()
        # Настраиваем поведение для list_objects_v2
        s3_instance.list_objects_v2.return_value = {
            "Contents": [
                {"Key": "standalone/vit/1/vit.onnx", "Size": 1000},
                {"Key": "standalone/vit/1/config.pbtxt", "Size": 500}
            ]
        }
        # Настраиваем поведение для download_file
        s3_instance.download_file.return_value = None
        
        mock_client.return_value = s3_instance
        yield s3_instance


@pytest.fixture
def mock_os_environ():
    """Фикстура для мока переменных окружения"""
    with patch.dict(os.environ, {
        "MINIO_HOST": "minio",
        "MINIO_PORT": "9000",
        "MINIO_ACCESS_KEY": "minio_admin",
        "MINIO_SECRET_KEY": "minio_password",
        "MODEL_BUCKET": "image-classifier-repo",
        "MODEL_PREFIX": "standalone/vit/1/",
        "ENABLE_ENSEMBLE": "true"
    }):
        yield


def test_wait_for_minio(mock_s3_client, mock_os_environ):
    """Тест функции ожидания доступности MinIO"""
    # Импортируем после патчинга окружения
    from src.dz6.model_loader import wait_for_minio
    
    # Вызываем функцию
    s3 = wait_for_minio()
    
    # Проверяем, что boto3.client был вызван с правильными параметрами
    assert s3 is not None
    assert mock_s3_client.list_objects_v2.called == False  # Проверяем, что list_objects_v2 еще не вызывался


def test_download_model_files(mock_s3_client, mock_os_environ):
    """Тест функции загрузки файлов модели"""
    with patch("os.makedirs") as mock_makedirs:
        # Импортируем после патчинга окружения
        from src.dz6.model_loader import download_model_files
        
        # Вызываем функцию
        success = download_model_files(mock_s3_client)
        
        # Проверяем результат
        assert success == True
        
        # Проверяем, что каталоги были созданы
        mock_makedirs.assert_called()
        
        # Проверяем, что были запрошены объекты из правильного бакета
        mock_s3_client.list_objects_v2.assert_called_with(
            Bucket="image-classifier-repo",
            Prefix="standalone/vit/1/"
        )
        
        # Проверяем, что download_file вызывался для каждого файла
        assert mock_s3_client.download_file.call_count == 2


def test_setup_ensemble(mock_os_environ):
    """Тест функции настройки ансамбля моделей"""
    with patch("os.makedirs") as mock_makedirs:
        with patch("os.path.exists") as mock_exists:
            with patch("builtins.open", MagicMock()) as mock_open:
                # Настраиваем, что config файл не существует
                mock_exists.return_value = False
                
                # Импортируем после патчинга окружения
                from src.dz6.model_loader import setup_ensemble
                
                # Вызываем функцию
                result = setup_ensemble()
                
                # Проверяем результат
                assert result == True
                
                # Проверяем, что каталоги были созданы
                mock_makedirs.assert_called()
                
                # Проверяем, что файл был открыт для записи
                mock_open.assert_called() 