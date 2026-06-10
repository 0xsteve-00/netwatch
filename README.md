# 🛡️ netwatch

**Network Monitoring & Traffic Analyzer CLI** — Monitor connections, ping hosts, sweep subnets, trace routes, check bandwidth, and look up IP geolocation. All from your terminal.

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/0xsteve-00/netwatch?style=social)](https://github.com/0xsteve-00/netwatch)

---

## What is netwatch?

**Problem:** You need to monitor your network, diagnose connectivity issues, discover devices, or check bandwidth — but switching between `netstat`, `ping`, `traceroute`, `ifconfig`, and various web tools is tedious.

**Solution:** `netwatch` combines everything into one beautiful CLI with rich terminal output, visual charts, and actionable insights.

---

## 🚀 Quick Start

```bash
# Install
pip install netwatch

# See active connections
netwatch connections

# Ping a host with visual stats
netwatch ping google.com

# Discover devices on your network
netwatch sweep 192.168.1.0/24

# Trace route to a server
netwatch traceroute cloudflare.com

# Monitor real-time bandwidth
netwatch bandwidth

# Look up IP geolocation
netwatch lookup 8.8.8.8

# List network interfaces
netwatch interfaces
```

---

## 📋 Commands

| Command | What It Does |
|---------|-------------|
| `netwatch connections` | 📡 Active connections — protocol, address, status, process name |
| `netwatch ping <host>` | 🏓 Enhanced ping — min/avg/max/jitter + visual bar chart |
| `netwatch sweep <subnet>` | 🔍 Ping sweep — discover live hosts with hostname & latency |
| `netwatch traceroute <host>` | 🗺️ Traceroute — trace packet path with per-hop RTT |
| `netwatch interfaces` | 🖧 Network interfaces — IP, MAC, speed, MTU, TX/RX stats |
| `netwatch bandwidth` | 📊 Bandwidth monitor — real-time upload/download with timeline |
| `netwatch lookup <ip>` | 🌍 IP lookup — geolocation, ISP, org, AS number (free API) |

---

## 💡 Use Cases

### 🔍 Network Troubleshooting
```bash
# Check what's connected
netwatch connections -s ESTABLISHED

# Is the server reachable? How's the latency?
netwatch ping api.example.com -c 20

# Where does traffic go?
netwatch traceroute example.com
```

### 🏠 Home Network Discovery
```bash
# Find all devices on your network
netwatch sweep 192.168.1.0/24

# Check your network interfaces
netwatch interfaces
```

### 📊 Bandwidth Monitoring
```bash
# Monitor for 30 seconds, sample every 2s
netwatch bandwidth -d 30 -i 2
```

### 🌍 IP Investigation
```bash
# Who owns this IP? Where is it?
netwatch lookup 1.1.1.1
```

---

## ⚙️ Options

```bash
# Ping options
netwatch ping <host> -c <count>      # Number of pings (default: 10)

# Sweep
netwatch sweep <subnet>              # e.g., 192.168.1.0/24

# Traceroute
netwatch traceroute <host> -m <max>  # Max hops (default: 30)

# Connections filter
netwatch connections -s ESTABLISHED  # LISTEN, TIME_WAIT, CLOSE_WAIT

# Bandwidth options
netwatch bandwidth -d <seconds>      # Duration (default: 10)
netwatch bandwidth -i <interval>     # Sample interval (default: 1.0)
```

---

## 🔧 Requirements

- Python 3.9+
- No API keys needed (uses free ip-api.com for lookups)
- Works on Linux, macOS, and Windows

### Dependencies
- `click` — CLI framework
- `rich` — Beautiful terminal output
- `httpx` — HTTP client for IP lookups
- `psutil` — System & network info

---

## 📦 Install from Source

```bash
git clone https://github.com/0xsteve-00/netwatch.git
cd netwatch
pip install -e .
```

---

## ⭐ Support

If you find netwatch useful, give it a star! It helps others discover the project.

[![Star this repo](https://img.shields.io/github/stars/0xsteve-00/netwatch?style=social)](https://github.com/0xsteve-00/netwatch)

👉 [**⭐ Star netwatch on GitHub**](https://github.com/0xsteve-00/netwatch)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
