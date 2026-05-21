#!/usr/bin/env python3
"""
Network Status Query - Query network and driver status via serial port
"""

import sys
import time
import re
sys.path.insert(0, 'scripts')
from serial_expect import SerialExpect


def clean_output(output, cmd_echo):
    """Clean command output by removing echo and prompt lines"""
    lines = output.split('\n')
    cleaned = []
    skip_pattern = re.compile(rf'^{re.escape(cmd_echo)}|^\s*dgri:.*\$|^\s*$')

    for line in lines:
        line = line.strip()
        if skip_pattern.match(line) or not line:
            continue
        if 'login:' in line.lower() or 'password:' in line:
            continue
        cleaned.append(line)

    return '\n'.join(cleaned)


def query_command(se, cmd, timeout=3.0):
    """Query a single command and return cleaned output"""
    output = se.exec_command(cmd, timeout=timeout)
    return clean_output(output, cmd)


def query_network_status(se):
    """Query comprehensive network status"""
    results = {}

    commands = [
        ("hostname", "hostname"),
        ("interfaces", "ip addr show"),
        ("routes", "ip route show"),
        ("dns", "cat /etc/resolv.conf"),
        ("modules", "lsmod"),
        ("netdev", "cat /proc/net/dev"),
        ("driver_info", "ethtool -i end0"),
        ("link_status", "ethtool end0"),
        ("interrupts", "cat /proc/interrupts"),
    ]

    print("  Collecting network information...")
    for name, cmd in commands:
        print(f"    - {name}...")
        output = query_command(se, cmd, timeout=3.0)
        results[name] = output if output else "N/A"
        time.sleep(0.3)

    return results


def parse_network_info(results):
    """Parse and summarize network information"""
    lines = []

    lines.append("\n" + "=" * 70)
    lines.append("NETWORK STATUS REPORT")
    lines.append("=" * 70)

    lines.append("\n[SYSTEM]")
    if "hostname" in results:
        lines.append(f"  Hostname: {results['hostname'].strip()}")

    lines.append("\n[NETWORK INTERFACES]")
    if "interfaces" in results:
        if_lines = results["interfaces"].split("\n")
        for line in if_lines:
            line = line.strip()
            if not line or line.startswith("1:") or "link/ether" in line or "inet " in line:
                if line:
                    lines.append(f"  {line}")
            elif re.match(r'^\d+:', line):
                iface = line.split(":")[1].strip() if ":" in line else line
                state = "UP" if "<UP" in line else "DOWN"
                lines.append(f"  {iface}: {state}")

    lines.append("\n[IP ROUTES]")
    if "routes" in results:
        route_lines = results["routes"].strip().split("\n")
        for line in route_lines:
            line = line.strip()
            if line and not line.startswith("ip route"):
                lines.append(f"  {line}")

    lines.append("\n[DNS]")
    if "dns" in results:
        dns_lines = results["dns"].strip().split("\n")
        for line in dns_lines:
            if "nameserver" in line.lower():
                lines.append(f"  {line.strip()}")

    lines.append("\n[NETWORK DRIVERS]")
    if "modules" in results:
        mod_lines = results["modules"].split("\n")
        eth_modules = [l for l in mod_lines if any(x in l.lower() for x in ["eth", "stmmac", "macb", "dm9", "gmac", "phy"])]
        if eth_modules:
            lines.append("  Ethernet-related modules:")
            for m in eth_modules[:10]:
                if m.strip():
                    lines.append(f"    {m.strip()}")
        else:
            lines.append("  No Ethernet modules found")

    lines.append("\n[DRIVER DETAILS - end0]")
    if "driver_info" in results:
        info_lines = results["driver_info"].strip().split("\n")
        for line in info_lines:
            line = line.strip()
            if line and ":" in line:
                lines.append(f"  {line}")

    lines.append("\n[LINK STATUS - end0]")
    if "link_status" in results:
        status_lines = results["link_status"].strip().split("\n")
        important = ["Speed", "Duplex", "Link detected", "Port", "Auto-negotiation"]
        for line in status_lines:
            line = line.strip()
            if any(x in line for x in important):
                lines.append(f"  {line}")

    lines.append("\n[NETWORK STATS]")
    if "netdev" in results:
        net_lines = results["netdev"].strip().split("\n")
        lines.append("  Interface | RX bytes | TX bytes")
        lines.append("  " + "-" * 40)
        for line in net_lines[2:]:
            if "end0" in line or "enu1c2" in line or "eth0" in line:
                parts = line.split()
                if len(parts) >= 10:
                    iface = parts[0].rstrip(":")
                    rx = int(parts[1]) if parts[1].isdigit() else 0
                    tx = int(parts[9]) if len(parts) > 9 and parts[9].isdigit() else 0
                    lines.append(f"  {iface:10} | {rx:>10} | {tx:>10}")

    lines.append("\n[INTERRUPTS - Network]")
    if "interrupts" in results:
        int_lines = results["interrupts"].strip().split("\n")
        eth_ints = [l for l in int_lines if any(x in l.lower() for x in ["eth", "stmmac", "gmac", "macb", "dm9000"])]
        if eth_ints:
            for l in eth_ints[:5]:
                if l.strip():
                    lines.append(f"  {l.strip()}")
        else:
            lines.append("  No network interrupts found in first 50 lines")

    lines.append("\n" + "=" * 70)
    lines.append("END OF REPORT")
    lines.append("=" * 70 + "\n")

    return "\n".join(lines)


def main():
    print("\n" + "=" * 70)
    print("Network Status Query via Serial Port")
    print("=" * 70 + "\n")

    se = SerialExpect('COM5', 115200)

    if not se.connect():
        print("[ERROR] Failed to connect to serial port")
        return 1

    try:
        if not se.ensure_logged_in():
            print("[ERROR] Failed to login")
            return 1

        print("\n[OK] Connected and authenticated\n")

        results = query_network_status(se)
        summary = parse_network_info(results)
        print(summary)

        print("[OK] Network status report complete")

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return 1

    finally:
        se.disconnect()

    return 0


if __name__ == "__main__":
    sys.exit(main())
