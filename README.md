# Movie Time

Проект развёртывания отказоустойчивого веб-приложения в Yandex Cloud.

## Архитектура

- Yandex Cloud — облачная инфраструктура.
- Terraform — описание и управление ресурсами.
- Docker Compose — запуск приложения.
- Django — веб-приложение.
- PostgreSQL — база данных.
- Redis — кеширование.
- Network Load Balancer — распределение трафика.
- Object Storage — хранение статических файлов.

## Доступ к приложению

- Веб-приложение: http://89.169.150.233:8000/
- Балансировщик: http://51.250.81.37/
- Проверка состояния: http://89.169.150.233:8000/health

Проверка возвращает HTTP 200 и статус ok.

## Проверка Terraform

Из корня проекта выполните:

```sh
cd terraform
terraform init
terraform fmt -recursive
terraform validate
terraform plan
```

Команда plan показывает предполагаемые изменения без применения. Для создания или изменения ресурсов требуется отдельный terraform apply.

## Настройка нового окружения

1. Скопируйте terraform.tfvars.example в terraform.tfvars.
2. Укажите Cloud ID и Folder ID.
3. Укажите доступный image_id и уникальное имя static_bucket_name.
4. При необходимости задайте IP-адреса и параметры виртуальной машины.
5. Выполните terraform init и terraform plan.

Файл terraform.tfvars содержит локальные параметры окружения и не должен попадать в Git.

## Безопасность

- Файлы .env и terraform.tfvars не публикуются в Git.
- Файлы Terraform state и каталоги .terraform не публикуются.
- Секреты передаются через переменные окружения или защищённое хранилище.
- Не добавляйте в репозиторий токены, пароли и SSH-ключи.

## Сборка и публикация

Docker Compose собирает образ приложения локально из Dockerfile. Публикация образа в Container Registry требует отдельной настройки реестра и процедуры сборки.

## Синхронизация сеансов с YDB

При сохранении сеанса `Show` через Django Admin вызывается
`movies/serverless_sync.py`.

Механизм:
1. Получение IAM-токена через metadata service виртуальной машины.
2. Получение API-ключа из Yandex Lockbox.
3. Отправка данных сеанса в Yandex Cloud Function.
4. Проверка API-ключа и входных данных функцией.
5. Запись данных через UPSERT в таблицу `showtimes` в YDB.

Если синхронизация не удалась, сеанс остаётся сохранённым
в PostgreSQL, а Django Admin показывает предупреждение.

Код функции: `serverless/showtimes/index.py`.
Инициализация таблицы: `serverless/showtimes/init_db.py`.
Зависимость функции: `serverless/showtimes/requirements.txt`.

Переменные окружения функции: `API_KEY`, `YDB_ENDPOINT`,
`YDB_DATABASE`. Секреты не хранятся в Git.

## Мониторинг в Yandex Monium

Django middleware `movies/monium_metrics.py` собирает HTTP-метрики
и экспортирует их в Yandex Monium через OTLP/gRPC.

Для работы экспортёра веб-контейнеру необходима переменная
окружения `MONIUM_API_KEY`. Секрет хранится вне Git.

Endpoint: `ingest.monium.yandex.cloud:443`.
Интервал экспорта: 15 секунд.

### Метрики

| Метрика | Назначение |
|---|---|
| `movie_time_http_requests_total` | Количество HTTP-запросов |
| `movie_time_http_request_duration` | Время обработки запросов |
| `movie_time_http_errors_5xx_total` | Количество ответов HTTP 5xx |

Метрики содержат HTTP-метод и код ответа.
Параметры Monium:
- Project: `folder__b1ggvj65v9r5g7chn8b6`
- Cluster: `production`
- Service: `movie-time`

### Дашборд и оповещения

В Monium создан дашборд с графиками количества HTTP-запросов,
времени ответа и ошибок HTTP 5xx.

Создан алерт `HTTP 5xx errors`:
- условие срабатывания: значение метрики больше нуля;
- окно оценки: 5 минут;
- критичность: Critical;
- канал уведомлений: `movie-time-notifications`;
- способ доставки: Cloud email.

Работа алерта и доставка email проверены тестовой метрикой HTTP 500.
Получение уведомления подтверждено.

Дашборд, алерт и канал уведомлений настраиваются непосредственно
в Monium и не входят в состав файлов репозитория.

Для проверки приложения и мониторинга:

```sh
docker compose ps
docker logs --since 15m movie-time-web
curl -I http://127.0.0.1:8000/

```
