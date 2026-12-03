# libraries
from datetime import datetime, timedelta, timezone
import asyncio
import json
import psycopg
import selectors

# ours
from database_client import DatabaseClient
import sql_queries as sql
import device_metadata



class QueryService:
	def __init__(self, db_cfg):
		self.local_db = DatabaseClient(db_cfg["local_url"])
		self.remote_db = DatabaseClient(db_cfg["remote_url"])
		#self.cutoff_timestamp = int(db_cfg["cutoff_timestamp"]) # this went usued


	def test_connections(self):
		print("\n***** QueryService: Database Connection Test *****")
		try:
			print("> Querying local...")
			self.local_db.query("SELECT CURRENT_DATE;")
			
			print("> Querying remote...")
			self.remote_db.query("SELECT CURRENT_DATE;")
		except psycopg.errors.ConnectionTimeout as ctex:
			print(f"Could not establish a connection. {ctex}\n\nThe program will now exit.")
			exit(3)
		print("> Database connections work.")


	# queries the remote databases asynchronously and returned the combined data [SLOW/ MEMORY INEFFICENT BUT IS WHAT IT IS]
	async def get_combined_data_async(self, query_local, query_remote):
		res_local, res_remote = await asyncio.gather(
			self.local_db.query_async(query_local),
			self.remote_db.query_async(query_remote)
		)

		combined = res_local + res_remote
		return combined


	# this calls whatever it needs to get the data necessary
	def get_timesplit_db_data(self):
		month_db_data = asyncio.run(self.get_combined_data_async(sql.QUERY_LOCAL_MONTH, sql.QUERY_REMOTE_MONTH),
				loop_factory=lambda: asyncio.SelectorEventLoop(selectors.SelectSelector())) # we need this loopFactory bc Window moment

		# gather up some timestamps for later...
		dt_now = datetime.now(timezone.utc)
		cutoff_week = dt_now - timedelta(days=7)
		cutoff_hour = dt_now - timedelta(hours=1)

		return {
			"month": month_db_data,
			"week": [row for row in month_db_data if row["createdAt"] >= cutoff_week],
			"hour": [row for row in month_db_data if row["createdAt"] >= cutoff_hour]
		}


	# this will load the timesplits and return the normalized month, week, and the hour containers
	def get_timesplit_normalzied_data(self, db_splits):
		return (
			self.aggregate_normalized_queries(db_splits["month"]),
			self.aggregate_normalized_queries(db_splits["week"]),
			self.aggregate_normalized_queries(db_splits["hour"])
		)


	def calculate_average(self, data, sensor):
		result = {}

		for member, devices in data.items():
			result[member] = {}

			for device, readings in devices.items():
				values = readings.get(sensor)

				if not values:
					continue
				result[member][device] = sum(values) / len(values)

		return result


	def get_average_moisture(self):
		(month, week, hour) = self.get_timesplit_normalzied_data(self.get_timesplit_db_data()) # these are already normalized
		(avgMonth, avgWeek, avgHour) = (
			self.calculate_average(month, "moisture"),
			self.calculate_average(week, "moisture"),
			self.calculate_average(hour, "moisture")
		)

		# I thought these all would be subsets but actually I am trolling... oh well
		tmp = {}
		for member in avgMonth:
			tmp[member] = {}

			for device in avgMonth[member]:
				tmp[member][device] = {}
				tmp[member][device]["month"] = avgMonth[member][device]
				tmp[member][device]["week"] = avgWeek[member].get(device)
				tmp[member][device]["hour"] = avgHour[member].get(device)

		tmp["unit"] = "%RH"
		tmp["timestamp"] = datetime.now(timezone.utc).isoformat()
		return tmp


	def get_average_water_consumption(self):
		(month, week, hour) = self.get_timesplit_normalzied_data(self.get_timesplit_db_data()) # these are already normalized
		(avgMonth, avgWeek, avgHour) = (
			self.calculate_average(month, "water"),
			self.calculate_average(week, "water"),
			self.calculate_average(hour, "water")
		)

		# I thought these all would be subsets but actually I am trolling... oh well
		tmp = {}
		for member in avgMonth:
			tmp[member] = {}

			for device in avgMonth[member]:
				tmp[member][device] = {}
				tmp[member][device]["month"] = avgMonth[member][device]
				tmp[member][device]["week"] = avgWeek[member].get(device)
				tmp[member][device]["hour"] = avgHour[member].get(device)

		tmp["unit"] = "gal"
		tmp["timestamp"] = datetime.now(timezone.utc).isoformat()
		return tmp


	# iterates through the devices owned by each member. averages readings over a 24hr period. assumtpions documented below.
	def calculate_total_electricity(self, data):
		totals = {}

		for member, devices in data.items():
			total_kwh = 0.0

			for iot_device, iot_sensors in devices.items():
				amps = iot_sensors.get("amps")

				if not amps:
					continue

				avg_amps = sum(amps) / len(amps)

				# watts (W) = [voltage (V) * amps (A)]  |  kWh = [(watts * hours) / 1000]
				# *** assuming V=120 && averaging amps is fine for the period ***
				total_kwh += (120 * avg_amps * 24) / 1000
			totals[member] = total_kwh
		return totals


	def get_difference_electricity(self):
		raw_db_24hr = asyncio.run(self.get_combined_data_async(sql.QUERY_LOCAL_24HR, sql.QUERY_REMOTE_24HR),
				loop_factory=lambda: asyncio.SelectorEventLoop(selectors.SelectSelector())) # we need this loopFactory bc Window moment

		totals = self.calculate_total_electricity(self.aggregate_normalized_queries(raw_db_24hr))

		if totals["member_a"] == totals["member_b"]:
			biggest_consumer_name = "tie"
		else:
			biggest_consumer_name = max(totals.keys(), key=totals.get)

		return {
			"member_a": totals["member_a"],
			"member_b": totals["member_b"],
			"higher": biggest_consumer_name,
			"diff": abs(totals["member_a"] - totals["member_b"]),
			"unit": "kWh",
			"timestamp": datetime.now(timezone.utc).isoformat()
		}


	@staticmethod
	def get_normalized_json(p_json):
		normalized = {}
		for key, value in p_json.items():
			if key not in device_metadata.SENSOR_MAPPINGS:
				continue
			
			try:
				normalized[device_metadata.SENSOR_MAPPINGS[key]] = float(value) # so will do something like <normalized["moisture"] = 40.2>
			except (TypeError, ValueError):
				print("Umm there was a value error... These aren't all floats?")
				continue
			except Exception as ex:
				print(f"Unhandled: {ex}")
		return normalized


	# this is a WIP for how to handle the stats... we'll see how this goes, I guess?
	@staticmethod
	def aggregate_normalized_queries(rows):
		stats = {"member_a": {}, "member_b": {}}

		for entry in rows:
			le_json = entry["payload"] # this is a constant so like

			if not le_json:
				continue

			if isinstance(le_json, str):
				le_json = json.loads(le_json)

			member = None
			device_name = None
			asset_uid = le_json["asset_uid"]
			if asset_uid in device_metadata.MEMBER_A_DEVICES:
				member = "member_a"
				device_name = device_metadata.MEMBER_A_DEVICES[asset_uid]
			elif asset_uid in device_metadata.MEMBER_B_DEVICES:
				member = "member_b"
				device_name = device_metadata.MEMBER_B_DEVICES[asset_uid]
			else:
				continue

			normalized_item = QueryService.get_normalized_json(le_json)
			if not normalized_item:
				continue

			device_stats = stats[member].setdefault(device_name, {})

			for sensor_name, sensor_reading in normalized_item.items():
				device_stats.setdefault(sensor_name, []).append(sensor_reading)
		return stats
