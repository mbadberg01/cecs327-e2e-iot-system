#libraries
import psycopg 
from psycopg.rows import dict_row


class DatabaseClient:
	def __init__(self, db_url):
		self.database_url = db_url

	def query(self, sql, params=None):
		with psycopg.connect(self.database_url, row_factory=dict_row, connect_timeout=5) as db_connection:
			with db_connection.cursor() as cursor:
				cursor.execute(sql, params)
				return cursor.fetchall()

