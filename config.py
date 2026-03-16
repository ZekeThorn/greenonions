"""
GREEN ONIONS — Configuration Constants
Dark web crypto manager
"""

import os
import random
import string

# ── Application ──────────────────────────────────────────
APP_NAME = "GREEN ONIONS"
VERSION = "3.7.1-onion"
BUILD = "2026.03.09-nightly"
CODENAME = "phantom-ledger"

# ── Network ─────────────────────────────────────────────
TOR_BOOTSTRAP_STEPS = [
    (5,  "TAG:conn", "Connecting to a]relay... done"),
    (10, "TAG:conn_or", "Establishing an encrypted directory connection"),
    (15, "TAG:handshake", "Handshake with directory server completed"),
    (20, "TAG:onehop_create", "Establishing a one-hop circuit for dir info"),
    (25, "TAG:requesting_status", "Asking for networkstatus consensus"),
    (30, "TAG:loading_status", "Loading networkstatus consensus"),
    (40, "TAG:loading_keys", "Loading authority key certs"),
    (45, "TAG:requesting_descriptors", "Loading relay descriptors for 0/9049 relays"),
    (50, "TAG:loading_descriptors", "Loading relay descriptors"),
    (55, "TAG:loading_descriptors", "Loading relay descriptors for new relays"),
    (60, "TAG:enough_dirinfo", "Enough directory information to build circuits"),
    (65, "TAG:ap_conn_pt", "Connecting to a]relay to build circuits"),
    (70, "TAG:ap_conn_done_pt", "Connected to relay"),
    (75, "TAG:ap_conn", "Connecting to entry guard node"),
    (80, "TAG:ap_conn_done", "Connected to entry guard"),
    (85, "TAG:circuit_create", "Establishing a Tor circuit"),
    (90, "TAG:done", "Circuit established successfully"),
    (95, "TAG:ap_handshake", "Performing handshake with exit relay"),
    (100, "TAG:done", "Bootstrap complete — connected to Tor network"),
]

RELAY_IPS = [
    "198.51.100.14", "203.0.113.42", "192.0.2.88", "198.51.100.201",
    "203.0.113.7", "192.0.2.155", "198.51.100.99", "203.0.113.180",
    "192.0.2.33", "198.51.100.67", "100.64.0.12", "100.64.0.88",
]

ONION_ADDRESSES = [
    "pf3e7rkj5tuvaxzt2s6xqbmg4hc4ne7y5ox6b3qpkhsadijwxz7mqad.onion",
    "jkhb3t4wy6rz8n2oq9xmvdlcfs5ga7upe1i0j6hk4ywz3lnro8btgqd.onion",
    "v7hx9r3wntm2gz6sdy4kc1qf0elj5au8bopi3xkw9rz7h6jndg4mqtv.onion",
    "w3m5kx8rq7znjhg6tdvy2s0cf4l1bou9piae3xkw8r6z5jnhm7gdtqv.onion",
]

# ── Crypto Config ────────────────────────────────────────
SUPPORTED_COINS = {
    "BTC": {
        "name": "Bitcoin",
        "symbol": "BTC",
        "prefix": ["1", "3", "bc1q"],
        "addr_len": 34,
        "confirmations_required": 3,
        "avg_block_time": 600,
        "fee_range": (0.00005, 0.0008),
    },
    "XMR": {
        "name": "Monero",
        "symbol": "XMR",
        "prefix": ["4"],
        "addr_len": 95,
        "confirmations_required": 10,
        "avg_block_time": 120,
        "fee_range": (0.00001, 0.00015),
    },
    "ETH": {
        "name": "Ethereum",
        "symbol": "ETH",
        "prefix": ["0x"],
        "addr_len": 42,
        "confirmations_required": 12,
        "avg_block_time": 12,
        "fee_range": (0.001, 0.025),
    },
    "LTC": {
        "name": "Litecoin",
        "symbol": "LTC",
        "prefix": ["L", "M", "ltc1q"],
        "addr_len": 34,
        "confirmations_required": 6,
        "avg_block_time": 150,
        "fee_range": (0.0001, 0.001),
    },
    "LTTC": {
        "name": "Latte Coin",
        "symbol": "LTTC",
        "prefix": ["Lt", "lttc1"],
        "addr_len": 42,
        "confirmations_required": 4,
        "avg_block_time": 30,
        "fee_range": (0.00001, 0.0005),
    },
}

# ── Market Prices (USD) ─────────────────────────────────
BASE_PRICES = {
    "BTC": 97_450.00,
    "XMR": 215.80,
    "ETH": 3_820.00,
    "LTC": 112.50,
    "LTTC": 0.0847,
}

# ── Mixer Config ─────────────────────────────────────────
MIXER_MIN_HOPS = 3
MIXER_MAX_HOPS = 7
MIXER_FEE_PERCENT = 1.5
MIXER_POOLS = [
    "pool-alpha-9f3c", "pool-bravo-2e8a", "pool-charlie-7d1b",
    "pool-delta-4c6f", "pool-echo-8a2d", "pool-foxtrot-1e9c",
]
MIXER_DELAY_RANGE = (0.3, 1.5)  # seconds between hops

# ── Logging ──────────────────────────────────────────────
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
LOG_FILE = os.path.join(LOG_DIR, "greenonions.log")
MAX_LOG_SIZE = 10 * 1024 * 1024  # 10 MB

# ── Peers ───────────────────────────────────────────────
PEER_USER_AGENTS = [
    "GreenOnions/3.7.1", "CryptoNode/2.4.0", "DarkPool/1.8.3",
    "PhantomWallet/4.1.0", "ShadowRelay/0.9.7", "OnionVault/2.2.1",
]


def generate_session_id():
    """Generate a random hex session ID."""
    return ''.join(random.choices('0123456789abcdef', k=32))


def generate_node_id():
    """Generate a random node fingerprint."""
    return ''.join(random.choices('0123456789ABCDEF', k=40))
