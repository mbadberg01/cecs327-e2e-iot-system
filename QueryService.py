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
	"Fridge_MoistureMeter 1 9aa10389-7abe-44f8-8358-f689561b4267": "moisture",
	
	"Moisture Meter - 1": "moisture",
	"Moisture Meter - 2": "moisture",
	
	
	"Fridge_Ammeter": "amps",
	"Fridge_Ammeter 2 9aa10389-7abe-44f8-8358-f689561b4267": "amps",
	"ACS712 - Dishwasher_Ammeter": "amps",
	
	"Ammeter - 1": "amps",
	"Ammeter - 1 1 c0431128-f037-45e5-9c7f-dcbe287463d3": "amps",
	"Ammeter - 2": "amps",
	
	
	"Fridge_Thermistor": "temperature",
	"Fridge_Thermistor 3 9aa10389-7abe-44f8-8358-f689561b4267": "temperature"
	
	"Thermistor - 2": "temperature",
	"Thermistor - 2 2 c0431128-f037-45e5-9c7f-dcbe287463d3": "temperature",
	
	
	"Float Switch - Dishwasher_Water_Consumption": "water",
	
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
