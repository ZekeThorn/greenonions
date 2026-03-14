"""
GREEN ONIONS — Blockchain Simulator
Simulates blocks, confirmations, mempool, and transaction lifecycle.
"""

import time
import random
import threading

from config import SUPPORTED_COINS, generate_node_id
from utils import (
    generate_txid, generate_block_hash, simulate_merkle_root,
    simulate_nonce, short_hash, timestamp_now, epoch_now,
)


class Transaction:
    """A blockchain transaction."""

    STATUS_PENDING = "pending"
    STATUS_MEMPOOL = "in_mempool"
    STATUS_CONFIRMING = "confirming"
    STATUS_CONFIRMED = "confirmed"
    STATUS_FAILED = "failed"

    def __init__(self, coin, sender, receiver, amount, fee, logger):
        self.log = logger
        self.coin = coin
        self.txid = generate_txid()
        self.sender = sender
        self.receiver = receiver
        self.amount = amount
        self.fee = fee
        self.status = self.STATUS_PENDING
        self.confirmations = 0
        self.required_confirmations = SUPPORTED_COINS[coin]["confirmations_required"]
        self.created_at = timestamp_now()
        self.confirmed_at = None
        self.block_hash = None
        self.block_height = None
        self.size_bytes = random.randint(180, 520)
        self.weight = self.size_bytes * 4

        self.log.info("BLOCKCHAIN", f"Transaction created: {short_hash(self.txid)}", data={
            "txid": self.txid,
            "coin": coin,
            "amount": amount,
            "fee": fee,
            "size": f"{self.size_bytes} bytes",
            "status": self.status,
        })

    def to_dict(self):
        return {
            "txid": self.txid,
            "coin": self.coin,
            "sender": self.sender,
            "receiver": self.receiver,
            "amount": self.amount,
            "fee": self.fee,
            "status": self.status,
            "confirmations": self.confirmations,
            "required_confirmations": self.required_confirmations,
            "created_at": self.created_at,
            "confirmed_at": self.confirmed_at,
            "block_hash": self.block_hash,
            "block_height": self.block_height,
            "size_bytes": self.size_bytes,
        }


class Block:
    """A block in the blockchain."""

    def __init__(self, height, prev_hash, transactions, logger):
        self.log = logger
        self.height = height
        self.hash = generate_block_hash()
        self.prev_hash = prev_hash
        self.merkle_root = simulate_merkle_root()
        self.nonce = simulate_nonce()
        self.timestamp = epoch_now()
        self.tx_count = len(transactions)
        self.transactions = transactions
        self.size = sum(tx.size_bytes for tx in transactions) + random.randint(80, 200)
        self.miner = f"pool-{random.choice(['antpool','f2pool','foundry','viabtc','binance','mara'])}"

        self.log.info("BLOCKCHAIN", f"Block #{height} mined: {short_hash(self.hash)}", data={
            "height": height,
            "hash": self.hash,
            "prev_hash": short_hash(prev_hash),
            "merkle_root": short_hash(self.merkle_root),
            "nonce": hex(self.nonce),
            "tx_count": self.tx_count,
            "size": f"{self.size} bytes",
            "miner": self.miner,
        })


class Blockchain:
    """Blockchain with mempool and confirmation tracking."""

    def __init__(self, logger):
        self.log = logger
        self.blocks = []
        self.mempool = []
        self.confirmed_txs = []
        self.all_txs = {}
        self._block_height = random.randint(820000, 890000)
        self._prev_hash = generate_block_hash()
        self._running = False
        self._thread = None

        self.log.info("BLOCKCHAIN", "Blockchain simulator initialized", data={
            "starting_height": self._block_height,
            "genesis_hash": short_hash(self._prev_hash),
        })

    def submit_transaction(self, coin, sender, receiver, amount, fee):
        """Submit a new transaction to the mempool."""
        self.log.separator(f"TX SUBMIT: {coin}")

        tx = Transaction(coin, sender, receiver, amount, fee, self.log)
        self.all_txs[tx.txid] = tx

        # Simulate propagation
        self.log.debug("BLOCKCHAIN", "Broadcasting transaction to network...")
        time.sleep(random.uniform(0.1, 0.4))

        peer_count = random.randint(5, 18)
        self.log.trace("BLOCKCHAIN", f"Transaction propagated to {peer_count} peers", data={
            "txid": short_hash(tx.txid),
            "peers_notified": peer_count,
        })

        # Add to mempool
        self.log.debug("BLOCKCHAIN", "Adding transaction to local mempool...")
        tx.status = Transaction.STATUS_MEMPOOL
        self.mempool.append(tx)

        self.log.info("BLOCKCHAIN", f"Transaction in mempool: {short_hash(tx.txid)}", data={
            "mempool_size": len(self.mempool),
            "mempool_bytes": sum(t.size_bytes for t in self.mempool),
            "status": tx.status,
        })

        return tx

    def mine_block(self):
        """Simulate mining a new block with pending transactions."""
        if not self.mempool:
            self.log.trace("BLOCKCHAIN", "Mempool empty, no block to mine")
            return None

        self.log.separator("BLOCK MINING")
        self._block_height += 1

        # Select transactions for block
        block_txs = list(self.mempool)
        self.mempool.clear()

        self.log.debug("BLOCKCHAIN", f"Mining block #{self._block_height}...", data={
            "tx_count": len(block_txs),
            "target_difficulty": f"0x{'0'*4}{'f'*60}",
        })

        # Simulate mining work
        attempts = random.randint(1000, 50000)
        self.log.trace("BLOCKCHAIN", f"Proof-of-work: {attempts:,} hash attempts", data={
            "hashrate": f"{random.uniform(50, 400):.1f} TH/s",
            "nonce_range": f"0x{random.randint(0, 0xFFFF):04x} - 0x{random.randint(0xFFFF, 0xFFFFFFFF):08x}",
        })
        time.sleep(random.uniform(0.2, 0.6))

        block = Block(self._block_height, self._prev_hash, block_txs, self.log)
        self.blocks.append(block)
        self._prev_hash = block.hash

        # Update transactions
        for tx in block_txs:
            tx.status = Transaction.STATUS_CONFIRMING
            tx.confirmations = 1
            tx.block_hash = block.hash
            tx.block_height = block.height

            self.log.info("BLOCKCHAIN", f"TX included in block: {short_hash(tx.txid)}", data={
                "block": block.height,
                "confirmations": f"1/{tx.required_confirmations}",
                "status": tx.status,
            })

        return block

    def advance_confirmations(self):
        """Simulate new blocks arriving and advancing confirmations."""
        confirming = [tx for tx in self.all_txs.values()
                      if tx.status == Transaction.STATUS_CONFIRMING]

        if not confirming:
            return []

        newly_confirmed = []
        for tx in confirming:
            tx.confirmations += 1
            self.log.debug("BLOCKCHAIN", f"Confirmation +1: {short_hash(tx.txid)}", data={
                "confirmations": f"{tx.confirmations}/{tx.required_confirmations}",
            })

            if tx.confirmations >= tx.required_confirmations:
                tx.status = Transaction.STATUS_CONFIRMED
                tx.confirmed_at = timestamp_now()
                self.confirmed_txs.append(tx)
                newly_confirmed.append(tx)

                self.log.notice("BLOCKCHAIN", f"TX CONFIRMED: {short_hash(tx.txid)}", data={
                    "txid": tx.txid,
                    "confirmations": tx.confirmations,
                    "coin": tx.coin,
                    "amount": tx.amount,
                    "confirmed_at": tx.confirmed_at,
                })

        return newly_confirmed

    def confirm_all_pending(self):
        """Fast-forward: confirm all pending transactions."""
        self.log.separator("FAST CONFIRM ALL")

        # Mine block for mempool
        if self.mempool:
            self.mine_block()

        rounds = 0
        while True:
            confirming = [tx for tx in self.all_txs.values()
                          if tx.status == Transaction.STATUS_CONFIRMING]
            if not confirming:
                break
            rounds += 1
            self.log.debug("BLOCKCHAIN", f"Confirmation round {rounds}...")
            self.advance_confirmations()
            time.sleep(random.uniform(0.05, 0.15))

        self.log.info("BLOCKCHAIN", "All transactions confirmed", data={
            "rounds": rounds,
            "total_confirmed": len(self.confirmed_txs),
        })

    def get_mempool_info(self):
        """Return mempool statistics."""
        return {
            "size": len(self.mempool),
            "bytes": sum(t.size_bytes for t in self.mempool),
            "pending_txs": [t.txid for t in self.mempool],
        }

    def get_tx(self, txid):
        """Look up a transaction by ID."""
        return self.all_txs.get(txid)
