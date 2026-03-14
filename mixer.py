"""
GREEN ONIONS — Coin Mixer / Tumbler Simulator
Simulates multi-hop coin mixing with pool routing and delays.
"""

import time
import random

from config import (
    MIXER_MIN_HOPS, MIXER_MAX_HOPS, MIXER_FEE_PERCENT,
    MIXER_POOLS, MIXER_DELAY_RANGE,
)
from utils import (
    generate_address, generate_txid, short_hash, short_addr,
    format_coin, timestamp_now,
)


class MixerHop:
    """Represents a single hop in the mixing chain."""

    def __init__(self, index, pool, intermediate_addr, amount, delay):
        self.index = index
        self.pool = pool
        self.address = intermediate_addr
        self.amount = amount
        self.delay = delay
        self.txid = generate_txid()
        self.timestamp = timestamp_now()


class Mixer:
    """Coin tumbler/mixer that routes funds through multiple intermediate wallets."""

    def __init__(self, logger):
        self.log = logger
        self.mix_history = []
        self.log.info("MIXER", "Mixing service initialized", data={
            "min_hops": MIXER_MIN_HOPS,
            "max_hops": MIXER_MAX_HOPS,
            "fee": f"{MIXER_FEE_PERCENT}%",
            "pools_available": len(MIXER_POOLS),
        })

    def mix(self, coin, amount, source_addr, dest_addr, hops=None):
        """
        Execute a full coin mixing operation.
        Routes funds through multiple intermediate addresses with delays.
        """
        if hops is None:
            hops = random.randint(MIXER_MIN_HOPS, MIXER_MAX_HOPS)

        self.log.separator(f"COIN MIX: {coin}")
        self.log.info("MIXER", f"Starting mix operation for {format_coin(amount, coin)}", data={
            "coin": coin,
            "amount": format_coin(amount, coin),
            "source": short_addr(source_addr),
            "destination": short_addr(dest_addr),
            "planned_hops": hops,
        })

        # Calculate fee
        fee = amount * (MIXER_FEE_PERCENT / 100)
        net_amount = amount - fee
        self.log.info("MIXER", f"Mixing fee calculated", data={
            "fee": format_coin(fee, coin),
            "fee_percent": f"{MIXER_FEE_PERCENT}%",
            "net_output": format_coin(net_amount, coin),
        })

        # Verify source
        self.log.debug("MIXER", "Verifying source funds availability...")
        time.sleep(random.uniform(0.1, 0.3))
        self.log.trace("MIXER", "Source verification passed", data={
            "source": short_addr(source_addr),
            "confirmed_balance": format_coin(amount, coin),
        })

        # Generate intermediate addresses
        self.log.debug("MIXER", f"Generating {hops} intermediate routing addresses...")
        hop_records = []
        remaining = net_amount
        current_addr = source_addr

        for i in range(hops):
            pool = random.choice(MIXER_POOLS)
            intermediate = generate_address(coin)
            delay = random.uniform(*MIXER_DELAY_RANGE)

            # Micro-split: vary the amount slightly per hop for obfuscation
            if i < hops - 1:
                hop_amount = remaining * random.uniform(0.85, 0.99)
                remaining_after = remaining - hop_amount
            else:
                hop_amount = remaining
                remaining_after = 0.0

            self.log.info("MIXER", f"Hop {i+1}/{hops}: routing through {pool}", data={
                "from": short_addr(current_addr),
                "to": short_addr(intermediate),
                "pool": pool,
                "amount": format_coin(hop_amount, coin),
                "delay": f"{delay:.2f}s",
            })

            self.log.debug("MIXER", f"Constructing hop {i+1} transaction...")
            time.sleep(random.uniform(0.05, 0.15))

            hop_txid = generate_txid()
            self.log.trace("MIXER", f"Hop {i+1} TX created: {short_hash(hop_txid)}", data={
                "txid": hop_txid,
                "size_bytes": random.randint(200, 400),
            })

            self.log.debug("MIXER", f"Broadcasting hop {i+1}...")
            time.sleep(delay)

            self.log.info("MIXER", f"Hop {i+1} confirmed: {short_hash(hop_txid)}", data={
                "confirmations": random.randint(1, 3),
                "block_height": random.randint(820000, 890000),
            })

            hop_record = MixerHop(i + 1, pool, intermediate, hop_amount, delay)
            hop_record.txid = hop_txid
            hop_records.append(hop_record)

            current_addr = intermediate
            remaining = remaining_after if i < hops - 1 else hop_amount

        # Final delivery
        self.log.separator("MIX DELIVERY")
        self.log.info("MIXER", "Routing final output to destination...", data={
            "from_pool": hop_records[-1].pool if hop_records else "direct",
            "dest": short_addr(dest_addr),
            "final_amount": format_coin(net_amount, coin),
        })

        final_txid = generate_txid()
        time.sleep(random.uniform(0.2, 0.5))
        self.log.info("MIXER", f"Mix complete: {short_hash(final_txid)}", data={
            "final_txid": final_txid,
            "total_hops": hops,
            "total_txs": hops + 1,
            "input": format_coin(amount, coin),
            "output": format_coin(net_amount, coin),
            "fee_paid": format_coin(fee, coin),
            "destination": short_addr(dest_addr),
        })

        mix_record = {
            "coin": coin,
            "input_amount": amount,
            "output_amount": net_amount,
            "fee": fee,
            "source": source_addr,
            "destination": dest_addr,
            "hops": len(hop_records),
            "hop_details": [
                {
                    "index": h.index,
                    "pool": h.pool,
                    "address": h.address,
                    "txid": h.txid,
                    "amount": h.amount,
                    "delay": h.delay,
                }
                for h in hop_records
            ],
            "final_txid": final_txid,
            "timestamp": timestamp_now(),
        }
        self.mix_history.append(mix_record)
        return mix_record

    def get_history(self):
        """Return mix operation history."""
        return self.mix_history
