import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        self.conn = psycopg2.connect(
            host=os.getenv("FSTR_DB_HOST"),
            port=os.getenv("FSTR_DB_PORT"),
            user=os.getenv("FSTR_DB_LOGIN"),
            password=os.getenv("FSTR_DB_PASS"),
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

    def close(self):
        self.conn.close()