import socket
import threading

class Client:
    def __init__(self, host="127.0.0.1", port=5000):
        self.host = host
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.running = False

    def connect(self):
        try:
            self.socket.connect((self.host, self.port))
            self.running = True
            return True
        except Exception as e:
            print(f"Connection failed: {e}")
            return False

    def send_message(self, message):
        if self.running:
            try:
                self.socket.sendall(message.encode())
            except Exception as e:
                print(f"Send error: {e}")
                self.running = False

    def receive_messages(self, callback):
        while self.running:
            try:
                data = self.socket.recv(1024).decode()
                if data:
                    callback(data)
                else:
                    break
            except Exception as e:
                print(f"Receive error: {e}")
                break
        self.running = False

    def disconnect(self):
        self.running = False
        try:
            self.socket.close()
        except:
            pass

if __name__ == "__main__":
    client = Client()
    if client.connect():
        def print_message(msg):
            print(f"Received: {msg}")
        
        receive_thread = threading.Thread(target=client.receive_messages, args=(print_message,))
        receive_thread.daemon = True
        receive_thread.start()

        while client.running:
            msg = input("> ")
            if msg.lower() == "exit":
                break
            client.send_message(msg)
        
        client.disconnect() 