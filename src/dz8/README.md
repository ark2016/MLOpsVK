# CI/CD для MLOps проекта

## Общая структура CI/CD пайплайна

CI/CD пайплайн проекта состоит из следующих стадий:

1. **Lint** - проверка кода с помощью flake8
2. **Test** - запуск юнит-тестов с помощью pytest
3. **Build** - сборка docker-образа с моделью 
4. **Deploy** - публикация образа в container registry

## Триггеры CI/CD

- **Линтер** запускается при каждом коммите в любую ветку
- **Тесты** запускаются только при создании мердж-реквеста в ветку master
- **Сборка и публикация образа** происходят только при мердже в ветку master

## Тесты

В проекте реализованы юнит-тесты для следующих компонентов:

1. **Model Service** - тестирование классификации текста с помощью zero-shot модели
2. **Business Service** - тестирование эндпоинтов для классификации товаров по URL и тексту с изображениями
3. **Triton Service** - тестирование загрузки модели в Triton Inference Server

## Линтер

Для проверки кода используется flake8 со следующими настройками:
- Максимальная длина строки: 120 символов
- Исключены директории: `.git`, `__pycache__`, `venv`, `.venv`, `build`, `dist`
- Игнорируемые правила: E203 (пробелы перед ':', W503 (перенос строки перед бинарным оператором), E231 (пропуск пробела после запятой)

## Сборка и публикация образа

Для сборки и публикации Docker-образа используется buildah, который позволяет собирать образы без необходимости установки Docker в окружении CI/CD. Образ публикуется в container registry GitLab проекта.

## Настройка и тестирование CI/CD с нуля

### 1. Настройка GitLab Runner

1. Перейдите в настройки вашего проекта: **Settings → CI/CD → Runners**
2. Нажмите **"New project runner"**
3. Настройте параметры:
   - **Описание**: Docker buildah runner
   - **Теги**: buildah (или оставьте пустым для untagged jobs)
   - **Executor**: Docker
   - **Дополнительно**: выберите опцию "Run untagged jobs"
4. После создания вы получите токен регистрации
5. На сервере или локальном компьютере установите GitLab Runner:
   ```bash
   # На Linux
   curl -L https://packages.gitlab.com/install/repositories/runner/gitlab-runner/script.deb.sh | sudo bash
   sudo apt-get install gitlab-runner

   # Или через Docker
   docker run -d --name gitlab-runner --restart always \
     -v /srv/gitlab-runner/config:/etc/gitlab-runner \
     -v /var/run/docker.sock:/var/run/docker.sock \
     gitlab/gitlab-runner:latest
   ```

6. Зарегистрируйте Runner с полученным токеном:
   ```bash
   # Локально
   sudo gitlab-runner register \
     --url https://gitlab.com/ \
     --registration-token ВАШ_ТОКЕН \
     --description "Docker buildah runner" \
     --executor docker \
     --docker-image docker:stable \
     --docker-privileged

   # Или в Docker контейнере
   docker exec -it gitlab-runner gitlab-runner register \
     --url https://gitlab.com/ \
     --registration-token ВАШ_ТОКЕН \
     --description "Docker buildah runner" \
     --executor docker \
     --docker-image docker:stable \
     --docker-privileged
   ```

7. Проверьте статус раннера:
   ```bash
   sudo gitlab-runner status
   # или
   docker exec -it gitlab-runner gitlab-runner status
   ```

### 2. Пошаговая демонстрация CI/CD

#### Шаг 1: Проверка линтера

1. Внесите изменение в любой Python-файл:
   ```bash
   echo "# Тестовый комментарий" >> src/dz5/model_service.py
   git add src/dz5/model_service.py
   git commit -m "Тест линтера"
   git push
   ```

2. Перейдите в GitLab → **CI/CD → Pipelines**
3. Вы увидите запущенный pipeline с job "lint"
4. Проверьте результат выполнения

#### Шаг 2: Тестирование MR и юнит-тестов

1. Создайте ветку для тестирования:
   ```bash
   git checkout -b feature/test-mr
   echo "# Тест для MR" >> src/dz5/business_service.py
   git add src/dz5/business_service.py
   git commit -m "Тест для MR"
   git push origin feature/test-mr
   ```

2. Создайте Merge Request в GitLab:
   - Перейдите в **Merge Requests → New merge request**
   - Выберите source branch: `feature/test-mr`
   - Выберите target branch: `master`
   - Нажмите "Create merge request"

3. Наблюдайте за запуском pipeline:
   - Сначала запустится job "lint"
   - Затем будет запущен job "unit-tests"
   - Проверьте логи тестов в jobs

#### Шаг 3: Проверка сборки и публикации образа

1. После успешного прохождения тестов нажмите "Merge" в интерфейсе MR
2. Перейдите в **CI/CD → Pipelines**
3. Наблюдайте за полным pipeline:
   - lint → test → build → deploy
4. После завершения перейдите в **Packages & Registries → Container Registry**
5. Убедитесь, что образ `model_service` создан с тегом, соответствующим SHA коммита

### 3. Диагностика проблем

#### Проблемы с привилегиями для buildah

Если job "build-model-image" завершается с ошибкой, связанной с привилегиями:
```
Error: cannot create build container: container create failed (no logs from conmon): Error response from daemon: runc did not terminate gracefully
```

Решение:
1. Убедитесь, что раннер зарегистрирован с опцией `--docker-privileged`
2. Проверьте config.toml Runner'а и убедитесь, что присутствует настройка `privileged = true`

#### Ошибки авторизации в Container Registry

Если job "build-model-image" не может загрузить образ:
```
unauthorized: authentication required
```

Решение:
1. Убедитесь, что CI переменные `CI_REGISTRY_USER` и `CI_JOB_TOKEN` доступны
2. Проверьте настройки Container Registry в **Settings → Packages & Registries**

#### Проблемы с тестами

Если тесты падают, проверьте логи в job "unit-tests". Частые причины:
- Отсутствуют зависимости (проверьте requirements.txt)
- Проблемы с импортами (проверьте пути)
- Отсутствуют моки или фикстуры

### 4. Проверка результатов

1. Общая статистика исполнения: **CI/CD → Pipelines → Analytics**
2. Отчеты о тестировании: **CI/CD → Pipelines → Jobs → unit-tests**
3. Производительность сборки: **CI/CD → Pipelines → Jobs → build-model-image**
4. Опубликованные образы: **Packages & Registries → Container Registry** 