# libraries
import json
import socket
from datetime import datetime
from zoneinfo import ZoneInfo

# ours
import network_utils
import protocol


# time (in seconds) to wait before timing out
TIME_OUT_SECONDS = 12


# converts a datetime to Pacifist Standard Time
def to_pacific(dt):
	if isinstance(dt, str):
		dt = datetime.fromisoformat(dt)
	return dt.astimezone(ZoneInfo("America/Los_Angeles")).isoformat()


# helper to display the information for [average <sensor-name> packets] as they're pretty much the same.
def helper_display_average(payload, title):
	print("\n\nAverage Moisture Readings:")
	print(f"> Prepared: {to_pacific(payload['timestamp'])}")

	unit = payload["unit"]
	for member in payload:
		if member in ("unit", "timestamp"):
			continue
	
		print(f"\n--= {member} =--")
		for device, readings in sorted(payload[member].items()): # this just keeps the keys in order .-.
			print(f"* {device}:")

			for key, value in readings.items():
				if value is None:
					print(f" › {key}: No data")
				else:
					print(f" › {key}: {value:.3f} ({unit})")


# takes fridge-moisture-payload data and displays it.
def display_moisture_averages(payload):
	helper_display_average(payload, "Average Moisture")


# takes water-consumption-payload data and displays it.
def display_water_consumption(payload):
	helper_display_average(payload, "Average Water Consumption")


# takes house-electricity-difference-payload and displays it to the user.
def display_electricity_differences(payload):
	print("\n\nElectricity Comparison:")
	print(f"> Prepared: {to_pacific(payload['timestamp'])}")
	print(f" › Member A: {payload['member_a']:.3f} {payload['unit']}")
	print(f" › Member B: {payload['member_b']:.3f} {payload['unit']}")
	print(f" › Highest Consumer: {payload['higher']}")
	print(f" › Difference in Use: {payload['diff']:.3f} {payload['unit']}")


# map for valid menu option queries... kinda weird use to then go into the CLIENT_QUERY_HANDLES but eh
MENU_QUERY_OPTIONS = {
	"1": protocol.QUERY_AVERAGE_MOISTURE,
	"2": protocol.QUERY_AVERAGE_WATER,
	"3": protocol.QUERY_DIFF_ELECTRIC_CONSUMPTION,
}


# map for a protocol.QUERY_X to a local helper function.
CLIENT_QUERY_HANDLES = {
	protocol.QUERY_AVERAGE_MOISTURE: display_moisture_averages,
	protocol.QUERY_AVERAGE_WATER: display_water_consumption,
	protocol.QUERY_DIFF_ELECTRIC_CONSUMPTION: display_electricity_differences
}


def main():
	print("***** Client Initializing *****")
	try:
		ip_n_port = network_utils.get_remote_host_loop()
		with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tcp_socket:
			tcp_socket.settimeout(TIME_OUT_SECONDS)
			tcp_socket.connect(ip_n_port)
			while True:
				msg = input("\nEnter a query to the server\n › 1: Average moisture inside our fridges [month, week, hour]\n › 2: Average water consumption [month, week, hour]\n › 3: Electricity usage in past 24 hours.\n> ").strip()
				if not msg in MENU_QUERY_OPTIONS:
					print(">>> Invalid query. Please try again!\n")
					continue
				tcp_socket.sendall(MENU_QUERY_OPTIONS[msg].encode("utf-8"))

				response_data = tcp_socket.recv(protocol.RECV_MAX_SIZE)

				payload = json.loads(response_data.decode("utf-8").strip())
				if payload["status"] != 200:
					print(payload["error"])
					continue
				if not payload["data"]:
					print("No payload received.") # should only see whilst working
					continue

				CLIENT_QUERY_HANDLES[MENU_QUERY_OPTIONS[msg]](payload["data"])
	except KeyboardInterrupt:
		print("\nClient - KeyboardInterrupt: Stopping client.")
	except socket.timeout:
		print("\nClient: Request timed-out.")
	except Exception as ex:
		print(f"\nClient - Unhandled: {ex}")
	finally:
		print("\nClient: Finished.")


if __name__ == "__main__":
	main()
