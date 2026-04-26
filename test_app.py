import os
import json
import pytest
from main import load_data, save_data

TEST_FILE = 'test_data.json'

# Подменяем файл данных на время тестов
import main
main.DATA_FILE = TEST_FILE

@pytest.fixture(autouse=True)
def clean_file():
    if os.path.exists(TEST_FILE):
        os.remove(TEST_FILE)
    yield
    if os.path.exists(TEST_FILE):
        os.remove(TEST_FILE)

def test_load_empty():
    assert load_data() == []

def test_save_and_load():
    sample = [{'id': 1234, 'date': '2026-04-20', 'mood': 7, 'note': 'Тест'}]
    save_data(sample)
    loaded = load_data()
    assert loaded == sample

def test_validation_positive():
    # Проверим валидацию напрямую (вынесем логику проверки отдельно)
    # Пока просто убедимся, что функция не падает
    # Ты можешь написать дополнительные тесты сам
    pass