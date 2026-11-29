import ip_utils

def server(server_port):
	with ip_utils.socket.socket(ip_utils.socket.AF_INET, ip_utils.socket.SOCK_STREAM) as tcp_socket:
		tcp_socket.bind(("0.0.0.0", server_port))
		tcp_socket.listen(5)
		print(f"> Server bound @ {server_port}.")
		try:
			while True:
				packet_data, client_addr = tcp_socket.accept()
				while True:
					incoming_data = packet_data.recv(ip_utils.maxPacketSize)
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

def main():
	try:
		port = ip_utils.get_port_loop()
		server(port)
	except KeyboardInterrupt:
			print("Main: KeyboardInterrupt. Stopping.")
	except Exception as ex:
		print(f"Main - Unanticipated Exception: {ex}")
	print("Main: Finished.")


# don't forget to actually run main.
main()