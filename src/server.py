# libraries
import json
import socket
import threading

# ours
from query_service import QueryService
from request_handler import RequestHandler
import network_utils
import protocol


DB_CONFIG_NAME = "db-config.json"


# tries to create server's database configuration file.
def try_generate_config():
	try:
		with open(DB_CONFIG_NAME, "xt") as file:
			file.write(json.dumps( { "local_url": "", "remote_url": ""}, indent=4))
	except PermissionError:
		print("Could not make config.\nThe program will now exit.")
		exit(1)


# attempts to
def get_config():
	try:
		with open(DB_CONFIG_NAME, "rt") as file:
			tmp = json.load(file)
			
			if not tmp:
				print("Error when loading config. It was None.")
				exit(2)
			return tmp
	except FileNotFoundError:
		print("No database configuration - GENERATING...")
		try_generate_config()
		print("Success. The program will now exit.")
		exit(2)


def handle_client_junk(client_socket, client_addr, request_handler):
	print(f" › Client connection @ {client_addr}")
	client_socket.settimeout(30)
	
	with client_socket:
		while True:
			incoming_data = client_socket.recv(protocol.RECV_MAX_SIZE)

			if not incoming_data:
				break

			msg = incoming_data.decode("utf-8")
			print(f"client[{client_addr}]: \"{msg}\"")

			response = request_handler.process(msg)
			print(f"server.response: \"{response}\"")

			client_socket.sendall((json.dumps(response) + '\n').encode("utf-8"))


def main():
	print("***** Server Initializing *****")
	
	# build DB
	print("> Loading config...")
	config = get_config()
	query_service = QueryService(config)
	request_handler = RequestHandler(query_service)
	
	# performs a simple SQL query on the linked databases. if no errors are thrown, then we are linked OK.
	query_service.test_connections()

	# nothing else to set up
	print("\n***** Server has been initialized! *****\n")
	
	try:
		server_port = network_utils.get_port_loop()

		with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tcp_socket:
			tcp_socket.bind(("0.0.0.0", server_port))
			tcp_socket.listen(5)
			print(f"> Server bound to port {server_port}.")

			while True:
				client_socket, client_addr = tcp_socket.accept()

				client_thread = threading.Thread(target=handle_client_junk, args=(client_socket, client_addr, request_handler), daemon=True)
				client_thread.start()

	except KeyboardInterrupt:
		print("\nServer - KeyboardInterrupt: Stopping server.")
	except Exception as ex:
		print(f"\nServer - Unhandled: {ex}")
	finally:
		print("\nServer: Finished.")


if __name__ == "__main__":
	main()
