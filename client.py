# libraries
import socket

# ours
import ip_utils
import queries


TIME_OUT_SECONDS = 5


def averageMoisture(client_socket):
	print("To be implemented!")


def averageWaterConsumption(client_socket):
	print("To be implemented!")


def diffElectricConsumption(client_socket):
	print("To be implemented!")


MEOW_MAPPINGS = {
	"1": "average_moisture",
	"2": "average_water_consumption",
	"3": "diff_electric_consumption",
}


VALID_QUERIES = {
	"1": queries.avgMoisture,
	"2": queries.avgWawaConsump,
	"3": queries.diffElecUse,
}


# right about now I wish I was using an actual programming language...
def main():
	print("-- Initializing Client --")
	try:
		ip_n_port = ip_utils.get_remote_host_loop()
		with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tcp_socket:
			tcp_socket.settimeout(TIME_OUT_SECONDS)
			tcp_socket.connect(ip_n_port)
			while True:
				msg = input("Enter a query to the server\n› 1) Average moisture inside our fridges [month, week, hour]\n› 2) Average water consumption [month, week, hour]\n› 3) Electricity usage in past 24 hours.\n> ").strip()
				if not msg in VALID_QUERIES:
					print(">>> Invalid query. Please try again!\n")
					continue
				tcp_socket.sendall(VALID_QUERIES[msg].encode("utf-8"))
				response_data = tcp_socket.recv(ip_utils.MAX_PACKET_SIZE)
				msg = response_data.decode("utf-8")
				print(f'Client: received remote response \"{msg.strip()}\".\n') # this is tempoary. we will handle properly later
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
