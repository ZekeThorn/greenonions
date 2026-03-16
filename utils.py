"""
GREEN ONIONS — Utility Functions
Address generation, hashing, formatting.
"""

import random
import hashlib
import time
import string
from datetime import datetime, timezone


# ── Address Generation ──────────────────────────────────

def generate_btc_address():
    """Generate a realistic-looking BTC address."""
    prefix = random.choice(["1", "3", "bc1q"])
    charset = string.ascii_letters + string.digits
    if prefix == "bc1q":
        charset = string.ascii_lowercase + string.digits
        body_len = 38 - len(prefix)
    else:
        body_len = 34 - len(prefix)
    body = ''.join(random.choices(charset, k=body_len))
    return prefix + body


def generate_xmr_address():
    """Generate a realistic-looking XMR address."""
    charset = string.ascii_letters + string.digits
    return "4" + ''.join(random.choices(charset, k=94))


def generate_eth_address():
    """Generate a realistic-looking ETH address."""
    return "0x" + ''.join(random.choices('0123456789abcdef', k=40))


def generate_ltc_address():
    """Generate a realistic-looking LTC address."""
    prefix = random.choice(["L", "M", "ltc1q"])
    charset = string.ascii_letters + string.digits
    if prefix == "ltc1q":
        charset = string.ascii_lowercase + string.digits
        body_len = 39 - len(prefix)
    else:
        body_len = 34 - len(prefix)
    body = ''.join(random.choices(charset, k=body_len))
    return prefix + body


def generate_lttc_address():
    """Generate a realistic-looking LTTC (Latte Coin) address."""
    prefix = random.choice(["Lt", "lttc1"])
    charset = string.ascii_letters + string.digits
    if prefix == "lttc1":
        charset = string.ascii_lowercase + string.digits
        body_len = 37
    else:
        body_len = 40
    body = ''.join(random.choices(charset, k=body_len))
    return prefix + body


ADDRESS_GENERATORS = {
    "BTC": generate_btc_address,
    "XMR": generate_xmr_address,
    "ETH": generate_eth_address,
    "LTC": generate_ltc_address,
    "LTTC": generate_lttc_address,
}


def generate_address(coin):
    """Generate an address for the given coin type."""
    gen = ADDRESS_GENERATORS.get(coin)
    if gen:
        return gen()
    return "0x" + ''.join(random.choices('0123456789abcdef', k=40))


# ── Hash / TX ID Generation ────────────────────────────

def generate_txid():
    """Generate a realistic transaction hash."""
    seed = f"{time.time()}{random.random()}".encode()
    return hashlib.sha256(seed).hexdigest()


def generate_block_hash():
    """Generate a realistic block hash."""
    seed = f"block-{time.time()}-{random.randint(0, 999999)}".encode()
    return "0000" + hashlib.sha256(seed).hexdigest()[4:]


def generate_privkey_hex():
    """Generate a fake private key (hex)."""
    return ''.join(random.choices('0123456789abcdef', k=64))


def generate_pubkey_hex():
    """Generate a fake public key (hex, compressed-style)."""
    prefix = random.choice(["02", "03"])
    return prefix + ''.join(random.choices('0123456789abcdef', k=64))


# ── Formatting ──────────────────────────────────────────

def format_coin(amount, symbol):
    """Format a coin amount with appropriate precision."""
    if symbol in ("BTC", "LTC"):
        return f"{amount:.8f} {symbol}"
    elif symbol == "XMR":
        return f"{amount:.12f} {symbol}"
    elif symbol == "ETH":
        return f"{amount:.18f} {symbol}"
    return f"{amount} {symbol}"


def format_usd(amount):
    """Format a USD amount."""
    return f"${amount:,.2f}"


def short_addr(addr, chars=8):
    """Shorten an address for display."""
    if len(addr) <= chars * 2 + 3:
        return addr
    return f"{addr[:chars]}...{addr[-chars:]}"


def short_hash(h, chars=8):
    """Shorten a hash for display."""
    return f"{h[:chars]}...{h[-chars:]}" if len(h) > chars * 2 + 3 else h


def timestamp_now():
    """Return current UTC ISO timestamp."""
    return datetime.now(timezone.utc).isoformat()


def epoch_now():
    """Return current epoch time."""
    return int(time.time())


# ── Crypto Operations ───────────────────────────────────

def simulate_signature():
    """Generate a fake ECDSA signature hex."""
    r = ''.join(random.choices('0123456789abcdef', k=64))
    s = ''.join(random.choices('0123456789abcdef', k=64))
    return f"30440220{r}0220{s}"


def simulate_merkle_root():
    """Generate a fake merkle root."""
    seed = f"merkle-{time.time()}-{random.random()}".encode()
    return hashlib.sha256(seed).hexdigest()


def simulate_nonce():
    """Generate a random nonce."""
    return random.randint(0, 0xFFFFFFFF)
