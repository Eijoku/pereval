import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        self.conn = psycopg2.connect(
            host=os.getenv("FSTR_DB_HOST"),
            port=os.getenv("FSTR_DB_PORT"),
            user=os.getenv("FSTR_LOGIN") or os.getenv("FSTR_DB_LOGIN"),
            password=os.getenv("FSTR_PASS") or os.getenv("FSTR_DB_PASS"),
            dbname="pereval"
        )

    def get_or_create_user(self, cur, user_data):
        cur.execute(
            "SELECT id FROM users WHERE email = %s",
            (user_data['email'],)
        )
        result = cur.fetchone()

        if result:
            return result[0]

        cur.execute("""
            INSERT INTO users (email, fam, name, otc, phone)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
        """, (
            user_data['email'],
            user_data['fam'],
            user_data['name'],
            user_data.get('otc'),
            user_data['phone']
        ))

        return cur.fetchone()[0]

    def add_pereval(self, data):
        try:
            with self.conn:
                with self.conn.cursor() as cur:

                    # 1. пользователь
                    user_id = self.get_or_create_user(cur, data['user'])

                    # 2. перевал
                    cur.execute("""
                        INSERT INTO pereval (
                            beauty_title, title, other_titles, connect,
                            add_time, user_id,
                            latitude, longitude, height, status
                        )
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'new')
                        RETURNING id
                    """, (
                        data.get('beauty_title'),
                        data.get('title'),
                        data.get('other_titles'),
                        data.get('connect'),
                        data.get('add_time'),
                        user_id,
                        float(data['coords']['latitude']),
                        float(data['coords']['longitude']),
                        int(data['coords']['height'])
                    ))

                    pereval_id = cur.fetchone()[0]

                    # 3. level
                    level = data.get('level', {})
                    cur.execute("""
                        INSERT INTO level (pereval_id, winter, summer, autumn, spring)
                        VALUES (%s,%s,%s,%s,%s)
                    """, (
                        pereval_id,
                        level.get('winter'),
                        level.get('summer'),
                        level.get('autumn'),
                        level.get('spring')
                    ))

                    # 4. images
                    for img in data.get('images', []):
                        cur.execute("""
                            INSERT INTO images (pereval_id, data, title)
                            VALUES (%s,%s,%s)
                        """, (
                            pereval_id,
                            img.get('data'),
                            img.get('title')
                        ))

                    return pereval_id

        except Exception as e:
            # rollback произойдёт автоматически из-за with self.conn
            raise Exception(f"Ошибка при добавлении перевала: {e}")

    def _build_pereval_response(self, row, images):
        return {
            "id": row["id"],
            "beauty_title": row["beauty_title"],
            "title": row["title"],
            "other_titles": row["other_titles"],
            "connect": row["connect"],
            "add_time": row["add_time"].isoformat() if row["add_time"] else None,
            "status": row["status"],
            "user": {
                "email": row["email"],
                "fam": row["fam"],
                "name": row["name"],
                "otc": row["otc"],
                "phone": row["phone"],
            },
            "coords": {
                "latitude": str(row["latitude"]),
                "longitude": str(row["longitude"]),
                "height": row["height"],
            },
            "level": {
                "winter": row["winter"] or "",
                "summer": row["summer"] or "",
                "autumn": row["autumn"] or "",
                "spring": row["spring"] or "",
            },
            "images": images,
        }

    def get_pereval_by_id(self, pereval_id):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT
                    p.id, p.beauty_title, p.title, p.other_titles, p.connect,
                    p.add_time, p.latitude, p.longitude, p.height, p.status,
                    u.email, u.fam, u.name, u.otc, u.phone,
                    l.winter, l.summer, l.autumn, l.spring
                FROM pereval p
                JOIN users u ON u.id = p.user_id
                LEFT JOIN level l ON l.pereval_id = p.id
                WHERE p.id = %s
            """, (pereval_id,))
            row = cur.fetchone()

            if not row:
                return None

            cur.execute("""
                SELECT data, title
                FROM images
                WHERE pereval_id = %s
                ORDER BY id
            """, (pereval_id,))
            images = [dict(image) for image in cur.fetchall()]

        return self._build_pereval_response(row, images)

    def get_perevals_by_email(self, email):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT p.id
                FROM pereval p
                JOIN users u ON u.id = p.user_id
                WHERE u.email = %s
                ORDER BY p.id
            """, (email,))
            pereval_ids = [row["id"] for row in cur.fetchall()]

        return [self.get_pereval_by_id(pereval_id) for pereval_id in pereval_ids]

    def update_pereval(self, pereval_id, data):
        try:
            with self.conn:
                with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute("""
                        SELECT
                            p.status,
                            u.email, u.fam, u.name, u.otc, u.phone
                        FROM pereval p
                        JOIN users u ON u.id = p.user_id
                        WHERE p.id = %s
                    """, (pereval_id,))
                    current = cur.fetchone()

                    if not current:
                        return {
                            "state": 0,
                            "message": "Запись с указанным id не найдена."
                        }

                    if current["status"] != "new":
                        return {
                            "state": 0,
                            "message": "Редактирование возможно только для записей со статусом new."
                        }

                    immutable_user_fields = ("email", "fam", "name", "otc", "phone")
                    for field in immutable_user_fields:
                        incoming_value = data["user"].get(field)
                        current_value = current[field]
                        if incoming_value != current_value:
                            return {
                                "state": 0,
                                "message": f"Поле user.{field} нельзя изменять."
                            }

                    cur.execute("""
                        UPDATE pereval
                        SET
                            beauty_title = %s,
                            title = %s,
                            other_titles = %s,
                            connect = %s,
                            add_time = %s,
                            latitude = %s,
                            longitude = %s,
                            height = %s
                        WHERE id = %s
                    """, (
                        data.get("beauty_title"),
                        data.get("title"),
                        data.get("other_titles"),
                        data.get("connect"),
                        data.get("add_time"),
                        float(data["coords"]["latitude"]),
                        float(data["coords"]["longitude"]),
                        int(data["coords"]["height"]),
                        pereval_id
                    ))

                    level = data.get("level", {})
                    cur.execute("""
                        UPDATE level
                        SET
                            winter = %s,
                            summer = %s,
                            autumn = %s,
                            spring = %s
                        WHERE pereval_id = %s
                    """, (
                        level.get("winter"),
                        level.get("summer"),
                        level.get("autumn"),
                        level.get("spring"),
                        pereval_id
                    ))

                    cur.execute("DELETE FROM images WHERE pereval_id = %s", (pereval_id,))
                    for img in data.get("images", []):
                        cur.execute("""
                            INSERT INTO images (pereval_id, data, title)
                            VALUES (%s, %s, %s)
                        """, (
                            pereval_id,
                            img.get("data"),
                            img.get("title")
                        ))

                    return {
                        "state": 1,
                        "message": None
                    }

        except Exception as e:
            return {
                "state": 0,
                "message": f"Ошибка при обновлении перевала: {e}"
            }

    def close(self):
        self.conn.close()
