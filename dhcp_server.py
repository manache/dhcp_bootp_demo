#!/usr/bin/env python3
"""
DHCP Server Demo - Educational Implementation
Run this first, then run the client in another terminal
"""

import socket
import struct
import random
from datetime import datetime

# DHCP Message Types
DHCP_DISCOVER = 1
DHCP_OFFER = 2
DHCP_REQUEST = 3
DHCP_ACK = 5
DHCP_NAK = 6

# DHCP Options
OPTION_SUBNET_MASK = 1
OPTION_ROUTER = 3
OPTION_DNS = 6
OPTION_REQUESTED_IP = 50
OPTION_LEASE_TIME = 51
OPTION_MESSAGE_TYPE = 53
OPTION_SERVER_ID = 54
OPTION_END = 255

class DHCPServer:
    def __init__(self, server_ip='192.168.1.1', pool_start='192.168.1.100', pool_end='192.168.1.200'):
        self.server_ip = server_ip
        self.pool_start = self._ip_to_int(pool_start)
        self.pool_end = self._ip_to_int(pool_end)
        self.leases = {}  # MAC -> (IP, expiry_time)
        self.available_ips = set(range(self.pool_start, self.pool_end + 1))
        
    def _ip_to_int(self, ip_str):
        parts = ip_str.split('.')
        return (int(parts[0]) << 24) + (int(parts[1]) << 16) + (int(parts[2]) << 8) + int(parts[3])
    
    def _int_to_ip(self, ip_int):
        return f"{(ip_int >> 24) & 0xFF}.{(ip_int >> 16) & 0xFF}.{(ip_int >> 8) & 0xFF}.{ip_int & 0xFF}"
    
    def _allocate_ip(self, mac):
        """Allocate an IP from the pool"""
        if mac in self.leases:
            return self.leases[mac][0]
        
        if self.available_ips:
            ip = self.available_ips.pop()
            self.leases[mac] = (ip, None)
            return ip
        return None
    
    def _parse_dhcp_packet(self, data):
        """Parse DHCP packet"""
        if len(data) < 240:
            return None
        
        # Parse fixed header (first 236 bytes)
        op, htype, hlen, hops = struct.unpack('!BBBB', data[0:4])
        xid = struct.unpack('!I', data[4:8])[0]
        secs, flags = struct.unpack('!HH', data[8:12])
        ciaddr = socket.inet_ntoa(data[12:16])
        yiaddr = socket.inet_ntoa(data[16:20])
        siaddr = socket.inet_ntoa(data[20:24])
        giaddr = socket.inet_ntoa(data[24:28])
        chaddr = data[28:44]  # Client hardware address
        mac = ':'.join(f'{b:02x}' for b in chaddr[:6])
        
        # Skip server name and boot file (192 bytes)
        # Magic cookie should be at offset 236
        magic_cookie = struct.unpack('!I', data[236:240])[0]
        if magic_cookie != 0x63825363:
            print("Invalid magic cookie")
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
            'op': op, 'xid': xid, 'mac': mac, 'ciaddr': ciaddr,
            'chaddr': chaddr, 'options': options
        }
    
    def _build_dhcp_packet(self, msg_type, xid, yiaddr, chaddr, options=None):
        """Build DHCP response packet"""
        packet = bytearray(300)
        
        # BOOTP header
        packet[0] = 2  # Boot reply
        packet[1] = 1  # Ethernet
        packet[2] = 6  # MAC length
        packet[3] = 0  # Hops
        
        struct.pack_into('!I', packet, 4, xid)  # Transaction ID
        struct.pack_into('!HH', packet, 8, 0, 0)  # secs, flags
        
        # Addresses
        packet[12:16] = socket.inet_aton('0.0.0.0')  # ciaddr
        packet[16:20] = socket.inet_aton(yiaddr)      # yiaddr (offered IP)
        packet[20:24] = socket.inet_aton(self.server_ip)  # siaddr
        packet[24:28] = socket.inet_aton('0.0.0.0')  # giaddr
        packet[28:44] = chaddr                        # chaddr
        
        # Magic cookie
        struct.pack_into('!I', packet, 236, 0x63825363)
        
        # Options
        pos = 240
        
        # DHCP Message Type
        packet[pos:pos+3] = bytes([OPTION_MESSAGE_TYPE, 1, msg_type])
        pos += 3
        
        # Server Identifier
        server_ip_bytes = socket.inet_aton(self.server_ip)
        packet[pos:pos+2] = bytes([OPTION_SERVER_ID, 4])
        packet[pos+2:pos+6] = server_ip_bytes
        pos += 6
        
        # Lease Time (3600 seconds = 1 hour)
        packet[pos:pos+2] = bytes([OPTION_LEASE_TIME, 4])
        struct.pack_into('!I', packet, pos+2, 3600)
        pos += 6
        
        # Subnet Mask
        packet[pos:pos+2] = bytes([OPTION_SUBNET_MASK, 4])
        packet[pos+2:pos+6] = socket.inet_aton('255.255.255.0')
        pos += 6
        
        # Router
        packet[pos:pos+2] = bytes([OPTION_ROUTER, 4])
        packet[pos+2:pos+6] = socket.inet_aton('192.168.1.1')
        pos += 6
        
        # DNS
        packet[pos:pos+2] = bytes([OPTION_DNS, 4])
        packet[pos+2:pos+6] = socket.inet_aton('8.8.8.8')
        pos += 6
        
        # End option
        packet[pos] = OPTION_END
        
        return bytes(packet[:pos+1])
    
    def handle_discover(self, parsed):
        """Handle DHCP DISCOVER"""
        print(f"\n[{datetime.now()}] DISCOVER from {parsed['mac']}")
        
        ip = self._allocate_ip(parsed['mac'])
        if ip:
            ip_str = self._int_to_ip(ip)
            print(f"  → Offering IP: {ip_str}")
            return self._build_dhcp_packet(
                DHCP_OFFER, parsed['xid'], ip_str, parsed['chaddr']
            )
        return None
    
    def handle_request(self, parsed):
        """Handle DHCP REQUEST"""
        print(f"\n[{datetime.now()}] REQUEST from {parsed['mac']}")
        
        if parsed['mac'] in self.leases:
            ip = self.leases[parsed['mac']][0]
            ip_str = self._int_to_ip(ip)
            print(f"  → Acknowledging IP: {ip_str}")
            return self._build_dhcp_packet(
                DHCP_ACK, parsed['xid'], ip_str, parsed['chaddr']
            )
        return None
    
    def run(self):
        """Start DHCP server"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        
        try:
            sock.bind(('', 67))  # DHCP server port
            print(f"DHCP Server started on port 67")
            print(f"IP Pool: {self._int_to_ip(self.pool_start)} - {self._int_to_ip(self.pool_end)}")
            print(f"Server IP: {self.server_ip}")
            print("\nWaiting for DHCP requests...\n")
            
            while True:
                data, addr = sock.recvfrom(1024)
                parsed = self._parse_dhcp_packet(data)
                
                if not parsed:
                    continue
                
                msg_type = parsed['options'].get(OPTION_MESSAGE_TYPE, [0])[0]
                
                response = None
                if msg_type == DHCP_DISCOVER:
                    response = self.handle_discover(parsed)
                elif msg_type == DHCP_REQUEST:
                    response = self.handle_request(parsed)
                
                if response:
                    sock.sendto(response, ('<broadcast>', 68))
                    
        except PermissionError:
            print("ERROR: Need root/admin privileges to bind to port 67")
            print("Run with: sudo python3 dhcp_server.py")
        except KeyboardInterrupt:
            print("\n\nServer stopped")
        finally:
            sock.close()

if __name__ == '__main__':
    server = DHCPServer()
    server.run()