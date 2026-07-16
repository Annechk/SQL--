#!/usr/bin/env python3

import os
import re
import sys

import psycopg2
import psycopg2.extras
from dotenv import load_dotenv
from tabulate import tabulate

def strip_sql_comments(sql: str) -> str:
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    sql = re.sub(r"--.*?(\n|$)", " ", sql)
    return sql


def is_select_only(sql: str) -> bool:
    cleaned = strip_sql_comments(sql).strip()

    if not cleaned:
        return False

    if not re.match(r"^\(*\s*select\b", cleaned, flags=re.IGNORECASE):
        return False

    parts = [p.strip() for p in cleaned.split(";")]
    parts = [p for p in parts if p]

    if len(parts) > 1:
        return False

    forbidden = r"\b(insert|update|delete|drop|alter|truncate|grant|revoke|create)\b"
    if re.search(forbidden, cleaned, flags=re.IGNORECASE):
        return False

    return True


def ensure_limit(sql: str, default_limit: int = 5) -> str:
    cleaned = sql.strip()

    has_semicolon = cleaned.endswith(";")
    if has_semicolon:
        cleaned = cleaned[:-1].rstrip()

    if re.search(r"\blimit\s+\d+\b", cleaned, flags=re.IGNORECASE):
        result = cleaned
    else:
        result = f"{cleaned} LIMIT {default_limit}"

    if has_semicolon:
        result += ";"

    return result

def get_connection():
    """Создаёт подключение к PostgreSQL, используя переменные из .env."""
    load_dotenv()

    required = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "В .env отсутствуют обязательные переменные: " + ", ".join(missing)
        )

    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=5,
    )


def run_query(conn, sql: str):
    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute(sql)
        rows = cur.fetchall()
        headers = list(rows[0].keys()) if rows else (
            [desc[0] for desc in cur.description] if cur.description else []
        )
        data = [list(row.values()) for row in rows]
        return headers, data


def print_result(headers, rows):
    if not rows:
        print("Запрос выполнен успешно. Результат пуст (0 строк).")
        return
    print(tabulate(rows, headers=headers, tablefmt="grid"))
    print(f"\nВсего строк: {len(rows)}")

def main():
    user_sql = input("Введите SQL-запрос: ").strip()

    if not user_sql:
        print("Ошибка: пустой запрос")
        sys.exit(1)

    if not is_select_only(user_sql):
        print("Ошибка: разрешены только SELECT-запросы")
        sys.exit(1)

    final_sql = ensure_limit(user_sql)

    try:
        conn = get_connection()
    except RuntimeError as e:
        print(f"Ошибка конфигурации: {e}")
        sys.exit(1)
    except psycopg2.OperationalError as e:
        print(f"Ошибка подключения к базе данных: {e}")
        sys.exit(1)

    try:
        headers, rows = run_query(conn, final_sql)
        print_result(headers, rows)
    except psycopg2.Error as e:
        print(f"Ошибка выполнения запроса: {e}")
        sys.exit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
