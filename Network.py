import socket
import subprocess
import threading
from queue import Queue

# Configuration
TARGET_SUBNET = "192.168.1."  # Change to match your network
THREADS = 50
print_lock = threading.Lock()

def check_device(ip):
    """
    Attempts to connect to common ports. 
    On Android/Termux, this is the most reliable non-root method.
    """
    # Common ports: 80 (HTTP), 443 (HTTPS), 22 (SSH), 5555 (ADB)
    ports = [80, 443, 22, 5555, 8080]
    is_alive = False
    
    for port in ports:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)
                if s.connect_ex((ip, port)) == 0:
                    is_alive = True
                    break
        except:
            pass
            
    if is_alive:
        with print_lock:
            print(f"[ACTIVE] {ip} is responding.")
            # Management: Try to get hostname
            try:
                host = socket.gethostbyaddr(ip)[0]
                print(f"         Hostname: {host}")
            except:
                print(f"         Hostname: Unknown")

def ping_manager(ip):
    """
    Diagnostic tool to check network stability to a specific device.
    """
    print(f"\n--- Running Latency Check on {ip} ---")
    # -c 3 means send 3 packets
    res = subprocess.run(['ping', '-c', '3', ip], capture_output=True, text=True)
    print(res.stdout)

def threader(q):
    while True:
        ip = q.get()
        check_device(ip)
        q.task_done()

def main():
    print(f"--- Starting Network Manager (User Mode) ---")
    print(f"Scanning subnet: {TARGET_SUBNET}0/24\n")
    
    q = Queue()
    for _ in range(THREADS):
        t = threading.Thread(target=threader, args=(q,))
        t.daemon = True
        t.start()

    for i in range(1, 255):
        q.put(TARGET_SUBNET + str(i))

    q.join()
    print("\n--- Scan Complete ---")

if __name__ == "__main__":
    main()
                 
