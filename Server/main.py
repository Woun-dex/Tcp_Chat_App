from Server.server import ChatServer

if __name__ == "__main__":
    server = ChatServer(host="127.0.0.1", port=5000)
    server.start()

