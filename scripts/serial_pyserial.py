#!/usr/bin/env python3
"""
Serial Expect - Get network configuration
Demonstrates the use of serial_expect module
"""

from serial_expect import SerialExpect


def main():
    print("\n=== COM5 Serial Expect (pyserial) ===\n")

    se = SerialExpect('COM5', 115200)

    if not se.connect():
        print("Failed to connect")
        return

    try:
        # Ensure logged in
        if not se.ensure_logged_in():
            print("Cannot login")
            return

        print("\n[SUCCESS] Logged in!\n")

        # Network commands
        print("=== NETWORK CONFIGURATION ===\n")

        commands = [
            "ip addr show",
            "ip route show",
            "cat /etc/resolv.conf"
        ]

        for cmd in commands:
            print(f"[CMD] {cmd}")
            output = se.exec_command(cmd, timeout=2.0)
            print(output)
            print()

        print("=== DONE ===")

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

    finally:
        se.disconnect()


if __name__ == "__main__":
    main()
