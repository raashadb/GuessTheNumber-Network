import socket
import select
import random
import struct
import sys

if len(sys.argv) != 3:
    print("Usage example: python3 server.py localhost 10000")
    sys.exit(1)

HOST = sys.argv[1]
PORT = int(sys.argv[2])

number_to_guess = random.randint(1, 100)
print(f"Server has started. The secret number is: {number_to_guess}.")

is_game_finished = False

main_server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
main_server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

main_server_socket.bind((HOST, PORT))
main_server_socket.listen()

connection_list = [main_server_socket]
message_packer = struct.Struct('ci')

print(f"Server ready to accept connections {HOST}:{PORT}...")

while True:
    try:
        ready_to_read, _, _ = select.select(connection_list, [], [])

        for active_socket in ready_to_read:
            if active_socket == main_server_socket:
                new_client_socket, client_address = main_server_socket.accept()
                print(f"Accepted new connection {client_address[0]}:{client_address[1]}")
                connection_list.append(new_client_socket)
            else:
                if is_game_finished:
                    end_message = message_packer.pack('V'.encode('utf-8'), 0)
                    active_socket.send(end_message)
                    connection_list.remove(active_socket)
                    active_socket.close()
                    continue

                try:
                    message = active_socket.recv(message_packer.size)
                    if not message:
                        print(f"Client {active_socket.getpeername()} disconnected.")
                        connection_list.remove(active_socket)
                        active_socket.close()
                    else:
                        operation_code, value = message_packer.unpack(message)
                        operation = operation_code.decode('utf-8')
                        print(f"Received message: operation='{operation}', value={value}")

                        response_char = ' '
                        if operation == '<':
                            response_char = 'I' if number_to_guess < value else 'N'
                        elif operation == '>':
                            response_char = 'I' if number_to_guess > value else 'N'
                        elif operation == '=':
                            if number_to_guess == value:
                                response_char = 'Y'
                                is_game_finished = True
                                print("The number has been guessed. Game over")
                            else:
                                response_char = 'K'
                                print("Client made a wrong final guess. Sending 'K'")
                        
                        response_message = message_packer.pack(response_char.encode('utf-8'), 0)
                        active_socket.send(response_message)
                        
                        if response_char == 'Y' or response_char == 'K':
                            print(f"Disconnecting client {active_socket.getpeername()}")
                            connection_list.remove(active_socket)
                            active_socket.close()
                
                except (ConnectionResetError, struct.error):
                    print(f"Client {active_socket.getpeername()} disconnected.")
                    connection_list.remove(active_socket)
                    active_socket.close()

    except KeyboardInterrupt:
        print("\nServer shutting down by user.")
        for sock in connection_list:
            sock.close()
        break