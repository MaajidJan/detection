"""
Serial Communication Handler for ESP32-S3
Manages connection and data reception from ESP32
"""

import serial
import serial.tools.list_ports
import time
import threading
from queue import Queue
from typing import Optional, List
import config


class SerialHandler:
    """Handles serial communication with ESP32-S3"""
    
    def __init__(self, port: str = config.SERIAL_PORT, baudrate: int = config.BAUD_RATE):
        self.port = port
        self.baudrate = baudrate
        self.serial_connection: Optional[serial.Serial] = None
        self.is_connected = False
        self.is_running = False
        self.data_queue = Queue(maxsize=1000)  # Increased from 100 for better buffering
        self.read_thread: Optional[threading.Thread] = None
        
    @staticmethod
    def list_available_ports() -> List[str]:
        """List all available COM ports"""
        ports = serial.tools.list_ports.comports()
        return [port.device for port in ports]
    
    def connect(self) -> bool:
        """Establish serial connection"""
        try:
            self.serial_connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=config.TIMEOUT
            )
            time.sleep(2)  # Wait for connection to stabilize
            self.is_connected = True
            print(f"✓ Connected to {self.port} at {self.baudrate} baud")
            return True
        except serial.SerialException as e:
            print(f"✗ Failed to connect to {self.port}: {e}")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Close serial connection"""
        self.stop_reading()
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
            self.is_connected = False
            print("✓ Disconnected from serial port")
    
    def start_reading(self):
        """Start reading data in a separate thread"""
        if not self.is_connected:
            print("✗ Cannot start reading: Not connected")
            return
        
        self.is_running = True
        self.read_thread = threading.Thread(target=self._read_loop, daemon=True)
        self.read_thread.start()
        print("✓ Started reading data")
    
    def stop_reading(self):
        """Stop reading data"""
        self.is_running = False
        if self.read_thread:
            self.read_thread.join(timeout=1.0)
        print("✓ Stopped reading data")
    
    def _read_loop(self):
        """Continuously read data from serial port - optimized"""
        while self.is_running and self.is_connected:
            try:
                if self.serial_connection and self.serial_connection.in_waiting > 0:
                    # Read multiple lines at once for better throughput
                    bytes_to_read = self.serial_connection.in_waiting
                    if bytes_to_read > 0:
                        data = self.serial_connection.read(bytes_to_read).decode('utf-8', errors='ignore')
                        lines = data.split('\n')
                        for line in lines:
                            line = line.strip()
                            if line and not self.data_queue.full():
                                self.data_queue.put(line)
            except serial.SerialException as e:
                print(f"✗ Serial read error: {e}")
                self.is_connected = False
                break
            except Exception as e:
                print(f"✗ Unexpected error: {e}")
    
    def get_data(self) -> Optional[str]:
        """Get data from queue (non-blocking)"""
        if not self.data_queue.empty():
            return self.data_queue.get()
        return None
    
    def get_all_data(self, max_count: int = 10) -> List[str]:
        """Get multiple data packets at once for batch processing"""
        data_list = []
        while not self.data_queue.empty() and len(data_list) < max_count:
            data_list.append(self.data_queue.get())
        return data_list
    
    def send_command(self, command: str):
        """Send command to ESP32"""
        if self.is_connected and self.serial_connection:
            try:
                self.serial_connection.write(f"{command}\n".encode('utf-8'))
            except serial.SerialException as e:
                print(f"✗ Failed to send command: {e}")
