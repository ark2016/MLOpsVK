import pytest
from unittest.mock import patch, MagicMock


@pytest.fixture
def mock_classifier():
    """Фикстура для моки классификатора"""
    with patch("transformers.pipeline") as mock_pipeline:
        classifier_mock = MagicMock()
        mock_pipeline.return_value = classifier_mock
        yield classifier_mock


@pytest.fixture
def mock_taxonomy():
    """Фикстура для моки таксономии"""
    return {
        "Электроника": {
            "Смартфоны": {},
            "Компьютеры": {
                "Ноутбуки": {},
                "Десктопы": {}
            }
        },
        "Одежда": {
            "Мужская": {},
            "Женская": {}
        }
    }


@patch("json.load")
def test_health_endpoint(mock_json_load, mock_classifier):
    """Тест эндпоинта health"""
    mock_json_load.return_value = {}
    
    from src.dz5.model_service import health
    
    # Проверяем успешный ответ
    response = health()
    assert response == {"status": "ok"}


@patch("json.load")
def test_recursive_classification_top_level(mock_json_load, mock_classifier, mock_taxonomy):
    """Тест классификации верхнего уровня"""
    mock_json_load.return_value = mock_taxonomy
    mock_classifier.return_value = {
        "labels": ["Электроника", "Одежда"],
        "scores": [0.9, 0.1]
    }
    
    from src.dz5.model_service import recursive_classification
    
    result = recursive_classification("Новый смартфон Samsung", mock_taxonomy)
    assert result == "Электроника"
    
    # Проверка, что классификатор был вызван с правильными аргументами
    mock_classifier.assert_called_with(
        "Новый смартфон Samsung", 
        candidate_labels=["Электроника", "Одежда"]
    )


@patch("json.load")
def test_recursive_classification_sublevel(mock_json_load, mock_classifier, mock_taxonomy):
    """Тест рекурсивной классификации с подуровнями"""
    mock_json_load.return_value = mock_taxonomy
    
    # Настраиваем мок для двух вызовов классификатора (уровни иерархии)
    mock_classifier.side_effect = [
        {"labels": ["Электроника", "Одежда"], "scores": [0.9, 0.1]},
        {"labels": ["Смартфоны", "Компьютеры"], "scores": [0.8, 0.2]},
    ]
    
    from src.dz5.model_service import recursive_classification
    
    result = recursive_classification("Новый смартфон Samsung", mock_taxonomy)
    assert result == "Электроника > Смартфоны"
    
    # Проверяем, что классификатор вызывался с правильными аргументами для обоих уровней
    calls = mock_classifier.call_args_list
    assert len(calls) == 2
    assert calls[0][0][0] == "Новый смартфон Samsung"
    assert set(calls[0][0][1]) == {"Электроника", "Одежда"}
    assert calls[1][0][0] == "Новый смартфон Samsung"
    assert set(calls[1][0][1]) == {"Смартфоны", "Компьютеры"} 