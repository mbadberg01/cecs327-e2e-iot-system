# libraries
from datetime import datetime, timedelta, timezone
import asyncio
import json
import psycopg
import selectors

# ours
from DatabaseClient import DatabaseClient
import ip_utils
import queries

""" WHEN DID THE MERGE HAPPEN?
In my database: `2026-11-29 03:58:06.217+00` is the createdAt timestamp.
That is where the first item occurred. It has a `payload` with the following 'timestamp': 1795924686

Anything from the remote DB before this is not in **my** local DB
"""


# mine was called **exactly** `IoT_Data_virtual`
QUERY_LOCAL_MONTH = """
SELECT payload, "createdAt"
	FROM public."IoT_Data_virtual"
	WHERE "createdAt" >= NOW() - INTERVAL '1 month'
	ORDER BY "createdAt" DESC;
"""


QUERY_LOCAL_24HR = """
SELECT payload, "createdAt"
	FROM public."IoT_Data_virtual"
	WHERE "createdAt" >= NOW() - INTERVAL '24 hours'
	ORDER BY "createdAt" DESC;
"""


QUERY_LOCAL_ALL_TIME = """
SELECT payload, "createdAt"
	FROM public."IoT_Data_virtual"
	ORDER BY "createdAt" DESC;
"""


# theirs was called **exactly** `IOT_Data_virtual`
QUERY_REMOTE_MONTH = """
SELECT payload, "createdAt"
	FROM public."IOT_Data_virtual"
	WHERE "createdAt" >= NOW() - INTERVAL '1 month'
		AND "createdAt" < '2026-11-29 03:58:06.217+00'
	ORDER BY "createdAt" DESC;
"""


QUERY_REMOTE_24HR = """
SELECT payload, "createdAt"
	FROM public."IOT_Data_virtual"
	WHERE "createdAt" >= NOW() - INTERVAL '24 hours'
		AND "createdAt" < '2026-11-29 03:58:06.217+00'
	ORDER BY "createdAt" DESC;
"""


QUERY_REMOTE_ALL_TIME = """
SELECT payload, "createdAt"
	FROM public."IOT_Data_virtual"
	WHERE "createdAt" < '2026-11-29 03:58:06.217+00'
	ORDER BY "createdAt" DESC;
"""


# add any other mappings here
SENSOR_MAPPINGS = {
	"Fridge_MoistureMeter": "moisture",
	"Fridge_MoistureMeter 1 9aa10389-7abe-44f8-8358-f689561b4267": "moisture",
	
	"Fridge_Ammeter": "amps",
	"Fridge_Ammeter 2 9aa10389-7abe-44f8-8358-f689561b4267": "amps",
	"ACS712 - Dishwasher_Ammeter": "amps",
	
	"Fridge_Thermistor": "temperature",
	"Fridge_Thermistor 3 9aa10389-7abe-44f8-8358-f689561b4267": "temperature",
	
	"Float Switch - Dishwasher_Water_Consumption": "water",



	"Moisture Meter - 1": "moisture",
	"Moisture Meter - 2": "moisture",
	
	"Ammeter - 1": "amps",
	"Ammeter - 1 1 c0431128-f037-45e5-9c7f-dcbe287463d3": "amps",
	"Ammeter - 2": "amps",
	
	"Thermistor - 2": "temperature",
	"Thermistor - 2 2 c0431128-f037-45e5-9c7f-dcbe287463d3": "temperature",
	
	"Water Consumption Sensor - 1": "water",
}


# Device UUIDs owned by MemberA [Not sensitive, methinks?]
MEMBER_A_DEVICES = {
	"cta-ocd-gr9-hdt": "smart-fridge-1",
	"83c68f72-f6ed-4384-ac0c-d0c7c0ca3ef2": "smart-fridge-2",
	"a6a-1bz-6jj-dw3": "smart-dishwasher-1"
}


# Device UUIDs owned by MemberB [Not sensitive, methinks?]
MEMBER_B_DEVICES = {
	"c1o-lt9-8ds-g97": "smart-fridge-1",
	"cdefe9d6-5ffb-49ba-b35f-95690cf6afaa": "smart-fridge-2",
	"58g-om1-03l-g0l": "smart-dishwasher-1"
}

class QueryService:
	def __init__(self, db_cfg):
		self.local_db = DatabaseClient(db_cfg["local_url"])
		self.remote_db = DatabaseClient(db_cfg["remote_url"])
		self.cutoff_timestamp = int(db_cfg["cutoff_timestamp"])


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


	# [TEMPORARY DO NOT USE UNLESS YOU KNOW WHAT YOU ARE DOING]
	def test_normalization_then_dump(self):
		print("\n***** QueryService: Queries Test *****")
		try:
			print("> Querying local...")
			result = self.local_db.query(QUERY_LOCAL_MONTH)
			print("> SUCCESS")
			
			print("Normalizing data...")
			aggregation = self.aggregate_normalized_queries(result)
			print("> SUCCESS")
			
			print("dumping...")
			with open("DUMP_local-db.json", "wt") as file:
				file.write(json.dumps(aggregation, indent=4))
			print("> SUCCESS")
			
			
			# REMOTE
			print("\n> Querying remote...")
			result = self.remote_db.query(QUERY_REMOTE_MONTH)
			print("> SUCCESS")
			
			print("Normalizing data...")
			aggregation = self.aggregate_normalized_queries(result)
			print("> SUCCESS")
			
			print("dumping...")
			with open("DUMP_remote-db.json", "wt") as file:
				file.write(json.dumps(aggregation, indent=4))
			print("> SUCCESS")
		except psycopg.errors.ConnectionTimeout as ctex:
			print(f"Could not establish a connection. {ctex}\n\nThe program will now exit.")
			exit(4)
		print("> This test passed without exceptions.")


	# [TEMPORARY DO NOT USE UNLESS YOU KNOW WHAT YOU ARE DOING]
	def test_async_then_dump(self):
		print("\n***** QueryService: Queries Test *****")
		try:
			print("\n> Querying both...")
			result = asyncio.run(self.get_combined_data_async(QUERY_LOCAL_MONTH, QUERY_REMOTE_MONTH),
				loop_factory=lambda: asyncio.SelectorEventLoop(selectors.SelectSelector()))
			print("> SUCCESS")
			
			print("> Trying to aggregate...")
			aggregation = self.aggregate_normalized_queries(result)
			print("> SUCCESS")
			
			print("> Trying to dump...")
			with open("DUMP_combined-data.json", "wt") as file:
				file.write(json.dumps(aggregation, indent=4))
			print("> SUCCESS")
		except psycopg.errors.ConnectionTimeout as ctex:
			print(f"Could not establish a connection. {ctex}\n\nThe program will now exit.")
			exit(4)
		print("> This test passed without exceptions.")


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
		month_db_data = asyncio.run(self.get_combined_data_async(QUERY_LOCAL_MONTH, QUERY_REMOTE_MONTH),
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
		raw_db_24hr = asyncio.run(self.get_combined_data_async(QUERY_LOCAL_24HR, QUERY_REMOTE_24HR),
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
			if key not in SENSOR_MAPPINGS:
				continue
			
			try:
				normalized[SENSOR_MAPPINGS[key]] = float(value) # so will do something like <normalized["moisture"] = 40.2>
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
			if asset_uid in MEMBER_A_DEVICES:
				member = "member_a"
				device_name = MEMBER_A_DEVICES[asset_uid]
			elif asset_uid in MEMBER_B_DEVICES:
				member = "member_b"
				device_name = MEMBER_B_DEVICES[asset_uid]
			else:
				continue

			normalized_item = QueryService.get_normalized_json(le_json)
			if not normalized_item:
				continue

			device_stats = stats[member].setdefault(device_name, {})

			for sensor_name, sensor_reading in normalized_item.items():
				device_stats.setdefault(sensor_name, []).append(sensor_reading)
		return stats
