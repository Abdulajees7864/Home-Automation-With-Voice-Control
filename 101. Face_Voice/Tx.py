import socket

UDP_PORT = 4210
BROADCAST_IP = "255.255.255.255"  # Broadcast address

# Create UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

print("UDP Broadcast sender ready. Commands: A=Fan ON, a=Fan OFF, B=Light ON, b=Light OFF")

while True:
    cmd = input("Enter command (A/a/B/b): ")
    if cmd not in ['A','a','B','b']:
        print("Invalid command! Use A/a/B/b")
        continue
    sock.sendto(cmd.encode(), (BROADCAST_IP, UDP_PORT))
    print(f"Sent command: {cmd}")
