#!/usr/bin/env python3
"""
DHCP Client Demo - Educational Implementation
Run the server first, then run this client
"""

import socket
import struct
import random
import time
from datetime import datetime

# DHCP Message Types
DHCP_DISCOVER = 1
DHCP_OFFER = 2
DHCP_REQUEST = 3
DHCP_ACK = 5

# DHCP Options
OPTION_SUBNET_MASK = 1
OPTION_ROUTER = 3
OPTION_DNS = 6
OPTION_REQUESTED_IP = 50
OPTION_LEASE_TIME = 51
OPTION_MESSAGE_TYPE = 53
OPTION_SERVER_ID = 54
OPTION_END = 255

class DHCPClient:
    def __init__(self, mac=None):
        # Generate a random MAC address if not provided
        if mac:
            self.mac = mac
        else:
            self.mac = ':'.join(f'{random.randint(0, 255):02x}' for _ in range(6))
        
        self.mac_bytes = bytes(int(x, 16) for x in self.mac.split(':'))
        self.xid = random.randint(0, 0xFFFFFFFF)
        self.assigned_ip = None
        self.server_ip = None
        
    def _build_dhcp_discover(self):
        """Build DHCP DISCOVER packet"""
        packet = bytearray(300)
        
        # BOOTP header
        packet[0] = 1  # Boot request
        packet[1] = 1  # Ethernet
        packet[2] = 6  # MAC address length
        packet[3] = 0  # Hops
        
        struct.pack_into('!I', packet, 4, self.xid)  # Transaction ID
        struct.pack_into('!HH', packet, 8, 0, 0x8000)  # secs=0, flags=broadcast
        
        # All addresses are 0.0.0.0 initially
        packet[12:28] = b'\x00' * 16
        
        # Client MAC address
        packet[28:34] = self.mac_bytes
        packet[34:44] = b'\x00' * 10  # Padding
        
        # Magic cookie
        struct.pack_into('!I', packet, 236, 0x63825363)
        
        # Options
        pos = 240
        
        # DHCP Message Type = DISCOVER
        packet[pos:pos+3] = bytes([OPTION_MESSAGE_TYPE, 1, DHCP_DISCOVER])
        pos += 3
        
        # End option
        packet[pos] = OPTION_END
        
        return bytes(packet[:pos+1])
    
    def _build_dhcp_request(self, offered_ip, server_ip):
        """Build DHCP REQUEST packet"""
        packet = bytearray(300)
        
        # BOOTP header
        packet[0] = 1  # Boot request
        packet[1] = 1  # Ethernet
        packet[2] = 6  # MAC address length
        packet[3] = 0  # Hops
        
        struct.pack_into('!I', packet, 4, self.xid)  # Transaction ID
        struct.pack_into('!HH', packet, 8, 0, 0x8000)  # secs=0, flags=broadcast
        
        # All addresses are 0.0.0.0
        packet[12:28] = b'\x00' * 16
        
        # Client MAC address
        packet[28:34] = self.mac_bytes
        packet[34:44] = b'\x00' * 10  # Padding
        
        # Magic cookie
        struct.pack_into('!I', packet, 236, 0x63825363)
        
        # Options
        pos = 240
        
        # DHCP Message Type = REQUEST
        packet[pos:pos+3] = bytes([OPTION_MESSAGE_TYPE, 1, DHCP_REQUEST])
        pos += 3
        
        # Requested IP Address
        packet[pos:pos+2] = bytes([OPTION_REQUESTED_IP, 4])
        packet[pos+2:pos+6] = socket.inet_aton(offered_ip)
        pos += 6
        
        # Server Identifier
        packet[pos:pos+2] = bytes([OPTION_SERVER_ID, 4])
        packet[pos+2:pos+6] = socket.inet_aton(server_ip)
        pos += 6
        
        # End option
        packet[pos] = OPTION_END
        
        return bytes(packet[:pos+1])
    
    def _parse_dhcp_packet(self, data):
        """Parse DHCP response packet"""
        if len(data) < 240:
            return None
        
        # Parse header
        xid = struct.unpack('!I', data[4:8])[0]
        if xid != self.xid:
            return None  # Not for us
        
        yiaddr = socket.inet_ntoa(data[16:20])  # Your IP address
        siaddr = socket.inet_ntoa(data[20:24])  # Server IP address
        
        # Check magic cookie
        magic_cookie = struct.unpack('!I', data[236:240])[0]
        if magic_cookie != 0x63825363:
            return None
        
        # Parse options
        options = {}
        i = 240
        while i < len(data):
            opt_code = data[i]
            if opt_code == OPTION_END:
                break
            if opt_code == 0:  # Padding
                i += 1
                continue
            
            opt_len = data[i + 1]
            opt_data = data[i + 2:i + 2 + opt_len]
            options[opt_code] = opt_data
            i += 2 + opt_len
        
        return {
            'yiaddr': yiaddr,
            'siaddr': siaddr,
            'options': options
        }
    
    def request_ip(self):
        """Perform DHCP 4-way handshake"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(5)
        
        try:
            sock.bind(('', 68))  # DHCP client port
            
            print(f"DHCP Client started")
            print(f"Client MAC: {self.mac}")
            print(f"Transaction ID: 0x{self.xid:08x}\n")
            
            # Step 1: Send DISCOVER
            print(f"[{datetime.now()}] Sending DHCP DISCOVER...")
            discover = self._build_dhcp_discover()
            sock.sendto(discover, ('<broadcast>', 67))
            
            # Step 2: Receive OFFER
            print(f"[{datetime.now()}] Waiting for DHCP OFFER...")
            data, addr = sock.recvfrom(1024)
            parsed = self._parse_dhcp_packet(data)
            
            if not parsed:
                print("ERROR: Invalid OFFER received")
                return False
            
            msg_type = parsed['options'].get(OPTION_MESSAGE_TYPE, [0])[0]
            if msg_type != DHCP_OFFER:
                print("ERROR: Expected OFFER, got something else")
                return False
            
            offered_ip = parsed['yiaddr']
            server_ip = parsed['siaddr']
            
            print(f"[{datetime.now()}] Received DHCP OFFER")
            print(f"  Offered IP: {offered_ip}")
            print(f"  Server IP: {server_ip}")
            
            # Extract additional info
            if OPTION_SUBNET_MASK in parsed['options']:
                subnet = socket.inet_ntoa(parsed['options'][OPTION_SUBNET_MASK])
                print(f"  Subnet Mask: {subnet}")
            
            if OPTION_ROUTER in parsed['options']:
                router = socket.inet_ntoa(parsed['options'][OPTION_ROUTER])
                print(f"  Gateway: {router}")
            
            if OPTION_DNS in parsed['options']:
                dns = socket.inet_ntoa(parsed['options'][OPTION_DNS])
                print(f"  DNS Server: {dns}")
            
            if OPTION_LEASE_TIME in parsed['options']:
                lease = struct.unpack('!I', parsed['options'][OPTION_LEASE_TIME])[0]
                print(f"  Lease Time: {lease} seconds ({lease//3600} hours)")
            
            time.sleep(1)
            
            # Step 3: Send REQUEST
            print(f"\n[{datetime.now()}] Sending DHCP REQUEST...")
            request = self._build_dhcp_request(offered_ip, server_ip)
            sock.sendto(request, ('<broadcast>', 67))
            
            # Step 4: Receive ACK
            print(f"[{datetime.now()}] Waiting for DHCP ACK...")
            data, addr = sock.recvfrom(1024)
            parsed = self._parse_dhcp_packet(data)
            
            if not parsed:
                print("ERROR: Invalid ACK received")
                return False
            
            msg_type = parsed['options'].get(OPTION_MESSAGE_TYPE, [0])[0]
            if msg_type != DHCP_ACK:
                print("ERROR: Expected ACK, got something else")
                return False
            
            self.assigned_ip = parsed['yiaddr']
            self.server_ip = parsed['siaddr']
            
            print(f"[{datetime.now()}] Received DHCP ACK")
            print(f"\n{'='*50}")
            print(f"SUCCESS! IP Address Assigned: {self.assigned_ip}")
            print(f"{'='*50}\n")
            
            return True
            
        except socket.timeout:
            print("ERROR: Timeout waiting for server response")
            return False
        except Exception as e:
            print(f"ERROR: {e}")
            return False
        finally:
            sock.close()

if __name__ == '__main__':
    # You can specify a MAC address or let it generate a random one
    client = DHCPClient()
    client.request_ip()