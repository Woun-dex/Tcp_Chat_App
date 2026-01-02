# TCP Chat Server Application

A professional multi-client TCP chat server and client application with modern GUI interfaces built using Python and Tkinter.

## Features

### Server Features
- ✅ Multi-client support with threading
- ✅ Real-time user management
- ✅ Message broadcasting
- ✅ Professional GUI with server statistics
- ✅ Real-time logging
- ✅ Connection monitoring

### Client Features
- ✅ Modern, user-friendly GUI
- ✅ Real-time messaging
- ✅ User list command
- ✅ Custom username support
- ✅ Timestamped messages
- ✅ Connection status indicator



## Installation

### Prerequisites
- Python 3.10 or higher
- tkinter (usually comes with Python)

### Setup
1. Clone or download this repository
2. No additional packages required (uses Python standard library)

## Usage

### Running the Server

#### GUI Mode (Recommended)
```bash
python Server/server_gui.py
```
Features:
- Visual server management
- Real-time statistics
- Server logs display
- Easy start/stop controls

#### CLI Mode
```bash
python Server/main.py
```

### Running the Client

#### GUI Mode (Recommended)
```bash
python client/client_gui.py
```
Features:
- Modern chat interface
- Connection management
- Timestamped messages
- Command support

#### CLI Mode
```bash
python client/client.py
```

## How to Use

### Server Setup
1. Launch the server GUI: `python Server/server_gui.py`
2. Configure host (default: 127.0.0.1) and port (default: 5000)
3. Click "Start Server"
4. Monitor connections and logs in the GUI

### Client Connection
1. Launch the client GUI: `python client/client_gui.py`
2. Enter server host and port
3. Choose a unique username
4. Click "Connect"
5. Start chatting!

### Available Commands
- `/list` - Show all connected users
- `/exit` - Disconnect from server

## Features in Detail

### Multi-Threading
- Each client connection is handled in a separate thread
- Non-blocking server operation
- Concurrent message broadcasting

### User Management
- Thread-safe user operations
- Duplicate username prevention
- Automatic cleanup on disconnect

### Message Broadcasting
- Real-time message relay to all connected clients
- Sender exclusion in broadcasts
- Error handling for disconnected clients


## Troubleshooting

### Connection Issues
- Ensure server is running before connecting clients
- Check firewall settings
- Verify host and port are correct
- Make sure port is not already in use

### Username Taken
- Each username must be unique
- Try a different username
- Disconnect and reconnect if needed

### Message Not Sending
- Check connection status (green indicator)
- Ensure server is still running
- Try reconnecting

## Technical Details

### Network Protocol
- Protocol: TCP/IP
- Socket type: STREAM
- Encoding: UTF-8
- Buffer size: 4096 bytes

### Threading Model
- Server: Main thread + worker thread per client
- Client: Main thread + receiver thread
- All threads are daemon threads for clean shutdown

