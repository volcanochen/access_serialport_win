#!/usr/bin/env python3
"""
Serial Expect - Reusable module for serial port communication
"""

import serial
import time
import re


class SerialExpect:
    """
    A class for expect-like serial port communication.
    Provides reliable login, command execution, and prompt detection.
    """

    def __init__(self, port, baudrate=115200, timeout=2.0):
        """
        Initialize the serial port.

        Args:
            port: Serial port name (e.g., 'COM5')
            baudrate: Baud rate (default: 115200)
            timeout: Read timeout in seconds (default: 2.0)
        """
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser = None
        self.connected = False

    def connect(self):
        """
        Open the serial port connection.

        Returns:
            True if connected successfully, False otherwise
        """
        try:
            if self.ser and self.ser.is_open:
                self.ser.close()
            self.ser = serial.Serial(self.port, self.baudrate, timeout=self.timeout)
            self.connected = True
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"  [ERROR] {e}")
            return False

    def disconnect(self):
        """Close the serial port connection."""
        if self.ser and self.ser.is_open:
            self.ser.close()
        self.connected = False

    def send(self, data):
        """
        Send data to the serial port with newline.

        Args:
            data: String to send

        Returns:
            True if sent successfully, False otherwise
        """
        if not self.connected:
            return False
        self.ser.write((data + '\r\n').encode())
        time.sleep(0.3)
        return True

    def read_all(self):
        """
        Read all available data reliably.

        Returns:
            String containing all available data
        """
        if not self.connected:
            return ""
        result = ""
        time.sleep(0.2)  # Wait for data to arrive
        while self.ser.in_waiting > 0:
            try:
                data = self.ser.read(self.ser.in_waiting)
                if data:
                    result += data.decode('utf-8', errors='ignore')
            except:
                break
        return result

    def get_state(self):
        """
        Get current state of the serial connection.

        Returns:
            'shell' if at shell prompt, 'login' if at login prompt, 'unknown' otherwise
        """
        # Send Ctrl+C and newline to get a clean prompt
        for _ in range(3):
            self.ser.write(b'\x03')
            time.sleep(0.1)
        self.ser.write(b'\r\n')
        time.sleep(0.5)

        data = self.read_all()

        if re.search(r'dgri:.*\$', data) or re.search(r'dgri:~', data):
            return "shell"
        if re.search(r'login:', data, re.IGNORECASE):
            return "login"
        return "unknown"

    def ensure_logged_in(self, username="admin", password="We2DE34iweWwEDnf5qurb777giuiu"):
        """
        Ensure we are at shell prompt, login if needed.

        Args:
            username: Username for login (default: 'admin')
            password: Password for login

        Returns:
            True if logged in successfully, False otherwise
        """
        state = self.get_state()

        if state == "shell":
            print("    Already logged in")
            return True

        if state == "login":
            print("    Logging in...")
            self.send(username)
            time.sleep(1)

            # Wait for password prompt
            data = self.read_all()
            if not re.search(r'Password', data, re.IGNORECASE):
                time.sleep(1)
                data += self.read_all()

            self.send(password)
            time.sleep(3)

            # Check if logged in
            data = self.read_all()
            if re.search(r'dgri:.*\$', data) or re.search(r'dgri:~', data):
                print("    Login successful")
                return True
            else:
                print("    Login failed")
                return False

        print(f"    Unknown state: {state}")
        return False

    def exec_command(self, cmd, timeout=2.0):
        """
        Execute a command and return output.

        Args:
            cmd: Command to execute
            timeout: Wait time in seconds before reading output

        Returns:
            String containing command output
        """
        self.send(cmd)
        time.sleep(timeout)
        return self.read_all()

    def __enter__(self):
        """Context manager enter method."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit method."""
        self.disconnect()
        return False  # Don't suppress exceptions
