#libraries
import psycopg 
from psycopg.rows import dict_row


class DatabaseClient:
	def __init__(self, db_url):
		self.database_url = db_url


    # query the linked database synchronously
	def query(self, sql, params=None):
		with psycopg.connect(self.database_url, row_factory=dict_row, connect_timeout=5) as db_connection:
			with db_connection.cursor() as cursor:
				cursor.execute(sql, params)
				return cursor.fetchall()


	# query the linked database asynchronously
	async def query_async(self, sql, params=None):
		async with await psycopg.AsyncConnection.connect(self.database_url, row_factory=dict_row, connect_timeout=5) as db_connection:
			async with db_connection.cursor() as cursor:
				await cursor.execute(sql, params)
				return await cursor.fetchall()
