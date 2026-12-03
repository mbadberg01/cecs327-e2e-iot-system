import socket
import ipaddress

maxPacketSize = 512


# attempts to parse a string as a valid IP address. Unsure whether this works automatically for IPv6.
def try_parse_ip(ip_str):
	try:
		return str(ipaddress.ip_address(ip_str.strip()))
	except ValueError:
		return None


# attempts to parse a string as a valid port.
def try_parse_port(port_str):
	try:
		port = int(port_str)
		if (port < 1) or (port > 65535):
			return None
		return port
	except ValueError:
		return None


# helper function: try to get a valid ip input until we succeed.
def get_ipaddr_loop():
	ip_input = input("> Server IP address: ")
	ip_addr = try_parse_ip(ip_input)
	while ip_addr is None:
		print(f'Invalid IP address "{ip_input}".')
		ip_input = input("Server IP address: ")
		ip_addr = try_parse_ip(ip_input)
	return ip_addr


# helper function: try to get a valid network-port input until we succeed.
def get_port_loop():
	port_input = input("> Server Port: ")
	port = try_parse_port(port_input)
	while port is None:
		print(f'Invalid port "{port_input}".')
		port_input = input("> Server Port: ")
		port = try_parse_port(port_input)
	return port


# helper: essentially replaces my old get_remote_host logic to use the loop version instead of returning NONE
def get_remote_host_loop():
	ip_addr = get_ipaddr_loop()
	port = get_port_loop()
	return (ip_addr, port)


# client: takes a tuple formatted as (<str> ip, <num> port)
def client(ip_n_port):
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tcp_socket:
		try:
			tcp_socket.connect(ip_n_port)
			while True:
				msg = input("Enter message to send to server: ").strip()
				tcp_socket.sendall(msg.encode("utf-8"))
				response_data = tcp_socket.recv(maxPacketSize)
				msg = response_data.decode("utf-8")
				print(f'Client: received remote response \"{msg}\".')
		except KeyboardInterrupt:
			print("Client: KeyboardInterrupt. Stopping.")
		except Exception as ex:
			print(f"Client - Unanticipated Exception {ex}")
		finally:
			print("Client: Finishing...")


# server: takes a port as argument
def server(server_port):
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tcp_socket:
		tcp_socket.bind(("0.0.0.0", server_port))
		tcp_socket.listen(5)
		print(f"> Server bound @ {server_port}.")
		try:
			while True:
				packet_data, client_addr = tcp_socket.accept()
				while True:
					incoming_data = packet_data.recv(maxPacketSize)
					if not incoming_data:
						break
					msg = incoming_data.decode("utf-8")
					print(f"Server: received remote message \"{msg}\".")
				
					response = msg.upper()
					packet_data.sendall(response.encode("utf-8"))
		except KeyboardInterrupt:
			print("Server: KeyboardInterrupt. Stopping.")
		except Exception as ex:
			print(f"Server - Unanticipated Exception {ex}")
		finally:
			print("Server: Finishing...")


# we all love main.
def main():
	choice = ""
	while choice != "exit":
		choice= input("Choose program mode ('server' OR 'client') or 'exit': ")
		if (choice == "exit"):
			break
		try:
			# client loop
			if (choice == "client"):
				ip_port_data = get_remote_host_loop()
				client(ip_port_data)
			# server loop
			elif (choice == "server"):
				port = get_port_loop()
				server(port)
		except KeyboardInterrupt:
				print("Main: KeyboardInterrupt. Stopping.")
		except Exception as ex:
			print(f"Main - Unanticipated Exception: {ex}")
	print("Main: Finished.")


# don't forget to actually run main.
main()
