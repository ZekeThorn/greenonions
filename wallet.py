"""
GREEN ONIONS — Wallet Engine
Manages wallets, addresses, balances, and key pairs.
"""

import time
import random
from datetime import datetime, timezone

from config import SUPPORTED_COINS, BASE_PRICES
from utils import (
    generate_address, generate_privkey_hex, generate_pubkey_hex,
    format_coin, format_usd, short_addr, timestamp_now, epoch_now,
)


class Wallet:
    """Represents a single cryptocurrency wallet."""

    def __init__(self, coin, logger):
        self.coin = coin
        self.log = logger
        self.created_at = timestamp_now()
        self.coin_config = SUPPORTED_COINS[coin]

        # Generate keys
        self.log.trace("WALLET", f"Initializing {coin} wallet object...")
        self.log.debug("WALLET", f"Generating private key for {coin} wallet...")
        self.private_key = generate_privkey_hex()
        self.log.trace("WALLET", f"Private key generated", data={"key_len": 64, "entropy_source": "CSPRNG"})

        self.log.debug("WALLET", f"Deriving public key from private key...")
        self.public_key = generate_pubkey_hex()
        self.log.trace("WALLET", f"Public key derived", data={
            "pubkey": self.public_key[:16] + "...",
            "format": "compressed",
            "curve": "secp256k1",
        })

        self.log.debug("WALLET", f"Deriving {coin} address from public key...")
        self.address = generate_address(coin)
        self.log.info("WALLET", f"Address generated: {short_addr(self.address)}", data={
            "coin": coin,
            "address": self.address,
            "derivation": "m/44'/0'/0'/0/0",
        })

        self.balance = 0.0
        self.pending_balance = 0.0
        self.transactions = []
        self.address_book = [self.address]

        self.log.info("WALLET", f"{coin} wallet initialized successfully", data={
            "address": short_addr(self.address),
            "balance": format_coin(0, coin),
            "created_at": self.created_at,
        })

    def deposit(self, amount, source="external"):
        """Simulate receiving funds."""
        self.log.separator(f"DEPOSIT → {self.coin}")
        self.log.info("WALLET", f"Incoming deposit detected for {self.coin}", data={
            "amount": format_coin(amount, self.coin),
            "source": source,
            "dest_address": short_addr(self.address),
        })

        self.log.debug("WALLET", "Verifying transaction signature...")
        time.sleep(random.uniform(0.1, 0.3))
        self.log.trace("WALLET", "Signature verification passed", data={"algo": "ECDSA", "valid": True})

        self.log.debug("WALLET", "Checking double-spend protection...")
        time.sleep(random.uniform(0.05, 0.15))
        self.log.trace("WALLET", "No double-spend detected", data={"utxo_check": "clean"})

        old_bal = self.balance
        self.balance += amount
        usd_val = amount * BASE_PRICES.get(self.coin, 0)

        tx_record = {
            "type": "deposit",
            "amount": amount,
            "timestamp": timestamp_now(),
            "epoch": epoch_now(),
            "source": source,
            "balance_before": old_bal,
            "balance_after": self.balance,
            "usd_value": usd_val,
        }
        self.transactions.append(tx_record)

        self.log.info("WALLET", f"Deposit confirmed: {format_coin(amount, self.coin)}", data={
            "usd_value": format_usd(usd_val),
            "balance_before": format_coin(old_bal, self.coin),
            "balance_after": format_coin(self.balance, self.coin),
            "tx_count": len(self.transactions),
        })
        return tx_record

    def withdraw(self, amount, dest_address):
        """Simulate sending funds."""
        self.log.separator(f"WITHDRAW ← {self.coin}")
        self.log.info("WALLET", f"Withdrawal request for {self.coin}", data={
            "amount": format_coin(amount, self.coin),
            "dest": short_addr(dest_address),
            "source": short_addr(self.address),
        })

        if amount > self.balance:
            self.log.error("WALLET", "Insufficient funds for withdrawal", data={
                "requested": format_coin(amount, self.coin),
                "available": format_coin(self.balance, self.coin),
                "deficit": format_coin(amount - self.balance, self.coin),
            })
            return None

        fee_min, fee_max = self.coin_config["fee_range"]
        fee = random.uniform(fee_min, fee_max)
        total = amount + fee

        if total > self.balance:
            self.log.error("WALLET", "Insufficient funds after fee calculation", data={
                "amount": format_coin(amount, self.coin),
                "fee": format_coin(fee, self.coin),
                "total_needed": format_coin(total, self.coin),
                "available": format_coin(self.balance, self.coin),
            })
            return None

        self.log.debug("WALLET", "Calculating network fee...", data={
            "fee": format_coin(fee, self.coin),
            "fee_rate": f"{fee/amount*100:.4f}%",
            "priority": "medium",
        })

        self.log.debug("WALLET", "Constructing raw transaction...")
        time.sleep(random.uniform(0.1, 0.3))
        self.log.trace("WALLET", "Transaction inputs selected", data={
            "inputs": 1,
            "outputs": 2,
            "size_bytes": random.randint(220, 380),
        })

        self.log.debug("WALLET", "Signing transaction with private key...")
        time.sleep(random.uniform(0.1, 0.2))
        self.log.trace("WALLET", "Transaction signed", data={"algo": "ECDSA-secp256k1"})

        old_bal = self.balance
        self.balance -= total
        usd_val = amount * BASE_PRICES.get(self.coin, 0)

        tx_record = {
            "type": "withdrawal",
            "amount": amount,
            "fee": fee,
            "total_deducted": total,
            "dest_address": dest_address,
            "timestamp": timestamp_now(),
            "epoch": epoch_now(),
            "balance_before": old_bal,
            "balance_after": self.balance,
            "usd_value": usd_val,
        }
        self.transactions.append(tx_record)

        self.log.info("WALLET", f"Withdrawal broadcast: {format_coin(amount, self.coin)}", data={
            "dest": short_addr(dest_address),
            "fee": format_coin(fee, self.coin),
            "balance_after": format_coin(self.balance, self.coin),
            "usd_value": format_usd(usd_val),
        })
        return tx_record

    def generate_new_address(self):
        """Generate a new receiving address for this wallet."""
        self.log.debug("WALLET", f"Generating new {self.coin} receiving address...")
        addr = generate_address(self.coin)
        self.address_book.append(addr)
        self.log.info("WALLET", f"New address added: {short_addr(addr)}", data={
            "address": addr,
            "address_index": len(self.address_book) - 1,
            "total_addresses": len(self.address_book),
        })
        return addr

    def get_info(self):
        """Return wallet summary dict."""
        usd = self.balance * BASE_PRICES.get(self.coin, 0)
        return {
            "coin": self.coin,
            "name": self.coin_config["name"],
            "address": self.address,
            "balance": self.balance,
            "balance_formatted": format_coin(self.balance, self.coin),
            "usd_value": format_usd(usd),
            "pending": self.pending_balance,
            "tx_count": len(self.transactions),
            "addresses": len(self.address_book),
            "created_at": self.created_at,
        }


class WalletManager:
    """Manages multiple crypto wallets."""

    def __init__(self, logger):
        self.log = logger
        self.wallets = {}
        self.log.info("WALLET-MGR", "Wallet manager initialized", data={
            "supported_coins": list(SUPPORTED_COINS.keys()),
        })

    def create_wallet(self, coin):
        """Create a new wallet for the given coin."""
        coin = coin.upper()
        if coin not in SUPPORTED_COINS:
            self.log.error("WALLET-MGR", f"Unsupported coin: {coin}", data={
                "supported": list(SUPPORTED_COINS.keys()),
            })
            return None

        if coin in self.wallets:
            self.log.warn("WALLET-MGR", f"Wallet for {coin} already exists", data={
                "address": short_addr(self.wallets[coin].address),
            })
            return self.wallets[coin]

        self.log.separator(f"CREATE WALLET: {coin}")
        self.log.info("WALLET-MGR", f"Creating new {coin} wallet...", data={
            "coin": coin,
            "name": SUPPORTED_COINS[coin]["name"],
        })

        wallet = Wallet(coin, self.log)
        self.wallets[coin] = wallet

        self.log.info("WALLET-MGR", f"{coin} wallet ready", data={
            "address": short_addr(wallet.address),
            "total_wallets": len(self.wallets),
        })
        return wallet

    def get_wallet(self, coin):
        """Get wallet by coin type."""
        coin = coin.upper()
        return self.wallets.get(coin)

    def get_total_usd_value(self):
        """Calculate total portfolio value in USD."""
        total = 0.0
        for coin, w in self.wallets.items():
            total += w.balance * BASE_PRICES.get(coin, 0)
        return total

    def list_wallets(self):
        """Return info for all wallets."""
        return {coin: w.get_info() for coin, w in self.wallets.items()}
