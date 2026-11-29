# libraries
import socket

# ours
import ip_utils

TIME_OUT_SECONDS = 5


def main():
	print("-- Initializing Client --")
	ip_n_port = ip_utils.get_remote_host_loop()
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tcp_socket:
		try:
			tcp_socket.settimeout(TIME_OUT_SECONDS)
			tcp_socket.connect(ip_n_port)
			while True:
				msg = input("Enter message to send to server: ").strip()
				tcp_socket.sendall(msg.encode("utf-8"))
				response_data = tcp_socket.recv(ip_utils.MAX_PACKET_SIZE)
				msg = response_data.decode("utf-8")
				print(f'Client: received remote response \"{msg}\".')
		except KeyboardInterrupt:
			print("Client - KeyboardInterrupt: Stopping client.")
		except socket.timeout:
			print("Client: Request timed-out.")
		except Exception as ex:
			print(f"Client - Unhandled: {ex}")
		finally:
			print("Client: Finished.")
	
	# done. main will finish.
	input("Press 'Enter' to exit.")


if __name__ == "__main__":
	main()
