import os
import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

database_url = os.getenv("DATABASE_URL")

if not database_url:
    raise RuntimeError("DATABASE_URL was not found in the .env file")


def get_iot_data(limit=100):
    with psycopg.connect(
        database_url,
        row_factory=dict_row,
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                'SELECT * FROM public."IOT_Data_virtual" LIMIT %s',
                (limit,),
            )

            return cursor.fetchall()


if __name__ == "__main__":
    rows = get_iot_data()

    for row in rows:
        print(row)
