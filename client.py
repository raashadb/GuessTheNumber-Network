import socket
import struct
import sys

if len(sys.argv) != 3:
    print("Usage: python3 client.py localhost 10000")
    sys.exit(1)

HOST = sys.argv[1]
PORT = int(sys.argv[2])

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    print(f"Connecting to server {HOST}:{PORT}...")
    client_socket.connect((HOST, PORT))
    print("Successfully connected.")

    packer = struct.Struct('ci')
    low = 1
    high = 100
    final_message = ""

    while low < high:
        guess = (low + high) // 2
        print(f"\nCurrent search range: [{low}, {high}]. is the number > {guess}?")
        
        request_data = packer.pack('>'.encode('utf-8'), guess)
        client_socket.sendall(request_data)
        
        response_data = client_socket.recv(packer.size)
        if not response_data:
            print("Server closed the connection")
            final_message = "error"
            break
        
        response = packer.unpack(response_data)
        response_char = response[0].decode('utf-8')
        print(f"Server response: '{response_char}'")

        if response_char == 'I':
            low = guess + 1
        elif response_char == 'N':
            high = guess
        elif response_char == 'V':
            final_message = 'V'
            break
    
    if not final_message:
        final_guess = low
        print(f"\nSearch complete. The number must be {final_guess}")
        
        request_data = packer.pack('='.encode('utf-8'), final_guess)
        client_socket.sendall(request_data)

        response_data = client_socket.recv(packer.size)
        if not response_data:
            print("Server closed the connection after final guess.")
            final_message = "error"
        else:
            response = packer.unpack(response_data)
            final_message = response[0].decode('utf-8')
            print(f"Final server response: '{final_message}'")

    if final_message == 'Y':
        print(f"\n Win The secret number is {low}.")
    elif final_message == 'K':
        print(f"\n Lost. guess was wrong.")
    elif final_message == 'V':
        print("\nGame Over Someone else won.")
    else:
        print("\nerror")

except ConnectionRefusedError:
    print("Failed to connect to the server.")
except Exception as e:
    print(f"error: {e}")
finally:
    print("Closing connection.")
    client_socket.close()