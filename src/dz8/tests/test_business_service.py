import pytest
from unittest.mock import patch, MagicMock


@pytest.fixture
def mock_mistral_client():
    """Фикстура для мока Mistral клиента"""
    with patch("mistralai.Mistral") as mock_client:
        client_instance = MagicMock()
        mock_client.return_value = client_instance
        yield client_instance


@pytest.fixture
def mock_requests():
    """Фикстура для мока requests"""
    with patch("requests.post") as mock_post:
        response = MagicMock()
        response.json.return_value = {"predictions": ["Электроника > Смартфоны"]}
        response.raise_for_status.return_value = None
        mock_post.return_value = response
        yield mock_post


@patch("os.environ.get")
@patch("os.getenv")
def test_predict_by_url(mock_getenv, mock_env_get, mock_mistral_client, mock_requests):
    """Тест эндпоинта predict_by_url"""
    mock_env_get.return_value = "fake_api_key"
    mock_getenv.return_value = "http://model_service:8001"
    
    with patch("scripts.preprocess.process_url") as mock_process_url:
        with patch("scripts.preprocess.extract_text") as mock_extract_text:
            # Настраиваем моки для предобработки
            mock_process_url.return_value = {"title": "Test Product", "description": "Test Description"}
            mock_extract_text.return_value = "Test Product Test Description"
            
            # Импортируем после патчинга окружения
            from src.dz5.business_service import predict_by_url
            from src.dz5.business_service import URLRequest
            
            # Тестируем эндпоинт
            req = URLRequest(url="https://example.com/product")
            response = predict_by_url(req)
            
            # Проверяем, что функции вызывались правильно
            mock_process_url.assert_called_once()
            mock_extract_text.assert_called_once()
            mock_requests.assert_called_once()
            
            # Проверяем результат
            assert response == {"predictions": ["Электроника > Смартфоны"]}


@patch("os.environ.get")
@patch("os.getenv")
def test_predict_by_text_image(mock_getenv, mock_env_get, mock_mistral_client, mock_requests):
    """Тест эндпоинта predict_by_text_image"""
    mock_env_get.return_value = "fake_api_key"
    mock_getenv.return_value = "http://model_service:8001"
    
    # Настраиваем мок для Mistral клиента
    chat_response = MagicMock()
    chat_response.choices = [MagicMock()]
    chat_response.choices[0].message.content = "Черный смартфон с большим экраном"
    mock_mistral_client.chat.complete.return_value = chat_response
    
    # Импортируем после патчинга окружения
    from src.dz5.business_service import predict_by_text_image
    from src.dz5.business_service import TextImageRequest
    
    # Создаем тестовый запрос
    req = TextImageRequest(
        product_text="Смартфон Samsung Galaxy",
        image_urls=["https://example.com/image.jpg"]
    )
    
    # Тестируем эндпоинт
    response = predict_by_text_image(req)
    
    # Проверяем, что Mistral был вызван правильно
    mock_mistral_client.chat.complete.assert_called_once()
    
    # Проверяем, что запрос к модели был выполнен с правильными данными
    mock_requests.assert_called_once()
    request_body = mock_requests.call_args[1]["json"]
    assert "items" in request_body
    assert len(request_body["items"]) == 1
    assert "Смартфон Samsung Galaxy" in request_body["items"][0]["text"]
    assert "Черный смартфон с большим экраном" in request_body["items"][0]["text"]
    
    # Проверяем результат
    assert response == {"predictions": ["Электроника > Смартфоны"]} 