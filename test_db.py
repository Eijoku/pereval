import unittest
from datetime import datetime
from unittest.mock import patch

from db import Database


class FakeCursor:
    def __init__(self, fetchone_results=None, fetchall_results=None):
        self.fetchone_results = list(fetchone_results or [])
        self.fetchall_results = list(fetchall_results or [])
        self.executed = []

    def execute(self, query, params=None):
        self.executed.append((query, params))

    def fetchone(self):
        if self.fetchone_results:
            return self.fetchone_results.pop(0)
        return None

    def fetchall(self):
        if self.fetchall_results:
            return self.fetchall_results.pop(0)
        return []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FakeConnection:
    def __init__(self, cursor_obj):
        self.cursor_obj = cursor_obj

    def cursor(self, cursor_factory=None):
        return self.cursor_obj

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def close(self):
        pass


class DatabaseTests(unittest.TestCase):
    def test_database_uses_env_credentials(self):
        with patch("db.psycopg2.connect") as mock_connect, \
             patch.dict(
                 "db.os.environ",
                 {
                     "FSTR_DB_HOST": "localhost",
                     "FSTR_DB_PORT": "5432",
                     "FSTR_LOGIN": "postgres",
                     "FSTR_PASS": "secret",
                 },
                 clear=False,
             ):
            Database()

        mock_connect.assert_called_once_with(
            host="localhost",
            port="5432",
            user="postgres",
            password="secret",
            dbname="pereval",
        )

    def test_build_pereval_response(self):
        row = {
            "id": 7,
            "beauty_title": "пер.",
            "title": "Пхия",
            "other_titles": "",
            "connect": "",
            "add_time": datetime(2024, 4, 16, 10, 0, 0),
            "status": "new",
            "email": "tourist@example.com",
            "fam": "Иванов",
            "name": "Иван",
            "otc": "Иванович",
            "phone": "+79990000000",
            "latitude": 45.3842,
            "longitude": 7.1525,
            "height": 1200,
            "winter": "",
            "summer": "1A",
            "autumn": "",
            "spring": "",
        }
        database = Database.__new__(Database)

        result = database._build_pereval_response(
            row,
            [{"data": "https://example.com/photo.jpg", "title": "Седловина"}],
        )

        self.assertEqual(result["id"], 7)
        self.assertEqual(result["status"], "new")
        self.assertEqual(result["user"]["email"], "tourist@example.com")
        self.assertEqual(result["coords"]["height"], 1200)
        self.assertEqual(result["images"][0]["title"], "Седловина")

    def test_update_pereval_rejects_non_new_status(self):
        cursor = FakeCursor(
            fetchone_results=[
                {
                    "status": "accepted",
                    "email": "tourist@example.com",
                    "fam": "Иванов",
                    "name": "Иван",
                    "otc": "Иванович",
                    "phone": "+79990000000",
                }
            ]
        )
        database = Database.__new__(Database)
        database.conn = FakeConnection(cursor)

        result = database.update_pereval(
            1,
            {
                "user": {
                    "email": "tourist@example.com",
                    "fam": "Иванов",
                    "name": "Иван",
                    "otc": "Иванович",
                    "phone": "+79990000000",
                },
                "coords": {"latitude": "45.0", "longitude": "7.0", "height": 1000},
                "level": {},
                "images": [],
            },
        )

        self.assertEqual(result["state"], 0)
        self.assertEqual(
            result["message"],
            "Редактирование возможно только для записей со статусом new.",
        )

    def test_update_pereval_rejects_user_field_change(self):
        cursor = FakeCursor(
            fetchone_results=[
                {
                    "status": "new",
                    "email": "tourist@example.com",
                    "fam": "Иванов",
                    "name": "Иван",
                    "otc": "Иванович",
                    "phone": "+79990000000",
                }
            ]
        )
        database = Database.__new__(Database)
        database.conn = FakeConnection(cursor)

        result = database.update_pereval(
            1,
            {
                "user": {
                    "email": "other@example.com",
                    "fam": "Иванов",
                    "name": "Иван",
                    "otc": "Иванович",
                    "phone": "+79990000000",
                },
                "coords": {"latitude": "45.0", "longitude": "7.0", "height": 1000},
                "level": {},
                "images": [],
            },
        )

        self.assertEqual(result, {"state": 0, "message": "Поле user.email нельзя изменять."})


if __name__ == "__main__":
    unittest.main()
