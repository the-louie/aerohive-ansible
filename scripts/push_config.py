#!/usr/bin/env python3
"""
Push Aerohive AP configuration via SSH using pexpect for reliable interactive handling.
This script sends all configuration commands in a single SSH session, handles prompts,
and ensures configuration is saved before reboot.
"""

import sys
import pexpect
import argparse
import time

def push_config(host, username, password, config_file, save_and_reboot=True):
    """
    Push configuration to Aerohive AP via SSH.

    Args:
        host: AP IP address or hostname
        username: SSH username
        password: SSH password
        config_file: Path to configuration file with commands (one per line)
        save_and_reboot: If True, save config and reboot after pushing commands
    """
    ssh_cmd = f"ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null {username}@{host}"

    try:
        # Start SSH session
        print(f"Connecting to {host}...")
        child = pexpect.spawn(ssh_cmd, timeout=30, encoding='utf-8')
        # Enable logging for debugging (comment out for production)
        # child.logfile_read = sys.stdout

        # Wait for password prompt or connection
        print("Waiting for password prompt...")
        index = child.expect(['password:', 'Password:', pexpect.EOF, pexpect.TIMEOUT], timeout=15)
        if index in [0, 1]:
            print("Sending password...")
            child.sendline(password)
            # Wait for Aerohive prompt (ap-<hostname>#)
            print("Waiting for AP prompt...")
            child.expect([r'ap-.*#', r'#', pexpect.EOF, pexpect.TIMEOUT], timeout=15)
            print("Connected successfully!")
        elif index == 2:
            print("ERROR: Connection closed immediately")
            return 1
        elif index == 3:
            print("ERROR: Timeout waiting for password prompt")
            return 1

        # Read configuration commands from file
        with open(config_file, 'r') as f:
            commands = [line.strip() for line in f if line.strip() and not line.strip().startswith('#')]

        print(f"Pushing {len(commands)} configuration commands...")

        # Send each command
        for i, cmd in enumerate(commands, 1):
            # Wait for prompt (Aerohive prompt is ap-<hostname>#)
            try:
                child.expect([r'ap-.*#', r'#', pexpect.EOF, pexpect.TIMEOUT], timeout=10)
            except pexpect.TIMEOUT:
                print(f"WARNING: Timeout waiting for prompt before command {i}")
                # Continue anyway - might be a slow command

            # Send command
            child.sendline(cmd)

            # Brief wait for command to execute
            time.sleep(0.3)

            if i % 20 == 0:
                print(f"  Progress: {i}/{len(commands)} commands sent")

        # Wait for final prompt
        print("Waiting for final prompt after all commands...")
        try:
            child.expect([r'ap-.*#', r'#', pexpect.EOF, pexpect.TIMEOUT], timeout=10)
        except pexpect.TIMEOUT:
            print("WARNING: Timeout waiting for final prompt, continuing anyway...")

        if save_and_reboot:
            # Save configuration
            print("Saving configuration...")
            child.sendline('save config')
            try:
                child.expect([r'ap-.*#', r'#', pexpect.EOF, pexpect.TIMEOUT], timeout=10)
            except pexpect.TIMEOUT:
                print("WARNING: Timeout after save config, continuing...")
            time.sleep(1)

            # Save to bootstrap
            print("Saving configuration to bootstrap...")
            child.sendline('save config running bootstrap')
            try:
                child.expect([r'ap-.*#', r'#', pexpect.EOF, pexpect.TIMEOUT], timeout=10)
            except pexpect.TIMEOUT:
                print("WARNING: Timeout after save config running bootstrap, continuing...")
            time.sleep(1)

            # Reboot
            print("Rebooting AP...")
            child.sendline('reboot')
            time.sleep(2)

            # Handle reboot confirmation
            try:
                index = child.expect(['Y/N', 'y/n', r'ap-.*#', r'#', pexpect.EOF, pexpect.TIMEOUT], timeout=5)
                if index in [0, 1]:
                    print("Sending reboot confirmation (Y)...")
                    child.sendline('Y')
                    time.sleep(2)
            except pexpect.TIMEOUT:
                print("No reboot confirmation prompt, connection may have dropped (this is normal)")

            print("Reboot command sent. Connection will drop.")

        child.close()
        return 0

    except pexpect.TIMEOUT:
        print(f"ERROR: Timeout waiting for prompt from {host}")
        return 1
    except pexpect.EOF:
        if save_and_reboot:
            print("Connection closed (expected after reboot)")
            return 0
        else:
            print(f"ERROR: Connection closed unexpectedly")
            return 1
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return 1

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Push configuration to Aerohive AP')
    parser.add_argument('--host', required=True, help='AP IP address or hostname')
    parser.add_argument('--username', required=True, help='SSH username')
    parser.add_argument('--password', required=True, help='SSH password')
    parser.add_argument('--config-file', required=True, help='Path to configuration file')
    parser.add_argument('--no-reboot', action='store_true', help='Do not save config or reboot')

    args = parser.parse_args()

    sys.exit(push_config(
        args.host,
        args.username,
        args.password,
        args.config_file,
        save_and_reboot=not args.no_reboot
    ))

