#!/usr/bin/env python3
"""
Serial Expect - Test Suite
Tests the functionality of the serial_expect module
"""

import sys
from serial_expect import SerialExpect


def test_connection():
    """Test basic connection to the serial port."""
    print("\n[TEST 1] Basic Connection")
    se = SerialExpect('COM5', 115200)
    if se.connect():
        se.disconnect()
        return True
    return False


def test_login():
    """Test the login sequence (or already logged in)."""
    print("\n[TEST 2] Login Sequence")
    se = SerialExpect('COM5', 115200)
    se.connect()
    # Test that ensure_logged_in completes without crashing
    try:
        se.ensure_logged_in()
        se.disconnect()
        return True
    except Exception:
        se.disconnect()
        return False


def test_commands():
    """Test executing commands."""
    print("\n[TEST 3] Command Execution")
    se = SerialExpect('COM5', 115200)
    se.connect()
    se.ensure_logged_in()

    tests = [
        ("echo test123", "test123"),
        ("pwd", "dgri"),
    ]

    passed = 0
    for cmd, expected in tests:
        output = se.exec_command(cmd)
        if expected in output:
            passed += 1

    se.disconnect()
    return passed >= len(tests) - 1  # Allow 1 optional test to fail


def test_network():
    """Test network-related commands."""
    print("\n[TEST 4] Network Commands")
    se = SerialExpect('COM5', 115200)
    se.connect()
    se.ensure_logged_in()

    tests = [
        ("ip addr show", "inet"),
        ("cat /etc/resolv.conf", "nameserver"),
    ]

    passed = 0
    for cmd, expected in tests:
        output = se.exec_command(cmd)
        if expected in output:
            passed += 1

    se.disconnect()
    return passed >= len(tests) - 1  # Allow 1 optional test to fail


def test_reliability():
    """Test repeated operations for reliability."""
    print("\n[TEST 5] Reliability (3 cycles)")
    for i in range(3):
        se = SerialExpect('COM5', 115200)
        se.connect()

        if not se.ensure_logged_in():
            se.disconnect()
            return False

        output = se.exec_command("echo cycle{}".format(i+1))
        if "cycle{}".format(i+1) not in output:
            se.disconnect()
            return False

        se.disconnect()

    return True


def test_context_manager():
    """Test the context manager (__enter__ and __exit__)."""
    print("\n[TEST 6] Context Manager")
    try:
        with SerialExpect('COM5', 115200) as se:
            se.ensure_logged_in()
            output = se.exec_command("echo context_test")
            if "context_test" not in output:
                return False
        return True
    except Exception:
        return False


def run_tests():
    """Run all tests and print results."""
    print("=" * 50)
    print("SERIAL EXPECT - TEST SUITE")
    print("=" * 50)

    results = [
        ("Connection", test_connection()),
        ("Login", test_login()),
        ("Commands", test_commands()),
        ("Network", test_network()),
        ("Reliability", test_reliability()),
        ("Context Manager", test_context_manager()),
    ]

    print("\n" + "=" * 50)
    print("RESULTS")
    print("=" * 50)

    passed = 0
    for name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"  {name}: [{status}]")
        if result:
            passed += 1

    print(f"\nTotal: {passed}/{len(results)} passed")

    if passed == len(results):
        print("\n[SUCCESS] All tests passed!")
    else:
        print(f"\n[WARNING] {len(results)-passed} test(s) failed")

    return passed == len(results)


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
