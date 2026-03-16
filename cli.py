"""
GREEN ONIONS — Command Line Interface
Interactive terminal with dark web aesthetic.
"""

import time
import random
import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt
from rich import box

from config import APP_NAME, VERSION, BUILD, CODENAME, SUPPORTED_COINS, BASE_PRICES
from logger import GreenLogger
from wallet import WalletManager
from blockchain import Blockchain
from network import NetworkSimulator
from mixer import Mixer
from trading import TradingEngine
from utils import (
    generate_address, short_addr, short_hash, format_coin, format_usd,
    timestamp_now,
)


BANNER = r"""
   ██████╗ ██████╗ ███████╗███████╗███╗  ██╗
  ██╔════╝ ██╔══██╗██╔════╝██╔════╝████╗ ██║
  ██║  ██╗ ██████╔╝█████╗  █████╗  ██╔██╗██║
  ██║  ╚██╗██╔══██╗██╔══╝  ██╔══╝  ██║╚████║
  ╚██████╔╝██║  ██║███████╗███████╗██║ ╚███║
   ╚═════╝ ╚═╝  ╚═╝╚══════╝╚══════╝╚═╝  ╚══╝
   ██████╗ ███╗  ██╗██╗ ██████╗ ███╗  ██╗███████╗
  ██╔═══██╗████╗ ██║██║██╔═══██╗████╗ ██║██╔════╝
  ██║   ██║██╔██╗██║██║██║   ██║██╔██╗██║███████╗
  ██║   ██║██║╚████║██║██║   ██║██║╚████║╚════██║
  ╚██████╔╝██║ ╚███║██║╚██████╔╝██║ ╚███║███████║
   ╚═════╝ ╚═╝  ╚══╝╚═╝ ╚═════╝ ╚═╝  ╚══╝╚══════╝
"""

HELP_TEXT = """
[bold green]COMMANDS:[/bold green]

  [cyan]wallet create <coin>[/cyan]     Create a new wallet (BTC, XMR, ETH, LTC, LTTC)
  [cyan]wallet list[/cyan]              List all wallets
  [cyan]wallet info <coin>[/cyan]       Show wallet details
  [cyan]wallet newaddr <coin>[/cyan]    Generate new receiving address

  [cyan]deposit <coin> <amount>[/cyan]  Simulate receiving funds
  [cyan]send <coin> <amount> <addr>[/cyan]  Send funds to address
  [cyan]send <coin> <amount> random[/cyan]  Send to a random generated address

  [cyan]mix <coin> <amount>[/cyan]      Tumble coins through mixer
  [cyan]tx <txid>[/cyan]               Look up transaction details
  [cyan]mempool[/cyan]                 Show mempool status
  [cyan]confirm[/cyan]                 Fast-confirm all pending TXs
  [cyan]mine[/cyan]                    Mine a block (confirm mempool TXs)

  [bold yellow]DAY TRADING:[/bold yellow]
  [cyan]trade <coin>[/cyan]             Open live trading terminal
  [cyan]buy <coin> <usd>[/cyan]         Buy coin with USD amount
  [cyan]sell <coin>[/cyan]              Sell/close position
  [cyan]positions[/cyan]               Show open trading positions

  [cyan]peers[/cyan]                   Show connected peers
  [cyan]network[/cyan]                 Show network status
  [cyan]prices[/cyan]                  Show current market prices
  [cyan]portfolio[/cyan]               Show portfolio summary

  [cyan]log stats[/cyan]               Show logging statistics
  [cyan]log tail <n>[/cyan]            Show last N log entries

  [cyan]help[/cyan]                    Show this help
  [cyan]clear[/cyan]                   Clear screen
  [cyan]exit[/cyan]                    Shutdown and exit
"""


class CLI:
    """Interactive command-line interface for Green Onions."""

    def __init__(self):
        self.console = Console()
        self.log = GreenLogger(console=self.console)
        self.wallet_mgr = WalletManager(self.log)
        self.blockchain = Blockchain(self.log)
        self.network = NetworkSimulator(self.log)
        self.mixer = Mixer(self.log)
        self.trading = TradingEngine(self.log, self.console)
        self.running = False

    def boot(self):
        """Run the full boot sequence."""
        self.console.clear()

        # Banner
        self.console.print(BANNER, style="bold green")
        self.console.print(
            f"  [dim]v{VERSION} | build {BUILD} | codename: {CODENAME}[/dim]"
        )
        self.console.print()

        # System init logs
        self.log.separator("SYSTEM BOOT")
        self.log.info("SYSTEM", "Initializing Green Onions crypto manager...", data={
            "version": VERSION,
            "build": BUILD,
            "codename": CODENAME,
        })
        self.log.debug("SYSTEM", "Loading cryptographic libraries...", data={
            "ecdsa": "secp256k1",
            "hash": "SHA-256 / RIPEMD-160",
            "aes": "AES-256-GCM",
        })
        time.sleep(0.2)
        self.log.debug("SYSTEM", "Initializing secure memory allocator...")
        time.sleep(0.1)
        self.log.trace("SYSTEM", "Memory pool allocated: 64 MB locked pages")
        self.log.debug("SYSTEM", "Seeding CSPRNG from system entropy source...")
        time.sleep(0.1)
        self.log.trace("SYSTEM", "Entropy pool ready: 4096 bits collected")

        # Network bootstrap
        self.console.print()
        self.network.bootstrap_tor()

        # Peer discovery
        self.console.print()
        self.network.discover_peers()

        self.console.print()
        self.log.separator("SYSTEM READY")
        self.log.notice("SYSTEM", "Green Onions is ready. Type [bold]help[/bold] for commands.")
        self.console.print()

    def run(self):
        """Main REPL loop."""
        self.boot()
        self.running = True

        while self.running:
            try:
                raw = Prompt.ask("[bold green]greenonions[/bold green]>[bold yellow]$[/bold yellow]")
                cmd = raw.strip()
                if not cmd:
                    continue
                self._dispatch(cmd)
            except KeyboardInterrupt:
                self.console.print("\n[yellow]Ctrl+C — type 'exit' to quit[/yellow]")
            except EOFError:
                self._cmd_exit()

    def _dispatch(self, cmd):
        """Route a command string to handler."""
        parts = cmd.split()
        root = parts[0].lower()

        handlers = {
            "help": self._cmd_help,
            "exit": self._cmd_exit,
            "quit": self._cmd_exit,
            "clear": self._cmd_clear,
            "wallet": self._cmd_wallet,
            "deposit": self._cmd_deposit,
            "send": self._cmd_send,
            "mix": self._cmd_mix,
            "tx": self._cmd_tx,
            "mempool": self._cmd_mempool,
            "confirm": self._cmd_confirm,
            "mine": self._cmd_mine,
            "peers": self._cmd_peers,
            "network": self._cmd_network,
            "prices": self._cmd_prices,
            "portfolio": self._cmd_portfolio,
            "trade": self._cmd_trade,
            "buy": self._cmd_buy,
            "sell": self._cmd_sell,
            "positions": self._cmd_positions,
            "log": self._cmd_log,
        }

        handler = handlers.get(root)
        if handler:
            handler(parts)
        else:
            self.log.warn("CLI", f"Unknown command: '{root}'", data={
                "input": cmd,
                "suggestion": "Type 'help' for available commands",
            })

    # ── Command Handlers ────────────────────────────────

    def _cmd_help(self, parts):
        self.console.print(HELP_TEXT)

    def _cmd_clear(self, parts):
        self.console.clear()

    def _cmd_exit(self, parts=None):
        self.log.separator("SHUTDOWN")
        self.log.info("SYSTEM", "Initiating shutdown sequence...")
        self.log.debug("SYSTEM", "Flushing transaction cache...")
        time.sleep(0.2)
        self.log.debug("SYSTEM", "Closing Tor circuits...")
        time.sleep(0.3)
        self.log.debug("SYSTEM", "Wiping secure memory...")
        time.sleep(0.2)
        self.log.debug("SYSTEM", "Zeroing encryption keys...")
        time.sleep(0.1)

        stats = self.log.get_stats()
        self.log.info("SYSTEM", "Session summary", data={
            "total_log_entries": stats["total_entries"],
            "session_id": stats["session_id"][:16] + "...",
            "wallets_created": len(self.wallet_mgr.wallets),
            "total_portfolio_usd": format_usd(self.wallet_mgr.get_total_usd_value()),
        })

        self.log.notice("SYSTEM", "Green Onions terminated. Stay safe.")
        self.console.print()
        self.running = False

    def _cmd_wallet(self, parts):
        if len(parts) < 2:
            self.log.warn("CLI", "Usage: wallet <create|list|info|newaddr> [coin]")
            return

        sub = parts[1].lower()

        if sub == "create":
            if len(parts) < 3:
                self.log.warn("CLI", "Usage: wallet create <BTC|XMR|ETH|LTC>")
                return
            coin = parts[2].upper()
            self.wallet_mgr.create_wallet(coin)

        elif sub == "list":
            wallets = self.wallet_mgr.list_wallets()
            if not wallets:
                self.log.info("CLI", "No wallets created yet. Use 'wallet create <coin>'")
                return
            table = Table(title="Wallets", box=box.SIMPLE_HEAVY, border_style="green")
            table.add_column("Coin", style="cyan bold")
            table.add_column("Address", style="dim")
            table.add_column("Balance", style="green")
            table.add_column("USD Value", style="yellow")
            table.add_column("TXs", justify="right")
            for coin, info in wallets.items():
                table.add_row(
                    info["coin"],
                    short_addr(info["address"]),
                    info["balance_formatted"],
                    info["usd_value"],
                    str(info["tx_count"]),
                )
            self.console.print(table)

        elif sub == "info":
            if len(parts) < 3:
                self.log.warn("CLI", "Usage: wallet info <coin>")
                return
            coin = parts[2].upper()
            w = self.wallet_mgr.get_wallet(coin)
            if not w:
                self.log.error("CLI", f"No wallet found for {coin}")
                return
            info = w.get_info()
            table = Table(title=f"{coin} Wallet Details", box=box.ROUNDED, border_style="cyan")
            table.add_column("Property", style="bold")
            table.add_column("Value", style="green")
            for k, v in info.items():
                table.add_row(k, str(v))
            self.console.print(table)

        elif sub == "newaddr":
            if len(parts) < 3:
                self.log.warn("CLI", "Usage: wallet newaddr <coin>")
                return
            coin = parts[2].upper()
            w = self.wallet_mgr.get_wallet(coin)
            if not w:
                self.log.error("CLI", f"No wallet found for {coin}")
                return
            w.generate_new_address()

        else:
            self.log.warn("CLI", f"Unknown wallet subcommand: '{sub}'")

    def _cmd_deposit(self, parts):
        if len(parts) < 3:
            self.log.warn("CLI", "Usage: deposit <coin> <amount>")
            return
        coin = parts[1].upper()
        try:
            amount = float(parts[2])
        except ValueError:
            self.log.error("CLI", "Invalid amount")
            return

        w = self.wallet_mgr.get_wallet(coin)
        if not w:
            self.log.error("CLI", f"No wallet for {coin}. Create one first: wallet create {coin}")
            return

        # Create blockchain tx then deposit
        self.log.info("CLI", f"Processing deposit of {format_coin(amount, coin)}...")
        tx = self.blockchain.submit_transaction(coin, "external", w.address, amount, 0)
        self.blockchain.mine_block()
        self.blockchain.confirm_all_pending()
        w.deposit(amount, source="external-deposit")

    def _cmd_send(self, parts):
        if len(parts) < 4:
            self.log.warn("CLI", "Usage: send <coin> <amount> <address|random>")
            return
        coin = parts[1].upper()
        try:
            amount = float(parts[2])
        except ValueError:
            self.log.error("CLI", "Invalid amount")
            return

        dest = parts[3]
        if dest.lower() == "random":
            dest = generate_address(coin)
            self.log.info("CLI", f"Generated random destination: {short_addr(dest)}", data={
                "address": dest,
            })

        w = self.wallet_mgr.get_wallet(coin)
        if not w:
            self.log.error("CLI", f"No wallet for {coin}")
            return

        result = w.withdraw(amount, dest)
        if result:
            fee = result["fee"]
            tx = self.blockchain.submit_transaction(coin, w.address, dest, amount, fee)
            self.blockchain.mine_block()
            self.blockchain.confirm_all_pending()

    def _cmd_mix(self, parts):
        if len(parts) < 3:
            self.log.warn("CLI", "Usage: mix <coin> <amount>")
            return
        coin = parts[1].upper()
        try:
            amount = float(parts[2])
        except ValueError:
            self.log.error("CLI", "Invalid amount")
            return

        w = self.wallet_mgr.get_wallet(coin)
        if not w:
            self.log.error("CLI", f"No wallet for {coin}")
            return

        if amount > w.balance:
            self.log.error("CLI", "Insufficient balance for mix", data={
                "requested": format_coin(amount, coin),
                "available": format_coin(w.balance, coin),
            })
            return

        # Withdraw from wallet
        dest = generate_address(coin)
        result = w.withdraw(amount, "mixer-escrow")
        if not result:
            return

        # Run mixer
        mix_result = self.mixer.mix(coin, amount, w.address, dest)

        # Deposit back to fresh address
        net = mix_result["output_amount"]
        self.log.info("MIXER", "Crediting mixed funds to new address...", data={
            "net_amount": format_coin(net, coin),
            "new_address": short_addr(dest),
        })
        w.deposit(net, source=f"mixer-output:{short_hash(mix_result['final_txid'])}")
        w.generate_new_address()

    def _cmd_tx(self, parts):
        if len(parts) < 2:
            self.log.warn("CLI", "Usage: tx <txid>")
            return
        txid = parts[1]
        tx = self.blockchain.get_tx(txid)
        if not tx:
            self.log.error("CLI", f"Transaction not found: {short_hash(txid)}")
            return
        info = tx.to_dict()
        table = Table(title=f"Transaction {short_hash(txid)}", box=box.ROUNDED, border_style="cyan")
        table.add_column("Field", style="bold")
        table.add_column("Value", style="green")
        for k, v in info.items():
            table.add_row(k, str(v))
        self.console.print(table)

    def _cmd_mempool(self, parts):
        info = self.blockchain.get_mempool_info()
        self.log.info("CLI", "Mempool status", data={
            "pending_txs": info["size"],
            "total_bytes": info["bytes"],
        })
        if info["pending_txs"]:
            for txid in info["pending_txs"]:
                self.console.print(f"  [dim]{txid}[/dim]")

    def _cmd_confirm(self, parts):
        self.blockchain.confirm_all_pending()

    def _cmd_mine(self, parts):
        block = self.blockchain.mine_block()
        if not block:
            self.log.info("CLI", "Nothing to mine — mempool is empty")
        else:
            self.blockchain.confirm_all_pending()

    def _cmd_peers(self, parts):
        if not self.network.peers:
            self.log.info("CLI", "No peers connected")
            return
        table = Table(title="Connected Peers", box=box.SIMPLE_HEAVY, border_style="green")
        table.add_column("ID", style="cyan")
        table.add_column("Agent", style="dim")
        table.add_column("Latency", justify="right", style="yellow")
        for p in self.network.peers:
            table.add_row(p["id"], p["user_agent"], p["latency"])
        self.console.print(table)

    def _cmd_network(self, parts):
        status = self.network.get_status()
        table = Table(title="Network Status", box=box.ROUNDED, border_style="green")
        table.add_column("Property", style="bold")
        table.add_column("Value", style="green")
        for k, v in status.items():
            table.add_row(k, str(v))
        self.console.print(table)

    def _cmd_prices(self, parts):
        table = Table(title="Market Prices", box=box.SIMPLE_HEAVY, border_style="yellow")
        table.add_column("Coin", style="cyan bold")
        table.add_column("Price (USD)", style="green", justify="right")
        table.add_column("24h Change", justify="right")
        for coin, price in BASE_PRICES.items():
            change = random.uniform(-8.0, 8.0)
            color = "green" if change >= 0 else "red"
            sign = "+" if change >= 0 else ""
            table.add_row(
                coin,
                format_usd(price),
                f"[{color}]{sign}{change:.2f}%[/{color}]",
            )
        self.console.print(table)

    def _cmd_portfolio(self, parts):
        wallets = self.wallet_mgr.list_wallets()
        if not wallets:
            self.log.info("CLI", "No wallets in portfolio")
            return

        table = Table(title="Portfolio Summary", box=box.DOUBLE_EDGE, border_style="green")
        table.add_column("Coin", style="cyan bold")
        table.add_column("Balance", style="green")
        table.add_column("USD Value", style="yellow", justify="right")
        table.add_column("Allocation", justify="right")

        total_usd = self.wallet_mgr.get_total_usd_value()

        for coin, info in wallets.items():
            usd_val = info["balance"] * BASE_PRICES.get(coin, 0)
            alloc = (usd_val / total_usd * 100) if total_usd > 0 else 0
            table.add_row(
                info["coin"],
                info["balance_formatted"],
                format_usd(usd_val),
                f"{alloc:.1f}%",
            )

        table.add_row("", "", "─" * 12, "")
        table.add_row("[bold]TOTAL[/bold]", "", f"[bold]{format_usd(total_usd)}[/bold]", "100%")

        self.console.print(table)

    def _cmd_log(self, parts):
        if len(parts) < 2:
            self.log.warn("CLI", "Usage: log <stats|tail [n]>")
            return

        sub = parts[1].lower()
        if sub == "stats":
            stats = self.log.get_stats()
            table = Table(title="Log Statistics", box=box.ROUNDED, border_style="dim")
            table.add_column("Metric", style="bold")
            table.add_column("Value", style="green")
            table.add_row("Total Entries", str(stats["total_entries"]))
            table.add_row("Session ID", stats["session_id"][:16] + "...")
            for level, count in stats["by_level"].items():
                table.add_row(f"  {level}", str(count))
            self.console.print(table)

        elif sub == "tail":
            n = 10
            if len(parts) >= 3:
                try:
                    n = int(parts[2])
                except ValueError:
                    n = 10
            entries = self.log.entries[-n:]
            for e in entries:
                lvl_style = self.log.LEVEL_COLORS.get(e["level"], "white")
                self.console.print(
                    f"[dim]{e['ts'][:19]}[/dim] "
                    f"[{lvl_style}]{e['level']:<8}[/{lvl_style}] "
                    f"[bold dim]\\[{e['component']}][/bold dim] {e['msg']}"
                )
        else:
            self.log.warn("CLI", f"Unknown log subcommand: '{sub}'")

    # ── Trading Commands ────────────────────────────────

    def _cmd_trade(self, parts):
        if len(parts) < 2:
            self.log.warn("CLI", "Usage: trade <coin>")
            self.log.info("CLI", "Available coins: " + ", ".join(BASE_PRICES.keys()))
            return
        
        coin = parts[1].upper()
        if coin not in BASE_PRICES:
            self.log.error("CLI", f"Unknown coin: {coin}", data={
                "available": list(BASE_PRICES.keys()),
            })
            return
        
        # Duration in seconds (default 60, can be specified)
        duration = 120
        if len(parts) >= 3:
            try:
                duration = int(parts[2])
            except ValueError:
                duration = 120
        
        self.log.info("CLI", f"Opening trading terminal for {coin}...", data={
            "coin": coin,
            "duration": f"{duration}s",
        })
        time.sleep(0.5)
        
        self.trading.run_live_trading(coin, duration=duration)
        self.console.clear()
        self.log.info("CLI", "Returned from trading terminal")

    def _cmd_buy(self, parts):
        if len(parts) < 3:
            self.log.warn("CLI", "Usage: buy <coin> <usd_amount>")
            return
        
        coin = parts[1].upper()
        try:
            usd_amount = float(parts[2])
        except ValueError:
            self.log.error("CLI", "Invalid USD amount")
            return
        
        if coin not in BASE_PRICES:
            self.log.error("CLI", f"Unknown coin: {coin}")
            return
        
        trade, error = self.trading.buy(coin, usd_amount)
        if error:
            self.log.error("TRADING", f"Buy failed: {error}")
        else:
            price = self.trading.prices.get(coin, 0)
            self.log.notice("TRADING", f"[green]BUY ORDER FILLED[/green]", data={
                "coin": coin,
                "size": f"{trade['size']:.6f}",
                "price": f"${price:,.2f}",
                "value": f"${usd_amount:,.2f}",
            })

    def _cmd_sell(self, parts):
        if len(parts) < 2:
            self.log.warn("CLI", "Usage: sell <coin>")
            return
        
        coin = parts[1].upper()
        
        trade, error = self.trading.sell(coin)
        if error:
            self.log.error("TRADING", f"Sell failed: {error}")
        else:
            pnl = trade.get('pnl', 0)
            pnl_color = "green" if pnl >= 0 else "red"
            sign = "+" if pnl >= 0 else ""
            self.log.notice("TRADING", f"[red]SELL ORDER FILLED[/red]", data={
                "coin": coin,
                "size": f"{trade['size']:.6f}",
                "price": f"${trade['price']:,.2f}",
                "pnl": f"[{pnl_color}]{sign}${pnl:,.2f}[/{pnl_color}]",
            })

    def _cmd_positions(self, parts):
        positions = self.trading.render_positions()
        summary = self.trading.get_summary()
        
        pnl_color = "green" if summary["total_pnl"] >= 0 else "red"
        sign = "+" if summary["total_pnl"] >= 0 else ""
        
        self.console.print(Panel(
            positions,
            title="[bold]Open Positions[/bold]",
            subtitle=f"Balance: ${summary['balance_usd']:,.2f} | P&L: [{pnl_color}]{sign}${summary['total_pnl']:,.2f}[/{pnl_color}]",
            border_style="cyan",
            box=box.ROUNDED,
        ))

