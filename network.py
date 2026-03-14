"""
GREEN ONIONS — Network Simulator
Simulates Tor bootstrap, peer connections, and relay communication.
"""

import time
import random

from config import (
    TOR_BOOTSTRAP_STEPS, RELAY_IPS, ONION_ADDRESSES,
    PEER_USER_AGENTS, generate_session_id, generate_node_id,
)
from utils import timestamp_now


class NetworkSimulator:
    """Simulates Tor network connectivity and peer management."""

    def __init__(self, logger):
        self.log = logger
        self.connected = False
        self.circuit_id = None
        self.guard_node = None
        self.middle_node = None
        self.exit_node = None
        self.peers = []
        self.bytes_sent = 0
        self.bytes_received = 0

        self.log.info("NETWORK", "Network simulator initialized", data={
            "tor_version": "0.4.8.12",
            "protocol": "onion-v3",
        })

    def bootstrap_tor(self):
        """Simulate the full Tor bootstrap sequence."""
        self.log.separator("TOR BOOTSTRAP")
        self.log.info("NETWORK", "Starting Tor bootstrap sequence...", data={
            "config": "torrc.default",
            "socks_port": 9050,
            "control_port": 9051,
        })

        self.log.debug("NETWORK", "Loading Tor configuration...")
        time.sleep(random.uniform(0.1, 0.3))
        self.log.trace("NETWORK", "Config loaded: 47 directives parsed")

        self.log.debug("NETWORK", "Opening SOCKS listener on 127.0.0.1:9050...")
        time.sleep(random.uniform(0.05, 0.15))
        self.log.trace("NETWORK", "SOCKS listener bound successfully")

        for pct, tag, desc in TOR_BOOTSTRAP_STEPS:
            self.log.info("NETWORK", f"BOOTSTRAP {pct}% ({tag}): {desc}")
            time.sleep(random.uniform(0.08, 0.35))

            # Extra verbose details at certain steps
            if pct == 25:
                self.log.trace("NETWORK", "Downloading consensus from directory authority", data={
                    "authority": random.choice(RELAY_IPS),
                    "consensus_age": f"{random.randint(30, 300)}s",
                })
            elif pct == 45:
                self.log.trace("NETWORK", f"Fetching relay descriptors", data={
                    "relays_total": random.randint(6000, 9500),
                    "bandwidth_authorities": 9,
                })
            elif pct == 75:
                self.guard_node = {
                    "ip": random.choice(RELAY_IPS),
                    "fingerprint": generate_node_id(),
                    "bandwidth": f"{random.randint(10, 500)} Mbit/s",
                }
                self.log.info("NETWORK", "Guard node selected", data=self.guard_node)
            elif pct == 85:
                self.middle_node = {
                    "ip": random.choice(RELAY_IPS),
                    "fingerprint": generate_node_id(),
                }
                self.exit_node = {
                    "ip": random.choice(RELAY_IPS),
                    "fingerprint": generate_node_id(),
                }
                self.circuit_id = random.randint(10000, 99999)
                self.log.info("NETWORK", "Tor circuit built", data={
                    "circuit_id": self.circuit_id,
                    "hops": 3,
                    "guard": self.guard_node["ip"],
                    "middle": self.middle_node["ip"],
                    "exit": self.exit_node["ip"],
                })
            elif pct == 100:
                self.connected = True
                self.log.notice("NETWORK", "Tor connection established successfully", data={
                    "circuit_id": self.circuit_id,
                    "latency": f"{random.randint(120, 800)}ms",
                    "encryption": "AES-256-CTR + curve25519",
                })

        self.log.info("NETWORK", "Bootstrap complete — network layer ready")
        return True

    def discover_peers(self, count=None):
        """Simulate discovering peers on the network."""
        if count is None:
            count = random.randint(4, 10)
        self.log.separator("PEER DISCOVERY")
        self.log.info("NETWORK", f"Discovering peers on the overlay network...", data={
            "target_peers": count,
            "protocol": "onion-mesh-v2",
        })

        for i in range(count):
            time.sleep(random.uniform(0.1, 0.4))
            peer = {
                "id": generate_node_id()[:16],
                "onion": random.choice(ONION_ADDRESSES),
                "user_agent": random.choice(PEER_USER_AGENTS),
                "latency": f"{random.randint(50, 2000)}ms",
                "version": f"{random.randint(1,4)}.{random.randint(0,9)}.{random.randint(0,9)}",
                "last_seen": timestamp_now(),
            }
            self.peers.append(peer)
            self.log.info("NETWORK", f"Peer connected: {peer['id']}", data={
                "onion": peer["onion"][:20] + "...",
                "agent": peer["user_agent"],
                "latency": peer["latency"],
            })

        self.log.info("NETWORK", f"Peer discovery complete: {len(self.peers)} peers", data={
            "total_peers": len(self.peers),
            "avg_latency": f"{sum(int(p['latency'][:-2]) for p in self.peers) // len(self.peers)}ms",
        })
        return self.peers

    def simulate_traffic(self, kb_sent=None, kb_received=None):
        """Simulate network traffic."""
        if kb_sent is None:
            kb_sent = random.randint(1, 50)
        if kb_received is None:
            kb_received = random.randint(1, 100)
        self.bytes_sent += kb_sent * 1024
        self.bytes_received += kb_received * 1024
        self.log.trace("NETWORK", "Traffic update", data={
            "sent": f"{kb_sent} KB",
            "received": f"{kb_received} KB",
            "total_sent": f"{self.bytes_sent / 1024:.1f} KB",
            "total_received": f"{self.bytes_received / 1024:.1f} KB",
        })

    def get_status(self):
        """Return network status summary."""
        return {
            "connected": self.connected,
            "circuit_id": self.circuit_id,
            "guard_node": self.guard_node["ip"] if self.guard_node else None,
            "peers": len(self.peers),
            "bytes_sent": self.bytes_sent,
            "bytes_received": self.bytes_received,
        }
