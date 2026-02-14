# DHCP Demo Setup & Wireshark Capture Guide

## Prerequisites

- Python 3.x installed
- Wireshark installed
- Root/Administrator privileges (needed for port 67)
- Linux/Mac (preferred) or Windows

## Step 1: Setup

Save the two Python files:
- `dhcp_server.py` - The DHCP server
- `dhcp_client.py` - The DHCP client

## Step 2: Start Wireshark Capture

1. **Open Wireshark** as administrator/root
2. **Select the loopback interface** (`lo` on Linux/Mac, `Loopback` on Windows)
3. **Set a display filter**: Type `bootp` or `dhcp` in the filter box
4. **Click Start** to begin capturing

## Step 3: Run the Server

Open a terminal and run:

```bash
# Linux/Mac
sudo python3 dhcp_server.py

# Windows (as Administrator)
python dhcp_server.py
```

You should see:
```
DHCP Server started on port 67
IP Pool: 192.168.1.100 - 192.168.1.200
Server IP: 192.168.1.1

Waiting for DHCP requests...
```

## Step 4: Run the Client

In a **second terminal**, run:

```bash
python3 dhcp_client.py
```

## What You'll See

### In the Client Terminal:
```
DHCP Client started
Client MAC: a4:b2:c3:d4:e5:f6
Transaction ID: 0x12345678

[2026-01-08 10:30:00] Sending DHCP DISCOVER...
[2026-01-08 10:30:00] Waiting for DHCP OFFER...
[2026-01-08 10:30:00] Received DHCP OFFER
  Offered IP: 192.168.1.100
  Server IP: 192.168.1.1
  Subnet Mask: 255.255.255.0
  Gateway: 192.168.1.1
  DNS Server: 8.8.8.8
  Lease Time: 3600 seconds (1 hours)

[2026-01-08 10:30:01] Sending DHCP REQUEST...
[2026-01-08 10:30:01] Waiting for DHCP ACK...
[2026-01-08 10:30:01] Received DHCP ACK

==================================================
SUCCESS! IP Address Assigned: 192.168.1.100
==================================================
```

### In the Server Terminal:
```
[2026-01-08 10:30:00] DISCOVER from a4:b2:c3:d4:e5:f6
  → Offering IP: 192.168.1.100

[2026-01-08 10:30:01] REQUEST from a4:b2:c3:d4:e5:f6
  → Acknowledging IP: 192.168.1.100
```

## What You'll See in Wireshark

You should capture **4 packets** showing the DORA process:

### Packet 1: DHCP Discover
```
Source: 0.0.0.0
Destination: 255.255.255.255 (Broadcast)
Protocol: DHCP
Info: DHCP Discover - Transaction ID 0x12345678
```

**Expand in Wireshark to see:**
- Bootstrap Protocol (Request)
- Message type: Boot Request (1)
- Client MAC address
- Option 53: DHCP Message Type = Discover

### Packet 2: DHCP Offer
```
Source: 192.168.1.1
Destination: 255.255.255.255 (Broadcast)
Protocol: DHCP
Info: DHCP Offer - Transaction ID 0x12345678
```

**Expand to see:**
- Bootstrap Protocol (Reply)
- Your (client) IP address: 192.168.1.100
- Option 53: DHCP Message Type = Offer
- Option 51: IP Address Lease Time
- Option 1: Subnet Mask
- Option 3: Router (Gateway)
- Option 6: Domain Name Server

### Packet 3: DHCP Request
```
Source: 0.0.0.0
Destination: 255.255.255.255 (Broadcast)
Protocol: DHCP
Info: DHCP Request - Transaction ID 0x12345678
```

**Expand to see:**
- Option 53: DHCP Message Type = Request
- Option 50: Requested IP Address (192.168.1.100)
- Option 54: DHCP Server Identifier (192.168.1.1)

### Packet 4: DHCP ACK
```
Source: 192.168.1.1
Destination: 255.255.255.255 (Broadcast)
Protocol: DHCP
Info: DHCP ACK - Transaction ID 0x12345678
```

**Expand to see:**
- Bootstrap Protocol (Reply)
- Your (client) IP address: 192.168.1.100
- Option 53: DHCP Message Type = ACK
- All the configuration parameters again

## Key Things to Notice in Wireshark

1. **Transaction ID**: All 4 packets share the same XID - this links them together
2. **Broadcast Flag**: Set in client packets (0x8000) so replies are broadcast
3. **MAC Address**: The client's MAC appears in the `chaddr` field
4. **Magic Cookie**: `0x63825363` separates BOOTP header from DHCP options
5. **Port Numbers**: Client uses port 68, server uses port 67
6. **All packets are broadcasts** initially (since client has no IP yet)

## Understanding the Packet Structure

Right-click any packet in Wireshark and select "Expand All" to see:

```
Bootstrap Protocol (Discover/Offer/Request/Ack)
├── Message type: Boot Request (1) or Boot Reply (2)
├── Hardware type: Ethernet (0x01)
├── Hardware address length: 6
├── Hops: 0
├── Transaction ID: 0x12345678
├── Seconds elapsed: 0
├── Bootp flags: 0x8000 (Broadcast)
├── Client IP address: 0.0.0.0
├── Your (client) IP address: 192.168.1.100
├── Next server IP address: 192.168.1.1
├── Relay agent IP address: 0.0.0.0
├── Client MAC address: a4:b2:c3:d4:e5:f6
├── Magic cookie: DHCP
└── Options
    ├── Option 53: DHCP Message Type
    ├── Option 54: DHCP Server Identifier
    ├── Option 51: IP Address Lease Time
    ├── Option 1: Subnet Mask
    ├── Option 3: Router
    ├── Option 6: Domain Name Server
    └── Option 255: End
```

## Experiments to Try

1. **Run multiple clients** - Watch how different IPs are assigned
2. **Stop and restart client** - See if it gets the same IP
3. **Modify the code** to change lease times, IP ranges, etc.
4. **Filter in Wireshark**: Use `bootp.option.dhcp == 1` for DISCOVER packets only

## Troubleshooting

- **"Permission denied" on port 67**: Run server with `sudo`
- **"No route to host"**: Check firewall settings
- **Client timeout**: Make sure server is running first
- **No packets in Wireshark**: Capture on the correct interface (try `any` on Linux)

## BOOTP vs DHCP

BOOTP is the original protocol - DHCP extends it with:
- Dynamic allocation (BOOTP was static)
- Lease mechanism
- More options via option codes
- The DORA 4-way handshake

Both use the same packet format (hence "Bootstrap Protocol" in Wireshark)!


# Quick Start:

Start Wireshark with filter bootp or dhcp
Run the server: sudo python3 dhcp_server.py
Run the client: python3 dhcp_client.py (in another terminal)
Watch the magic happen! You'll see the 4-packet exchange

# What Makes This Educational:

Color-coded console output so you can follow the flow
Timestamps on every message
Detailed packet information displayed
Real DHCP packet format - compatible with Wireshark
Comments explaining each part of the code

The client and server will show you exactly when DISCOVER, OFFER, REQUEST, and ACK messages are sent, and Wireshark will show you the actual packet contents including all the DHCP options like subnet mask, gateway, DNS, and lease time.
Try running the client multiple times - you'll see it gets different IPs from the pool! This really demonstrates the "dynamic" part of DHCP.


# Complete BOOTP & DHCP Guide with Sequence Diagrams

## How to View These Diagrams

You can render these Mermaid diagrams using:
1. **GitHub** - Paste this markdown file and GitHub will render them automatically
2. **VS Code** - Install "Markdown Preview Mermaid Support" extension
3. **Online** - Copy/paste into https://mermaid.live/
4. **Mermaid CLI** - `mmdc -i this_file.md -o output.pdf`

---

## Diagram 1: Complete DHCP DORA Process with Lease Management

This diagram shows the full DHCP lifecycle including the 4-way handshake (DORA) and lease renewal mechanisms.

```mermaid
sequenceDiagram
    autonumber
    participant Client as DHCP Client<br/>(MAC: aa:bb:cc:dd:ee:ff)
    participant Network as Broadcast Domain<br/>(255.255.255.255)
    participant Server as DHCP Server<br/>(192.168.1.1)

    Note over Client,Server: 🔍 PHASE 1: DISCOVER - Client searches for DHCP servers

    Client->>+Network: DHCP DISCOVER<br/>━━━━━━━━━━━━━━━━━━━━━━━━<br/>Source IP: 0.0.0.0 : 68<br/>Dest IP: 255.255.255.255 : 67<br/>Transaction ID: 0x12345678<br/>Client MAC: aa:bb:cc:dd:ee:ff<br/>Message: "I need an IP address!"
    
    Network->>+Server: (Broadcast forwarded)
    
    Note right of Server: Checks IP pool<br/>192.168.1.100-200<br/>Selects: 192.168.1.100<br/>Marks as "offered"

    Note over Client,Server: 📬 PHASE 2: OFFER - Server proposes an IP address

    Server->>-Network: DHCP OFFER<br/>━━━━━━━━━━━━━━━━━━━━━━━━<br/>Source IP: 192.168.1.1 : 67<br/>Dest IP: 255.255.255.255 : 68<br/>Transaction ID: 0x12345678<br/>Your IP: 192.168.1.100<br/>Server ID: 192.168.1.1<br/>Lease Time: 3600 sec<br/>Subnet: 255.255.255.0<br/>Gateway: 192.168.1.1<br/>DNS: 8.8.8.8
    
    Network->>-Client: (Broadcast received)
    
    Note left of Client: Evaluates offer<br/>Decides to accept<br/>from 192.168.1.1

    Note over Client,Server: ✋ PHASE 3: REQUEST - Client requests the offered IP

    Client->>+Network: DHCP REQUEST<br/>━━━━━━━━━━━━━━━━━━━━━━━━<br/>Source IP: 0.0.0.0 : 68<br/>Dest IP: 255.255.255.255 : 67<br/>Transaction ID: 0x12345678<br/>Requested IP: 192.168.1.100<br/>Server ID: 192.168.1.1<br/>Message: "I want 192.168.1.100<br/>from server 192.168.1.1"
    
    Network->>+Server: (Broadcast forwarded)
    
    Note right of Server: Validates request<br/>Binds MAC to IP<br/>aa:bb:cc → 192.168.1.100<br/>Lease start: NOW<br/>Lease end: NOW + 3600s

    Note over Client,Server: ✅ PHASE 4: ACK - Server confirms the assignment

    Server->>-Network: DHCP ACK<br/>━━━━━━━━━━━━━━━━━━━━━━━━<br/>Source IP: 192.168.1.1 : 67<br/>Dest IP: 255.255.255.255 : 68<br/>Transaction ID: 0x12345678<br/>Your IP: 192.168.1.100<br/>Lease Time: 3600 sec<br/>All configuration parameters<br/>Message: "Confirmed! It's yours!"
    
    Network->>-Client: (Broadcast received)
    
    Note left of Client: ✓ Configures network interface<br/>✓ IP: 192.168.1.100<br/>✓ Netmask: 255.255.255.0<br/>✓ Gateway: 192.168.1.1<br/>✓ DNS: 8.8.8.8<br/>✓ Starts lease timer

    rect rgb(200, 255, 200)
        Note over Client,Server: ✅ SUCCESS: Client is now fully configured and online!
    end

    Note over Client,Server: ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br/>⏰ TIME PASSES: 1800 seconds (50% of lease)<br/>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    Note over Client,Server: 🔄 LEASE RENEWAL ATTEMPT #1 (at 50% of lease time)

    Note left of Client: Timer triggers at T1<br/>(50% of lease = 1800s)<br/>Attempts renewal

    Client->>Server: DHCP REQUEST (Unicast)<br/>━━━━━━━━━━━━━━━━━━━━━━━━<br/>Source IP: 192.168.1.100 : 68<br/>Dest IP: 192.168.1.1 : 67<br/>Message: "Renew my lease?"
    
    Server->>Client: DHCP ACK<br/>━━━━━━━━━━━━━━━━━━━━━━━━<br/>Lease Time: 3600 sec<br/>Message: "Lease renewed!"
    
    Note left of Client: ✓ Lease extended<br/>✓ Timer resets<br/>New expiry: NOW + 3600s

    Note over Client,Server: ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br/>⚠️ ALTERNATE SCENARIO: Server doesn't respond<br/>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    Note over Client,Server: ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br/>⏰ TIME PASSES: 3150 seconds (87.5% of lease)<br/>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    Note over Client,Server: 🆘 LEASE REBINDING ATTEMPT (at 87.5% of lease time)

    Note left of Client: Timer triggers at T2<br/>(87.5% of lease = 3150s)<br/>Original server not responding<br/>Tries ANY server

    Client->>+Network: DHCP REQUEST (Broadcast)<br/>━━━━━━━━━━━━━━━━━━━━━━━━<br/>Source IP: 192.168.1.100 : 68<br/>Dest IP: 255.255.255.255 : 67<br/>Message: "ANY server extend my lease?"
    
    Network->>Server: (Broadcast forwarded)
    Server->>Network: DHCP ACK<br/>━━━━━━━━━━━━━━━━━━━━━━━━<br/>Message: "Lease extended!"
    Network->>-Client: (Response received)
    
    Note left of Client: ✓ Lease saved!

    Note over Client,Server: ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br/>❌ WORST CASE: Lease expires (at 100%)<br/>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    Note left of Client: Timer reaches 3600s<br/>No ACK received<br/>❌ MUST STOP using IP<br/>Returns to INIT state

    Note over Client,Server: 🔄 Back to PHASE 1: Start DORA process again
```

### Key Points for Diagram 1:

- **Transaction ID (0x12345678)** links all messages together
- **Port 67** = DHCP server port
- **Port 68** = DHCP client port
- **Broadcast (255.255.255.255)** used when client has no IP yet
- **Unicast** used during renewal when client has an IP
- **T1 (50%)** = First renewal attempt with original server
- **T2 (87.5%)** = Rebinding attempt with ANY server
- **100%** = Lease expires, must stop using IP

---

## Diagram 2: BOOTP vs DHCP Comparison

This diagram shows the evolution from static BOOTP to dynamic DHCP.

```mermaid
sequenceDiagram
    autonumber
    
    Note over Client1,Server1: ═══════════════════════════════════════════════════<br/>📘 BOOTP PROTOCOL (1985) - Static, 2-Way Handshake<br/>═══════════════════════════════════════════════════

    participant Client1 as BOOTP Client<br/>(MAC: aa:bb:cc:dd:ee:ff)
    participant Server1 as BOOTP Server<br/>(Has static config file)

    rect rgb(255, 245, 230)
        Note right of Server1: Config File Contents:<br/>═══════════════════<br/>aa:bb:cc:dd:ee:ff → 192.168.1.50<br/>11:22:33:44:55:66 → 192.168.1.51<br/>22:33:44:55:66:77 → 192.168.1.52<br/><br/>⚠️ Admin must manually<br/>configure every device!
    end

    Client1->>Server1: BOOTREQUEST<br/>━━━━━━━━━━━━━━━━━━<br/>Broadcast to 255.255.255.255<br/>MAC: aa:bb:cc:dd:ee:ff<br/>Message: "What is my IP address?"

    Note right of Server1: Looks up MAC address<br/>in configuration file<br/>Found: aa:bb:cc → 192.168.1.50

    Server1->>Client1: BOOTREPLY<br/>━━━━━━━━━━━━━━━━━━<br/>Your IP: 192.168.1.50<br/>Subnet: 255.255.255.0<br/>Gateway: 192.168.1.1<br/>Boot file: vmlinuz

    Note left of Client1: ✓ Configures with assigned IP<br/>✓ PERMANENT assignment<br/>✗ No lease mechanism<br/>✗ No automatic management<br/>✗ IP never recycled

    rect rgb(255, 220, 220)
        Note over Client1,Server1: ❌ PROBLEM: If MAC not in config file,<br/>client gets NO response and NO IP!<br/>❌ Wasted IPs when devices offline<br/>❌ Manual configuration nightmare
    end

    Note over Client2,Server2: <br/>═══════════════════════════════════════════════════<br/>📗 DHCP PROTOCOL (1993) - Dynamic, 4-Way Handshake<br/>═══════════════════════════════════════════════════

    participant Client2 as DHCP Client<br/>(MAC: 99:88:77:66:55:44)
    participant Server2 as DHCP Server<br/>(Has dynamic IP pool)

    rect rgb(230, 255, 230)
        Note right of Server2: IP Pool Configuration:<br/>═══════════════════<br/>Range: 192.168.1.100-200<br/>Available: 101 IPs<br/>Currently Leased: 0 IPs<br/><br/>✓ Fully automatic!<br/>✓ No manual config needed!
    end

    Note over Client2,Server2: 1️⃣ DISCOVER Phase

    Client2->>Server2: DHCP DISCOVER<br/>━━━━━━━━━━━━━━━━━━<br/>Broadcast to 255.255.255.255<br/>Source: 0.0.0.0:68<br/>MAC: 99:88:77:66:55:44<br/>XID: 0xABCD1234<br/>Message: "Any DHCP server available?"

    Note right of Server2: Selects IP from pool:<br/>Chose: 192.168.1.100<br/>Temporarily reserves it<br/>for this MAC address

    Note over Client2,Server2: 2️⃣ OFFER Phase

    Server2->>Client2: DHCP OFFER<br/>━━━━━━━━━━━━━━━━━━<br/>Broadcast to 255.255.255.255<br/>Your IP: 192.168.1.100<br/>XID: 0xABCD1234<br/>Lease: 3600 seconds (1 hour)<br/>Subnet: 255.255.255.0<br/>Gateway: 192.168.1.1<br/>DNS: 8.8.8.8<br/>Message: "I offer you this IP for 1 hour"

    Note left of Client2: Evaluates offer<br/>(May receive multiple offers<br/>from different servers)<br/>Decides to accept this one

    Note over Client2,Server2: 3️⃣ REQUEST Phase

    Client2->>Server2: DHCP REQUEST<br/>━━━━━━━━━━━━━━━━━━<br/>Broadcast to 255.255.255.255<br/>Source: 0.0.0.0:68<br/>XID: 0xABCD1234<br/>Requested IP: 192.168.1.100<br/>Server Identifier: 192.168.1.1<br/>Message: "I accept! Give me 192.168.1.100"

    Note right of Server2: Confirms allocation:<br/>Binds IP to MAC:<br/>192.168.1.100 ← 99:88:77:66:55:44<br/>Lease expires: NOW + 3600s<br/>Updates lease database

    Note over Client2,Server2: 4️⃣ ACKNOWLEDGE Phase

    Server2->>Client2: DHCP ACK<br/>━━━━━━━━━━━━━━━━━━<br/>Broadcast to 255.255.255.255<br/>Your IP: 192.168.1.100<br/>XID: 0xABCD1234<br/>Lease: 3600 seconds<br/>All configuration options<br/>Message: "Confirmed! Lease starts now!"

    Note left of Client2: ✓ Configures interface<br/>✓ TEMPORARY assignment<br/>✓ Automatic lease management<br/>✓ IP returned after expiry<br/>✓ Must renew periodically

    rect rgb(230, 255, 230)
        Note over Client2,Server2: ✅ BENEFIT: Unknown devices get IPs automatically!<br/>✅ IPs are recycled when devices leave!<br/>✅ Efficient use of limited IP address space!<br/>✅ Zero manual configuration needed!
    end

    Note over Client2,Server2: ⏰ 1 hour later...

    Note left of Client2: Lease expires<br/>Stops using 192.168.1.100<br/>IP returns to pool

    Note right of Server2: 192.168.1.100 now available<br/>Can be assigned to<br/>ANY device that requests it

    Note over Client2,Server2: 🔄 Client can get a DIFFERENT IP next time!<br/>This is why it's called "Dynamic"!

    Note over Client1,Server2: <br/>═══════════════════════════════════════════════════<br/>📊 KEY DIFFERENCES SUMMARY<br/>═══════════════════════════════════════════════════

    rect rgb(240, 240, 255)
        Note over Client1,Server2: BOOTP: 2 messages (Request/Reply)<br/>DHCP: 4 messages (DORA process)<br/><br/>BOOTP: Static assignment from config file<br/>DHCP: Dynamic assignment from IP pool<br/><br/>BOOTP: Permanent IP allocation<br/>DHCP: Temporary leases with expiration<br/><br/>BOOTP: Manual configuration required<br/>DHCP: Fully automatic, zero-touch<br/><br/>BOOTP: Wasted IPs (offline devices still "own" IPs)<br/>DHCP: Efficient recycling of IP addresses<br/><br/>BOOTP: Unknown devices get nothing<br/>DHCP: Any device can get an IP automatically
    end
```

### Key Points for Diagram 2:

**BOOTP Limitations:**
- Static mapping in config file
- Permanent assignments waste IP space
- Manual admin work for every device
- Unknown MACs get rejected

**DHCP Advantages:**
- Dynamic pool management
- Temporary leases enable recycling
- Zero-touch provisioning
- Scales to thousands of devices

---

## Diagram 3: Real-World DHCP Scenarios

This diagram covers six common scenarios and edge cases.

```mermaid
sequenceDiagram
    autonumber

    participant C as Client
    participant N as Network
    participant S1 as DHCP Server 1<br/>(192.168.1.1)
    participant S2 as DHCP Server 2<br/>(192.168.2.1)

    Note over C,S2: ══════════════════════════════════════════════════<br/>Scenario 1: Multiple DHCP Servers on Network<br/>══════════════════════════════════════════════════

    C->>N: DHCP DISCOVER<br/>━━━━━━━━━━━━━━━━━━<br/>XID: 0x11111111<br/>"I need an IP!"

    N->>S1: (Broadcast received)
    N->>S2: (Broadcast received)

    Note right of S1: Selects: 192.168.1.100
    Note right of S2: Selects: 192.168.2.50

    S1->>N: DHCP OFFER<br/>━━━━━━━━━━━━━━━━━━<br/>Your IP: 192.168.1.100<br/>Server: 192.168.1.1<br/>XID: 0x11111111

    S2->>N: DHCP OFFER<br/>━━━━━━━━━━━━━━━━━━<br/>Your IP: 192.168.2.50<br/>Server: 192.168.2.1<br/>XID: 0x11111111

    N->>C: (Both offers received)

    Note left of C: Evaluates both offers<br/>Picks first received<br/>(or best based on policy)<br/>Chooses Server 1

    C->>N: DHCP REQUEST<br/>━━━━━━━━━━━━━━━━━━<br/>Requested: 192.168.1.100<br/>Server ID: 192.168.1.1<br/>XID: 0x11111111<br/>"I choose Server 1!"

    N->>S1: (Broadcast received)
    N->>S2: (Broadcast received)

    Note right of S1: ✓ Sees request for itself<br/>Confirms allocation
    Note right of S2: ❌ Sees request for Server 1<br/>Releases 192.168.2.50<br/>back to its pool

    S1->>C: DHCP ACK<br/>━━━━━━━━━━━━━━━━━━<br/>Your IP: 192.168.1.100<br/>Confirmed!

    Note left of C: ✓ Configured with<br/>192.168.1.100 from Server 1

    Note over C,S2: ══════════════════════════════════════════════════<br/>Scenario 2: DHCP Pool Exhausted (No IPs Left)<br/>══════════════════════════════════════════════════

    Note right of S1: Pool Status:<br/>Range: 192.168.1.100-120<br/>Available: 0 IPs<br/>All 21 IPs are leased!

    C->>S1: DHCP DISCOVER<br/>━━━━━━━━━━━━━━━━━━<br/>XID: 0x22222222

    Note right of S1: ⚠️ No IPs available<br/>Cannot make offer

    S1->>C: DHCP NAK<br/>━━━━━━━━━━━━━━━━━━<br/>Message: "No addresses available"

    Note left of C: ❌ No IP assigned<br/>Options:<br/>1. Retry periodically<br/>2. Use link-local IP<br/>   (169.254.x.x)<br/>3. Report error to user

    Note over C,S2: ══════════════════════════════════════════════════<br/>Scenario 3: Client Reboots (Requests Previous IP)<br/>══════════════════════════════════════════════════

    Note left of C: Client reboots<br/>Remembers previous IP:<br/>192.168.1.100<br/>from Server 1

    C->>S1: DHCP REQUEST<br/>━━━━━━━━━━━━━━━━━━<br/>(SKIPS DISCOVER!)<br/>Requested: 192.168.1.100<br/>ciaddr: 192.168.1.100<br/>XID: 0x33333333<br/>"Can I have my old IP back?"

    alt IP Still Available for This Client
        Note right of S1: Checks lease database<br/>✓ 192.168.1.100 is still<br/>leased to this MAC
        S1->>C: DHCP ACK<br/>━━━━━━━━━━━━━━━━━━<br/>Your IP: 192.168.1.100<br/>"Yes! You can keep it"
        Note left of C: ✓ Quick reconnection<br/>Same IP as before<br/>No DISCOVER needed
    else IP No Longer Available
        Note right of S1: Checks lease database<br/>❌ 192.168.1.100 expired<br/>or leased to someone else
        S1->>C: DHCP NAK<br/>━━━━━━━━━━━━━━━━━━<br/>"That IP is not available"
        Note left of C: ❌ Must start from scratch
        C->>S1: DHCP DISCOVER<br/>━━━━━━━━━━━━━━━━━━<br/>"Need a new IP"
        S1->>C: DHCP OFFER<br/>Your IP: 192.168.1.105<br/>(Different IP)
    end

    Note over C,S2: ══════════════════════════════════════════════════<br/>Scenario 4: Client Shuts Down Gracefully (RELEASE)<br/>══════════════════════════════════════════════════

    Note left of C: User shuts down computer<br/>or disconnects from network<br/>Current IP: 192.168.1.100<br/>Lease: 2 hours remaining

    C->>S1: DHCP RELEASE<br/>━━━━━━━━━━━━━━━━━━<br/>Unicast to 192.168.1.1<br/>Releasing: 192.168.1.100<br/>"I'm done with this IP"

    Note right of S1: ✓ Immediately returns<br/>192.168.1.100 to pool<br/>Available for others NOW<br/>(not in 2 hours)

    Note over C,S1: 💡 Good network citizen!<br/>IP recycled immediately instead of<br/>waiting for lease to expire

    Note over C,S2: ══════════════════════════════════════════════════<br/>Scenario 5: IP Address Conflict Detected (DECLINE)<br/>══════════════════════════════════════════════════

    C->>S1: DHCP DISCOVER
    S1->>C: DHCP OFFER<br/>Your IP: 192.168.1.100
    C->>S1: DHCP REQUEST<br/>Requested: 192.168.1.100
    S1->>C: DHCP ACK<br/>Confirmed: 192.168.1.100

    Note left of C: Before using IP,<br/>performs ARP check:<br/>"Who has 192.168.1.100?"

    participant Rogue as Rogue Device<br/>(192.168.1.100)

    Rogue->>C: ARP REPLY<br/>━━━━━━━━━━━━━━━━━━<br/>"I have 192.168.1.100!"<br/>MAC: 99:88:77:66:55:44

    Note left of C: ⚠️ IP CONFLICT DETECTED!<br/>Another device already<br/>has this IP address

    C->>S1: DHCP DECLINE<br/>━━━━━━━━━━━━━━━━━━<br/>Unicast to 192.168.1.1<br/>Declining: 192.168.1.100<br/>Reason: Address in use<br/>"This IP is already taken!"

    Note right of S1: ⚠️ Marks 192.168.1.100 as BAD<br/>Removes from available pool<br/>Logs conflict for admin<br/>Investigation needed

    C->>S1: DHCP DISCOVER<br/>━━━━━━━━━━━━━━━━━━<br/>"I need a different IP"

    S1->>C: DHCP OFFER<br/>Your IP: 192.168.1.101<br/>(Different IP from pool)

    Note over C,S1: ✓ Conflict prevented!<br/>Duplicate IPs avoided

    Note over C,S2: ══════════════════════════════════════════════════<br/>Scenario 6: Lease Renewal Failure & Rebinding<br/>══════════════════════════════════════════════════

    Note left of C: Client has IP: 192.168.1.100<br/>Lease: 3600s (1 hour)<br/>From: Server 1

    Note over C,S2: ⏰ T = 1800s (50% of lease)

    C->>S1: DHCP REQUEST (Renewal)<br/>━━━━━━━━━━━━━━━━━━<br/>Unicast to 192.168.1.1<br/>Source: 192.168.1.100<br/>"Extend my lease?"

    Note right of S1: ❌ Server 1 is down<br/>or network issue<br/>No response

    Note left of C: ⚠️ No ACK received<br/>Keep using IP<br/>Wait for T2 time

    Note over C,S2: ⏰ T = 3150s (87.5% of lease)

    Note left of C: Enters REBINDING state<br/>Will try ANY server

    C->>N: DHCP REQUEST (Rebinding)<br/>━━━━━━━━━━━━━━━━━━<br/>BROADCAST to 255.255.255.255<br/>Source: 192.168.1.100<br/>"ANY server extend my lease?"

    N->>S2: (Broadcast received)

    Note right of S2: ✓ Server 2 can help<br/>Checks if IP is valid<br/>Extends the lease

    S2->>C: DHCP ACK<br/>━━━━━━━━━━━━━━━━━━<br/>From: 192.168.2.1<br/>Your IP: 192.168.1.100<br/>Lease: 3600s (renewed)<br/>"Lease extended!"

    Note left of C: ✓ Lease saved by Server 2!<br/>Timer resets<br/>Continue using IP

    Note over C,S2: If no server responds by T = 3600s (100%):

    rect rgb(255, 220, 220)
        Note left of C: ❌ LEASE EXPIRED<br/>MUST stop using IP<br/>Unconfigure interface<br/>Return to DISCOVER phase
    end
```

### Key Points for Diagram 3:

**Scenario 1 - Multiple Servers:**
- Client picks first/best offer
- Other servers release their offered IPs

**Scenario 2 - Pool Exhausted:**
- Server sends NAK or no response
- Client can use link-local IP (169.254.x.x)

**Scenario 3 - Reboot Optimization:**
- Client skips DISCOVER if it remembers previous IP
- Faster reconnection if IP still available

**Scenario 4 - Graceful Release:**
- RELEASE message returns IP immediately
- Good network citizenship

**Scenario 5 - IP Conflict:**
- ARP check before using IP
- DECLINE message if conflict found
- Server marks IP as problematic

**Scenario 6 - Lease Renewal Failure:**
- T1 (50%): Try original server
- T2 (87.5%): Try any server (rebind)
- 100%: Must stop using IP

---

## DHCP Message Types Reference

| Type | Value | Name | Purpose |
|------|-------|------|---------|
| 1 | 0x01 | DISCOVER | Client searches for servers |
| 2 | 0x02 | OFFER | Server offers IP to client |
| 3 | 0x03 | REQUEST | Client requests offered IP |
| 4 | 0x04 | DECLINE | Client rejects IP (conflict) |
| 5 | 0x05 | ACK | Server confirms assignment |
| 6 | 0x06 | NAK | Server denies request |
| 7 | 0x07 | RELEASE | Client releases IP |
| 8 | 0x08 | INFORM | Client requests parameters only |

---

## DHCP Packet Structure

```
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|     op (1)    |   htype (1)   |   hlen (1)    |   hops (1)    |
+---------------+---------------+---------------+---------------+
|                            xid (4)                            |
+-------------------------------+-------------------------------+
|           secs (2)            |           flags (2)           |
+-------------------------------+-------------------------------+
|                          ciaddr  (4)                          |
+---------------------------------------------------------------+
|                          yiaddr  (4)                          |
+---------------------------------------------------------------+
|                          siaddr  (4)                          |
+---------------------------------------------------------------+
|                          giaddr  (4)                          |
+---------------------------------------------------------------+
|                          chaddr  (16)                         |
+---------------------------------------------------------------+
|                          sname   (64)                         |
+---------------------------------------------------------------+
|                          file    (128)                        |
+---------------------------------------------------------------+
|                          options (variable)                   |
+---------------------------------------------------------------+
```

### Field Descriptions:

- **op** (1 byte): Message op code / message type (1=request, 2=reply)
- **htype** (1 byte): Hardware address type (1=Ethernet)
- **hlen** (1 byte): Hardware address length (6 for MAC)
- **hops** (1 byte): Client sets to zero
- **xid** (4 bytes): Transaction ID (random number to match requests/replies)
- **secs** (2 bytes): Seconds elapsed since client began process
- **flags** (2 bytes): Broadcast flag (0x8000 = broadcast)
- **ciaddr** (4 bytes): Client IP address (if known)
- **yiaddr** (4 bytes): 'Your' (client) IP address
- **siaddr** (4 bytes): Server IP address
- **giaddr** (4 bytes): Gateway IP address (for relay agents)
- **chaddr** (16 bytes): Client hardware address (MAC address)
- **sname** (64 bytes): Optional server host name
- **file** (128 bytes): Boot file name
- **options** (variable): DHCP options (starts with magic cookie 0x63825363)

---

## Common DHCP Options

| Option | Name | Description |
|--------|------|-------------|
| 1 | Subnet Mask | Network subnet mask |
| 3 | Router | Default gateway |
| 6 | DNS Server | Domain name servers |
| 15 | Domain Name | Domain name |
| 28 | Broadcast Address | Broadcast address |
| 50 | Requested IP | Client's requested IP |
| 51 | Lease Time | IP address lease time (seconds) |
| 53 | Message Type | DHCP message type (1-8) |
| 54 | Server Identifier | Server's IP address |
| 58 | Renewal Time (T1) | Time to renewal (50% of lease) |
| 59 | Rebinding Time (T2) | Time to rebinding (87.5% of lease) |
| 255 | End | Marks end of options |

---

## Lease Timeline Formulas

Given a lease time of **L** seconds:

- **T1 (Renewal time)** = L × 0.5 = 50% of lease
- **T2 (Rebinding time)** = L × 0.875 = 87.5% of lease
- **Lease expiration** = L × 1.0 = 100%

**Example:** For a 3600 second (1 hour) lease:
- T1 = 1800 seconds (30 minutes) - try unicast renewal
- T2 = 3150 seconds (52.5 minutes) - try broadcast rebinding
- Expiration = 3600 seconds (60 minutes) - must stop using IP

---

## How to Use This Document

### View in GitHub:
1. Create a file named `dhcp-guide.md`
2. Paste this content
3. Commit to GitHub
4. Diagrams render automatically!

### View in VS Code:
1. Install extension: "Markdown Preview Mermaid Support"
2. Open this file
3. Press `Ctrl+Shift+V` (or `Cmd+Shift+V` on Mac)
4. See rendered diagrams!

### View Online:
1. Go to https://mermaid.live/
2. Paste any diagram code block
3. See instant rendering!

### Generate PDF:
```bash
# Install mermaid-cli
npm install -g @mermaid-js/mermaid-cli

# Generate PDF
mmdc -i dhcp-guide.md -o dhcp-guide.pdf
```

---

## Testing with Python Code

Use the Python DHCP client and server code provided earlier to see these scenarios in action:

1. **Basic DORA** - Run server, then client
2. **Wireshark** - Capture packets and match to diagrams
3. **Multiple clients** - See pool management
4. **Lease expiry** - Wait and watch renewal

The sequence diagrams map directly to what you'll see in Wireshark!

---

## Further Reading

- **RFC 951** - Bootstrap Protocol (BOOTP)
- **RFC 2131** - Dynamic Host Configuration Protocol (DHCP)
- **RFC 2132** - DHCP Options and BOOTP Vendor Extensions

---

*Created as an educational guide to understanding BOOTP and DHCP protocols*