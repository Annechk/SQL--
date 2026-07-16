# Безопасный SQL Runner

Консольный скрипт для PostgreSQL: принимает SQL, разрешает только SELECT,
если нет LIMIT — добавляет LIMIT 5, выводит результат таблицей.

## Установка

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Заполнить `.env` своими данными для подключения к PostgreSQL.

## Запуск

```bash
python main.py
```

Пример:
```
Введите SQL-запрос: SELECT * FROM students
```

При запросах кроме SELECT — вывод: `Ошибка: разрешены только SELECT-запросы`.

## Структура

- `main.py` — скрипт
- `requirements.txt` — зависимости
- `.env.example` — пример конфигурации
