# libraries
import json
import socket
from datetime import datetime
from zoneinfo import ZoneInfo

# ours
import network_utils
import protocol


TIME_OUT_SECONDS = 5


def to_pacific(dt):
	if isinstance(dt, str):
		dt = datetime.fromisoformat(dt)
	return dt.astimezone(ZoneInfo("America/Los_Angeles")).isoformat()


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
					print(f" › {key}: {value} ({unit})")


def display_moisture_averages(payload):
	helper_display_average(payload, "Average Moisture")


def display_water_consumption(payload):
	helper_display_average(payload, "Average Water Consumption")


def display_electricity_differences(payload):
	print("\n\nElectricity Comparison:")
	print(f"> Prepared: {to_pacific(payload['timestamp'])}")
	print(f" › Member A: {payload['member_a']:.3f} {payload['unit']}")
	print(f" › Member B: {payload['member_b']:.3f} {payload['unit']}")
	print(f" › Highest Consumer: {payload['higher']}")
	print(f" › Difference in Use: {payload['diff']:.3f} {payload['unit']}")


VALID_QUERIES = {
	"1": protocol.avgMoisture,
	"2": protocol.avgWawaConsump,
	"3": protocol.diffElecUse,
}


QUERY_RESPONSE_HANDLES = {
	protocol.avgMoisture: display_moisture_averages,
	protocol.avgWawaConsump: display_water_consumption,
	protocol.diffElecUse: display_electricity_differences
}


# right about now I wish I was using an actual programming language...
def main():
	print("-- Initializing Client --")
	try:
		ip_n_port = network_utils.get_remote_host_loop()
		with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tcp_socket:
			tcp_socket.settimeout(TIME_OUT_SECONDS)
			tcp_socket.connect(ip_n_port)
			while True:
				msg = input("\nEnter a query to the server\n › 1: Average moisture inside our fridges [month, week, hour]\n › 2: Average water consumption [month, week, hour]\n › 3: Electricity usage in past 24 hours.\n> ").strip()
				if not msg in VALID_QUERIES:
					print(">>> Invalid query. Please try again!\n")
					continue
				tcp_socket.sendall(VALID_QUERIES[msg].encode("utf-8"))

				response_data = tcp_socket.recv(protocol.RECV_MAX_SIZE)

				payload = json.loads(response_data.decode("utf-8").strip())
				if payload["status"] != 200:
					print(payload["error"])
					continue
				if not payload["data"]:
					print("No payload received.") # should only see whilst working
					continue

				QUERY_RESPONSE_HANDLES[VALID_QUERIES[msg]](payload["data"])
				#msg = response_data.decode("utf-8")
				#print(f'Client: received remote response \"{msg.strip()}\".\n') # this is tempoary. we will handle properly later
	except KeyboardInterrupt:
		print("\nClient - KeyboardInterrupt: Stopping client.")
	except socket.timeout:
		print("\nClient: Request timed-out.")
	except Exception as ex:
		print(f"\nClient - Unhandled: {ex}")
	finally:
		print("\nClient: Finished.")
	
	# done. main will finish.
	input("Press 'Enter' to exit.")


if __name__ == "__main__":
	main()
