# libraries
import json
import psycopg

# ours
from DatabaseClient import DatabaseClient
import ip_utils
import queries


# add any other mappings here
SENSOR_MAPPINGS = {
	"Fridge_MoistureMeter": "moisture",
	"Fridge_MoistureMeter 1 UUID_1": "moisture",
	
	"Fridge_Ammeter": "amps",
	"Fridge_Ammeter 2 UUID_1": "amps",
	
	"Fridge_Thermistor": "temperature",
	"Fridge_Thermistor 3 UUID_1": "temperature"
}


# Device UUIDs owned by MemberA [Not sensitive, methinks?]
MEMBER_A_DEVICES = {
	"UUID1": "device-name-here",
	"UUID2": "device-name-here",
	"UUID3": "device-name-here"
}


# Device UUIDs owned by MemberB [Not sensitive, methinks?]
MEMBER_B_DEVICES = {
	"UUID1": "device-name-here",
	"UUID2": "device-name-here",
	"UUID3": "device-name-here"
}

class QueryService:
	def __init__(self, db_cfg):
		self.local_db = DatabaseClient(db_cfg["local_url"])
		self.remote_db = DatabaseClient(db_cfg["remote_url"])
		self.cutoff_timestamp = int(db_cfg["cutoff_timestamp"])


	def test_connections(self):
		print("\n***** Testing Database Connections *****")
		try:
			print("> Querying local...")
			self.local_db.query("SELECT CURRENT_DATE;")
			
			#print("> Querying remote...")
			#remote_db.query("SELECT CURRENT_DATE;")
		except psycopg.errors.ConnectionTimeout as ctex:
			print(f"Could not establish a connection. {ctex}\n\nThe program will now exit.")
			exit(3)
		print("> Database connections work.")


	def get_average_moisture(self):
		print("unimplemented")


	def get_average_water_consumption(self):
		print("unimplemented")


	def get_difference_electricity(self):
		print("unimplemented")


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
				print("DEBUG: had to fix the json bc it was just text .-.")

			member = None
			device_name = None
			asset_uid = le_json["asset_uid"]
			if asset_uid in MEMBER_A_DEVICES:
				member = "member_a"
				device_name = MEMBER_A_DEVICES[asset_uid]
			elif asset_uid in MEMBER_B_DEVICES:
				member = "member_b"
				device_name = MEMBER_B_DEVICES[asset_uid]
			# TODO: remove this when done debugging
			else:
				print(f"Device '{asset_uid}' is not tracked. Is this intentional?")
				continue

			normalized_item = get_normalized_json(le_json)
			stats[member].setdefault(device_name, []).append(normalized_item)
		return stats
