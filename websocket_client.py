"""
WebSocket Client for RUDRA Ground Station
Handles real-time data streaming and missed data recovery
"""

import asyncio
import json
import websockets
from datetime import datetime
from PyQt6.QtCore import QThread, pyqtSignal, QObject
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebSocketClient(QObject):
    """WebSocket client with automatic reconnection and missed data recovery"""
    
    # Signals for GUI updates
    data_received = pyqtSignal(dict)  # Emits telemetry data
    connection_status = pyqtSignal(bool, str)  # Connected status and message
    missed_data_recovered = pyqtSignal(list)  # Emits list of missed data packets
    error_occurred = pyqtSignal(str)  # Error messages
    
    def __init__(self, uri="ws://localhost:8765"):
        super().__init__()
        self.uri = uri
        self.websocket = None
        self.is_running = False
        self.last_timestamp = None
        self.reconnect_delay = 5  # seconds
        
    async def connect(self):
        """Establish WebSocket connection"""
        try:
            self.websocket = await websockets.connect(self.uri)
            logger.info(f"Connected to WebSocket server at {self.uri}")
            self.connection_status.emit(True, f"Connected to {self.uri}")
            
            # Request missed data if we have a last known timestamp
            if self.last_timestamp:
                await self.request_missed_data(self.last_timestamp)
            
            return True
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            self.connection_status.emit(False, f"Connection failed: {e}")
            self.error_occurred.emit(str(e))
            return False
    
    async def request_missed_data(self, since_timestamp):
        """Request data that was missed during disconnection"""
        try:
            request = {
                "type": "get_missed_data",
                "since": since_timestamp,
                "timestamp": datetime.now().isoformat()
            }
            await self.websocket.send(json.dumps(request))
            logger.info(f"Requested missed data since {since_timestamp}")
        except Exception as e:
            logger.error(f"Failed to request missed data: {e}")
            self.error_occurred.emit(f"Failed to request missed data: {e}")
    
    async def receive_data(self):
        """Receive and process data from WebSocket"""
        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    
                    # Handle different message types
                    if data.get("type") == "telemetry":
                        # Regular telemetry data
                        self.last_timestamp = data.get("timestamp")
                        self.data_received.emit(data)
                        logger.debug(f"Received telemetry: {data}")
                        
                    elif data.get("type") == "missed_data":
                        # Batch of missed data packets
                        missed_packets = data.get("packets", [])
                        if missed_packets:
                            logger.info(f"Recovered {len(missed_packets)} missed data packets")
                            self.missed_data_recovered.emit(missed_packets)
                            # Update last timestamp to the most recent recovered packet
                            if missed_packets:
                                self.last_timestamp = missed_packets[-1].get("timestamp")
                        
                    elif data.get("type") == "ack":
                        # Acknowledgment message
                        logger.info(f"Server ACK: {data.get('message')}")
                        
                    elif data.get("type") == "error":
                        # Error from server
                        error_msg = data.get("message", "Unknown error")
                        logger.error(f"Server error: {error_msg}")
                        self.error_occurred.emit(error_msg)
                        
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON received: {e}")
                    self.error_occurred.emit(f"Invalid data format: {e}")
                    
        except websockets.exceptions.ConnectionClosed:
            logger.warning("WebSocket connection closed")
            self.connection_status.emit(False, "Connection closed")
        except Exception as e:
            logger.error(f"Error receiving data: {e}")
            self.error_occurred.emit(str(e))
    
    async def send_command(self, command_data):
        """Send command to server"""
        try:
            if self.websocket and not self.websocket.closed:
                message = {
                    "type": "command",
                    "data": command_data,
                    "timestamp": datetime.now().isoformat()
                }
                await self.websocket.send(json.dumps(message))
                logger.info(f"Sent command: {command_data}")
                return True
            else:
                logger.warning("Cannot send command: not connected")
                self.error_occurred.emit("Cannot send command: not connected")
                return False
        except Exception as e:
            logger.error(f"Failed to send command: {e}")
            self.error_occurred.emit(f"Failed to send command: {e}")
            return False
    
    async def run(self):
        """Main run loop with automatic reconnection"""
        self.is_running = True
        
        while self.is_running:
            connected = await self.connect()
            
            if connected:
                try:
                    await self.receive_data()
                except Exception as e:
                    logger.error(f"Error in receive loop: {e}")
                    self.error_occurred.emit(str(e))
            
            # Reconnection logic
            if self.is_running:
                logger.info(f"Reconnecting in {self.reconnect_delay} seconds...")
                self.connection_status.emit(False, f"Reconnecting in {self.reconnect_delay}s...")
                await asyncio.sleep(self.reconnect_delay)
    
    async def stop(self):
        """Stop the WebSocket client"""
        self.is_running = False
        if self.websocket and not self.websocket.closed:
            await self.websocket.close()
            logger.info("WebSocket connection closed")
        self.connection_status.emit(False, "Disconnected")


class WebSocketThread(QThread):
    """Thread wrapper for running WebSocket client"""
    
    def __init__(self, uri="ws://localhost:8765"):
        super().__init__()
        self.client = WebSocketClient(uri)
        self.loop = None
        
    def run(self):
        """Run the WebSocket client in asyncio event loop"""
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        
        try:
            self.loop.run_until_complete(self.client.run())
        except Exception as e:
            logger.error(f"WebSocket thread error: {e}")
        finally:
            self.loop.close()
    
    def stop(self):
        """Stop the WebSocket client and thread"""
        if self.loop and self.client:
            asyncio.run_coroutine_threadsafe(self.client.stop(), self.loop)
        self.quit()
        self.wait()
    
    def send_command(self, command_data):
        """Send command through WebSocket"""
        if self.loop and self.client:
            asyncio.run_coroutine_threadsafe(
                self.client.send_command(command_data), 
                self.loop
            )


# Example usage in your dashboard
if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    
    # Create WebSocket thread
    ws_thread = WebSocketThread("ws://localhost:8765")
    
    # Connect signals
    ws_thread.client.data_received.connect(
        lambda data: print(f"📡 Data received: {data}")
    )
    ws_thread.client.connection_status.connect(
        lambda connected, msg: print(f"🔌 Connection: {msg}")
    )
    ws_thread.client.missed_data_recovered.connect(
        lambda packets: print(f"📦 Recovered {len(packets)} missed packets")
    )
    ws_thread.client.error_occurred.connect(
        lambda error: print(f"❌ Error: {error}")
    )
    
    # Start WebSocket
    ws_thread.start()
    
    print("WebSocket client started. Press Ctrl+C to stop.")
    
    try:
        sys.exit(app.exec())
    except KeyboardInterrupt:
        print("\nStopping WebSocket client...")
        ws_thread.stop()
