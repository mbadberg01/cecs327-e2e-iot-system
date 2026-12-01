# libraries
import socket
import ipaddress


MAX_PACKET_SIZE = 1024 # need to implement actual packet reading if going beyond buffer size...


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
