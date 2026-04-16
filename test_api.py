import unittest

from fastapi import HTTPException

import main


TEST_PAYLOAD = {
    "beauty_title": "пер.",
    "title": "Тестовый перевал",
    "other_titles": "Альтернативное название",
    "connect": "связка маршрутов",
    "add_time": "2024-04-16 10:00:00",
    "user": {
        "email": "tourist@example.com",
        "fam": "Иванов",
        "name": "Иван",
        "otc": "Иванович",
        "phone": "+79990000000",
    },
    "coords": {
        "latitude": "45.12345",
        "longitude": "7.54321",
        "height": 2500,
    },
    "level": {
        "winter": "1A",
        "summer": "1B",
        "autumn": "",
        "spring": "",
    },
    "images": [
        {
            "data": "https://example.com/image-1.jpg",
            "title": "Вид на перевал",
        }
    ],
}


class FakeDatabase:
    def __init__(self):
        self.payload = TEST_PAYLOAD.copy()

    def add_pereval(self, data):
        self.payload = data
        return 1

    def get_pereval_by_id(self, pereval_id):
        if pereval_id != 1:
            return None
        return {
            "id": 1,
            "status": "new",
            **self.payload,
        }

    def update_pereval(self, pereval_id, data):
        if pereval_id != 1:
            return {"state": 0, "message": "Запись с указанным id не найдена."}
        self.payload = data
        return {"state": 1, "message": None}

    def get_perevals_by_email(self, email):
        if email != self.payload["user"]["email"]:
            return []
        return [
            {
                "id": 1,
                "status": "new",
                **self.payload,
            }
        ]


class PerevalApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        main.db = FakeDatabase()

    def test_post_submit_data(self):
        response = main.submit_data(main.SubmitData(**TEST_PAYLOAD))

        self.assertEqual(response["status"], 200)
        self.assertEqual(response["id"], 1)

    def test_get_submit_data_by_id(self):
        response = main.get_submit_data(1)

        self.assertEqual(response["id"], 1)
        self.assertEqual(response["status"], "new")

    def test_patch_submit_data(self):
        updated_payload = {
            **TEST_PAYLOAD,
            "title": "Обновленный перевал",
            "coords": {
                "latitude": "46.00000",
                "longitude": "8.00000",
                "height": 2600,
            },
        }

        response = main.update_submit_data(1, main.SubmitData(**updated_payload))

        self.assertEqual(response, {"state": 1, "message": None})

        get_response = main.get_submit_data(1)
        self.assertEqual(get_response["title"], "Обновленный перевал")
        self.assertEqual(get_response["coords"]["height"], 2600)

    def test_get_submit_data_by_email(self):
        response = main.get_user_submit_data("tourist@example.com")

        self.assertEqual(len(response), 1)
        self.assertEqual(response[0]["user"]["email"], "tourist@example.com")

    def test_get_missing_submit_data(self):
        with self.assertRaises(HTTPException) as context:
            main.get_submit_data(999)
        self.assertEqual(context.exception.status_code, 404)
        self.assertEqual(context.exception.detail, "Запись не найдена")


if __name__ == "__main__":
    unittest.main()
