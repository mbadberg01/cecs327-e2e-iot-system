# libraries
import json
import os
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

DB_CONFIG_NAME = "db-config.json"

def try_generate_config():
	try:
		with open(DB_CONFIG_NAME, "xt") as file:
			file.write(json.dumps( { "local_url": "", "remote_url": "", "cutoff_timestamp": 0}, indent=4))
	except:
		print("Could not make config.\nThe program will now exit.")
		exit(1)


def get_config():
	try:
		with open(DB_CONFIG_NAME, "rt") as file:
			tmp = json.load(file);
			
			if not tmp:
				print("Error when loading config. It was None.")
				exit(2)
			return tmp
	except FileNotFoundError:
		print("No database configuration - GENERATING...")
		try_generate_config()
		print("Success. The program will now exit.")
		exit(2)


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


def get_average_moisture(packet_data):
	print("unimplemented")


def get_average_water_consumption(packet_data):
	print("unimplemented")


def get_difference_electricity(packet_data):
	print("unimplemented")


QUERIES_MAPPINGS = { queries.avgMoisture: get_average_moisture,
	queries.avgWawaConsump: get_average_water_consumption,
	queries.diffElecUse: get_difference_electricity
}


def main():
	print("-- Initializing Server --")
	
	# build DB
	print("> Loading config...")
	config = get_config()
	local_db = DatabaseClient(config["local_url"])
	remote_db = DatabaseClient(config["remote_url"])
	cutoff_timestamp = int(config["cutoff_timestamp"])
	
	# tests the connections by running a random query then doing nothing with it .-.
	print("> Testing database connections...")
	try:
		print("> Querying local...")
		local_db.query("SELECT CURRENT_DATE;")
		
		#print("> Querying remote...")
		#remote_db.query("SELECT CURRENT_DATE;")
	except psycopg.errors.ConnectionTimeout as ctex:
		print(f"Could not establish a connection. {ctex}\n\nThe program will now exit.")
		exit(3)
	print("> SUCCESS!\n>>> Server can be initialized...\n\n")
	
	# Main Server Loop .-.
	try:
		server_port = ip_utils.get_port_loop()
		with ip_utils.socket.socket(ip_utils.socket.AF_INET, ip_utils.socket.SOCK_STREAM) as tcp_socket:
			tcp_socket.bind(("0.0.0.0", server_port))
			tcp_socket.listen(5)
			print(f"> Server bound to port {server_port}.")
			while True:
				client_socket, client_addr = tcp_socket.accept()
				
				with client_socket:
					while True:
						incoming_data = client_socket.recv(ip_utils.MAX_PACKET_SIZE)
						
						if not incoming_data:
							break
						
						msg = incoming_data.decode("utf-8")
						
						# BEGIN - DEBUG
						print(f"Server: received remote message \"{msg}\".")
						# END - DEBUG
						
						if not msg in QUERIES_MAPPINGS:
							print(f'Unknown message "{msg}" received.')
							resp = { "status": 404, "error": f'Unknown message "{msg}" received.' }
							packet_data.sendall((json.dumps(resp) + '\n').encode("utf-8"))
							continue
						# otherwise...
						QUERIES_MAPPINGS[msg](packet_data) # + other necessary info IG?
					
						#response = msg.upper()
						#packet_data.sendall(response.encode("utf-8"))
	except KeyboardInterrupt:
		print("\nServer - KeyboardInterrupt: Stopping server.")
	except Exception as ex:
		print(f"\nServer - Unhandled: {ex}")
	finally:
		print("\nServer: Finished.")

	# Our story ends here.
	input("Press 'Enter' to exit.")


if __name__ == "__main__":
	main()
