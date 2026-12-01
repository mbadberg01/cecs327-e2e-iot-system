# libraries we may or may not be missing
from datetime import datetime, timedelta, timezone
import asyncio
import json
import psycopg
import selectors
import unittest

# ours, whatever we need to import
import server
from QueryService import QueryService, QUERY_LOCAL_MONTH, QUERY_REMOTE_MONTH


class TestQueryService(unittest.TestCase):

	def setUp(self):
		config = server.get_config()
		self.query_service = QueryService(config)


	def test_get_difference_electricity(self):
		result = self.query_service.get_difference_electricity()

		self.assertIsNotNone(result)
		print(result)


	# this was for testing async querying
	def test_async_querying(self):
		print("\n***** QS: Async Batch Queries *****")
		try:
			print("> Run Simultaneous")
			result = asyncio.run(self.query_service.get_combined_data_async(QUERY_LOCAL_MONTH, QUERY_REMOTE_MONTH),
				loop_factory=lambda: asyncio.SelectorEventLoop(selectors.SelectSelector()))
			print("> SUCCESS")

			self.assertIsNotNone(result)


			print("> Trying to aggregate...")
			aggregation = self.query_service.aggregate_normalized_queries(result)
			print("> SUCCESS")

			self.assertIsNotNone(aggregation)


			print("> Trying to dump...")
			if self.should_dump:
				with open("DUMP_combined-data.json", "wt") as file:
					file.write(json.dumps(aggregation, indent=4))
			print("> SUCCESS")
		except psycopg.errors.ConnectionTimeout as ctex:
			pytest.fail(f"Could not establish a connection. {ctex}\n\nThe program will now exit.")


	# this was for testing the normalization functionality
	def test_normalization(self):
		print("\n***** QS: Normalize DB Rows *****")
		try:
			print("Local...")
			result = self.query_service.local_db.query(QUERY_LOCAL_MONTH)
			aggregation = self.query_service.aggregate_normalized_queries(result)

			if self.should_dump:
				print("dumping...")
				with open("DUMP_local-db.json", "wt") as file:
					file.write(json.dumps(aggregation, indent=4))
			print("> SUCCESS")


			print("Remote...")
			result = self.query_service.remote_db.query(QUERY_REMOTE_MONTH)
			aggregation = self.query_service.aggregate_normalized_queries(result)
			print("> SUCCESS")

			if self.should_dump:
				print("dumping...")
				with open("DUMP_remote-db.json", "wt") as file:
					file.write(json.dumps(aggregation, indent=4))
		except psycopg.errors.ConnectionTimeout as ctex:
			pytest.fail(f"Could not establish a connection. {ctex}\n\nThe program will now exit.")


if __name__ == "__main__":
	unittest.main()
