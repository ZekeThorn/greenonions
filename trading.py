"""
GREEN ONIONS — Day Trading Engine
Live candlestick charts, order book, and trading simulation.
"""

import time
import random
import math
import threading
from datetime import datetime, timezone
from collections import deque

from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.live import Live
from rich.layout import Layout
from rich.align import Align
from rich import box

from config import SUPPORTED_COINS, BASE_PRICES


# ── Chart Characters ─────────────────────────────────────
CANDLE_BODY_UP = "┃"      # Green candle body
CANDLE_BODY_DOWN = "┃"    # Red candle body  
CANDLE_WICK = "│"         # Wick
CANDLE_BOTH = "┼"         # Wick through body
BAR_FULL = "█"
BAR_7_8 = "▇"
BAR_3_4 = "▆"
BAR_5_8 = "▅"
BAR_1_2 = "▄"
BAR_3_8 = "▃"
BAR_1_4 = "▂"
BAR_1_8 = "▁"
BAR_EMPTY = " "

# Volume bars
VOL_BARS = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]


class Candle:
    """Represents a single candlestick."""
    
    def __init__(self, open_price, high=None, low=None, close=None, volume=0):
        self.open = open_price
        self.high = high if high else open_price
        self.low = low if low else open_price
        self.close = close if close else open_price
        self.volume = volume
        self.timestamp = datetime.now(timezone.utc)
    
    def update(self, price, volume=0):
        """Update candle with new tick."""
        self.close = price
        self.high = max(self.high, price)
        self.low = min(self.low, price)
        self.volume += volume
    
    @property
    def is_bullish(self):
        return self.close >= self.open
    
    @property
    def body_size(self):
        return abs(self.close - self.open)
    
    @property
    def range(self):
        return self.high - self.low


class OrderBookEntry:
    """Single order book entry."""
    
    def __init__(self, price, size, order_count=1):
        self.price = price
        self.size = size
        self.order_count = order_count


class Position:
    """Trading position tracker."""
    
    def __init__(self, coin, side, size, entry_price):
        self.coin = coin
        self.side = side  # "long" or "short"
        self.size = size
        self.entry_price = entry_price
        self.opened_at = datetime.now(timezone.utc)
    
    def get_pnl(self, current_price):
        """Calculate unrealized P&L."""
        if self.side == "long":
            return (current_price - self.entry_price) * self.size
        else:
            return (self.entry_price - current_price) * self.size
    
    def get_pnl_percent(self, current_price):
        """Calculate P&L percentage."""
        if self.side == "long":
            return ((current_price / self.entry_price) - 1) * 100
        else:
            return ((self.entry_price / current_price) - 1) * 100


class TradingEngine:
    """Day trading engine with live price simulation and charting."""
    
    def __init__(self, logger, console=None):
        self.log = logger
        self.console = console or Console()
        
        # Price data per coin
        self.prices = {}
        self.candles = {}
        self.ticks = {}
        
        # Trading state
        self.positions = {}
        self.trade_history = []
        self.balance_usd = 10000.00  # Starting paper trading balance
        self.total_pnl = 0.0
        
        # Order book (simulated)
        self.bids = {}
        self.asks = {}
        
        # Live trading state
        self._running = False
        self._thread = None
        
        # Initialize prices
        for coin, price in BASE_PRICES.items():
            self.prices[coin] = price
            self.candles[coin] = deque(maxlen=60)
            self.ticks[coin] = deque(maxlen=100)
            self._generate_order_book(coin, price)
        
        self.log.info("TRADING", "Trading engine initialized", data={
            "coins": list(BASE_PRICES.keys()),
            "starting_balance": f"${self.balance_usd:,.2f}",
        })
    
    def _generate_order_book(self, coin, price):
        """Generate realistic order book around current price."""
        spread_pct = random.uniform(0.0005, 0.002)  # 0.05% to 0.2% spread
        spread = price * spread_pct
        
        mid = price
        best_bid = mid - spread / 2
        best_ask = mid + spread / 2
        
        # Generate bids (buy orders)
        bids = []
        for i in range(15):
            level_price = best_bid - (i * price * random.uniform(0.0003, 0.001))
            size = random.uniform(0.1, 5.0) * (1 + random.random())
            orders = random.randint(1, 20)
            bids.append(OrderBookEntry(level_price, size, orders))
        self.bids[coin] = bids
        
        # Generate asks (sell orders)
        asks = []
        for i in range(15):
            level_price = best_ask + (i * price * random.uniform(0.0003, 0.001))
            size = random.uniform(0.1, 5.0) * (1 + random.random())
            orders = random.randint(1, 20)
            asks.append(OrderBookEntry(level_price, size, orders))
        self.asks[coin] = asks
    
    def _simulate_tick(self, coin):
        """Simulate a price tick with realistic market behavior."""
        price = self.prices[coin]
        
        # Volatility based on coin
        volatility = {
            "BTC": 0.0008,
            "ETH": 0.0012,
            "XMR": 0.0015,
            "LTC": 0.0010,
            "LTTC": 0.0025,  # Higher volatility for LTTC
        }.get(coin, 0.001)
        
        # Random walk with momentum
        momentum = random.gauss(0, 1)
        change = price * volatility * momentum
        
        # Occasional larger moves (news events)
        if random.random() < 0.02:
            change *= random.uniform(2, 5)
        
        new_price = max(price + change, price * 0.5)  # Floor at 50% of current
        self.prices[coin] = new_price
        
        # Record tick
        self.ticks[coin].append({
            "price": new_price,
            "time": datetime.now(timezone.utc),
            "volume": random.uniform(0.01, 2.0),
        })
        
        # Update current candle or create new one
        candles = self.candles[coin]
        if candles:
            candles[-1].update(new_price, random.uniform(0.1, 1.0))
        
        # Update order book
        self._generate_order_book(coin, new_price)
        
        return new_price
    
    def _create_new_candle(self, coin):
        """Create a new candle for the coin."""
        price = self.prices[coin]
        candle = Candle(price)
        self.candles[coin].append(candle)
        return candle
    
    def render_candlestick_chart(self, coin, width=50, height=20):
        """Render ASCII candlestick chart."""
        candles = list(self.candles[coin])
        if len(candles) < 2:
            return Text("Collecting price data...", style="dim")
        
        # Use last N candles that fit
        display_candles = candles[-(width // 2):]
        if not display_candles:
            return Text("No data", style="dim")
        
        # Find price range
        all_highs = [c.high for c in display_candles]
        all_lows = [c.low for c in display_candles]
        price_max = max(all_highs)
        price_min = min(all_lows)
        price_range = price_max - price_min
        
        if price_range == 0:
            price_range = price_max * 0.01
        
        # Scale factor
        def price_to_row(p):
            return int((price_max - p) / price_range * (height - 1))
        
        # Build chart grid
        grid = [[" " for _ in range(len(display_candles) * 2)] for _ in range(height)]
        
        for i, candle in enumerate(display_candles):
            col = i * 2
            
            # Calculate positions
            high_row = price_to_row(candle.high)
            low_row = price_to_row(candle.low)
            open_row = price_to_row(candle.open)
            close_row = price_to_row(candle.close)
            
            body_top = min(open_row, close_row)
            body_bottom = max(open_row, close_row)
            
            color = "green" if candle.is_bullish else "red"
            
            # Draw wick above body
            for row in range(high_row, body_top):
                if 0 <= row < height:
                    grid[row][col] = f"[{color}]│[/{color}]"
            
            # Draw body
            for row in range(body_top, body_bottom + 1):
                if 0 <= row < height:
                    grid[row][col] = f"[{color}]█[/{color}]"
            
            # Draw wick below body
            for row in range(body_bottom + 1, low_row + 1):
                if 0 <= row < height:
                    grid[row][col] = f"[{color}]│[/{color}]"
        
        # Build output with price axis
        lines = []
        price_step = price_range / (height - 1)
        
        for row in range(height):
            price_label = price_max - (row * price_step)
            if row % 4 == 0:
                label = f"[dim]{price_label:>10,.2f}[/dim] ┤"
            else:
                label = f"{'':>10} │"
            line = "".join(grid[row])
            lines.append(label + line)
        
        # Add time axis
        lines.append("─" * (12 + len(display_candles) * 2))
        
        return Text.from_markup("\n".join(lines))
    
    def render_mini_chart(self, coin, width=30, height=8):
        """Render a compact sparkline-style chart."""
        ticks = list(self.ticks[coin])
        if len(ticks) < 2:
            return Text("...", style="dim")
        
        prices = [t["price"] for t in ticks[-width:]]
        if not prices:
            return Text("...", style="dim")
        
        min_p = min(prices)
        max_p = max(prices)
        range_p = max_p - min_p
        
        if range_p == 0:
            range_p = max_p * 0.01
        
        # Build sparkline using block characters
        bars = []
        for i, p in enumerate(prices):
            level = int((p - min_p) / range_p * 7)
            level = max(0, min(7, level))
            char = VOL_BARS[level]
            
            # Color based on direction
            if i > 0:
                color = "green" if p >= prices[i-1] else "red"
            else:
                color = "white"
            bars.append(f"[{color}]{char}[/{color}]")
        
        return Text.from_markup("".join(bars))
    
    def render_order_book(self, coin, depth=8):
        """Render order book visualization."""
        bids = self.bids.get(coin, [])[:depth]
        asks = self.asks.get(coin, [])[:depth]
        
        if not bids or not asks:
            return Text("No order book data", style="dim")
        
        max_size = max(
            max(b.size for b in bids) if bids else 1,
            max(a.size for a in asks) if asks else 1
        )
        
        lines = []
        lines.append("[bold]        ASKS (SELL)[/bold]")
        
        # Asks (reversed so lowest ask is at bottom)
        for ask in reversed(asks):
            bar_len = int(ask.size / max_size * 20)
            bar = "█" * bar_len
            lines.append(f"[red]{ask.price:>12,.2f}[/red] │ {ask.size:>8.4f} [red]{bar}[/red]")
        
        # Spread
        spread = asks[0].price - bids[0].price if asks and bids else 0
        spread_pct = (spread / self.prices[coin]) * 100 if self.prices.get(coin) else 0
        lines.append(f"[yellow]{'─' * 12} SPREAD: ${spread:,.2f} ({spread_pct:.3f}%) {'─' * 12}[/yellow]")
        
        # Bids
        for bid in bids:
            bar_len = int(bid.size / max_size * 20)
            bar = "█" * bar_len
            lines.append(f"[green]{bid.price:>12,.2f}[/green] │ {bid.size:>8.4f} [green]{bar}[/green]")
        
        lines.append("[bold]        BIDS (BUY)[/bold]")
        
        return Text.from_markup("\n".join(lines))
    
    def render_ticker(self, coin):
        """Render price ticker with change indicators."""
        price = self.prices.get(coin, 0)
        base_price = BASE_PRICES.get(coin, price)
        
        change = price - base_price
        change_pct = (change / base_price * 100) if base_price else 0
        
        color = "green" if change >= 0 else "red"
        arrow = "▲" if change >= 0 else "▼"
        sign = "+" if change >= 0 else ""
        
        ticker = Text()
        ticker.append(f" {coin} ", style="bold white on blue")
        ticker.append(f" ${price:,.2f} ", style=f"bold {color}")
        ticker.append(f" {arrow} {sign}{change_pct:.2f}% ", style=color)
        ticker.append(f" ({sign}${change:,.2f}) ", style=f"dim {color}")
        
        return ticker
    
    def render_positions(self):
        """Render current positions."""
        if not self.positions:
            return Text("[dim]No open positions[/dim]")
        
        table = Table(box=box.SIMPLE, border_style="dim")
        table.add_column("Coin", style="cyan")
        table.add_column("Side", style="bold")
        table.add_column("Size")
        table.add_column("Entry", justify="right")
        table.add_column("Current", justify="right")
        table.add_column("P&L", justify="right")
        table.add_column("P&L %", justify="right")
        
        for coin, pos in self.positions.items():
            current = self.prices.get(coin, pos.entry_price)
            pnl = pos.get_pnl(current)
            pnl_pct = pos.get_pnl_percent(current)
            
            side_style = "green" if pos.side == "long" else "red"
            pnl_style = "green" if pnl >= 0 else "red"
            sign = "+" if pnl >= 0 else ""
            
            table.add_row(
                coin,
                f"[{side_style}]{pos.side.upper()}[/{side_style}]",
                f"{pos.size:.6f}",
                f"${pos.entry_price:,.2f}",
                f"${current:,.2f}",
                f"[{pnl_style}]{sign}${pnl:,.2f}[/{pnl_style}]",
                f"[{pnl_style}]{sign}{pnl_pct:.2f}%[/{pnl_style}]",
            )
        
        return table
    
    def buy(self, coin, size_usd):
        """Execute a buy order (open long position)."""
        price = self.prices.get(coin)
        if not price:
            return None, "Unknown coin"
        
        if size_usd > self.balance_usd:
            return None, "Insufficient balance"
        
        # Calculate size in coin
        size_coin = size_usd / price
        
        # Deduct from balance
        self.balance_usd -= size_usd
        
        # Create or add to position
        if coin in self.positions:
            old_pos = self.positions[coin]
            if old_pos.side == "long":
                # Average up
                total_size = old_pos.size + size_coin
                avg_price = ((old_pos.entry_price * old_pos.size) + (price * size_coin)) / total_size
                old_pos.size = total_size
                old_pos.entry_price = avg_price
            else:
                # Close short and open long
                pnl = old_pos.get_pnl(price)
                self.balance_usd += pnl
                self.total_pnl += pnl
                self.positions[coin] = Position(coin, "long", size_coin, price)
        else:
            self.positions[coin] = Position(coin, "long", size_coin, price)
        
        trade = {
            "type": "BUY",
            "coin": coin,
            "size": size_coin,
            "price": price,
            "usd_value": size_usd,
            "time": datetime.now(timezone.utc),
        }
        self.trade_history.append(trade)
        
        self.log.info("TRADING", f"BUY {coin}", data={
            "size": f"{size_coin:.6f}",
            "price": f"${price:,.2f}",
            "value": f"${size_usd:,.2f}",
            "balance": f"${self.balance_usd:,.2f}",
        })
        
        return trade, None
    
    def sell(self, coin, size_usd=None):
        """Execute a sell order (close position or open short)."""
        price = self.prices.get(coin)
        if not price:
            return None, "Unknown coin"
        
        if coin in self.positions:
            pos = self.positions[coin]
            if pos.side == "long":
                # Close long position
                pnl = pos.get_pnl(price)
                value = pos.size * price
                self.balance_usd += value
                self.total_pnl += pnl
                del self.positions[coin]
                
                trade = {
                    "type": "SELL",
                    "coin": coin,
                    "size": pos.size,
                    "price": price,
                    "usd_value": value,
                    "pnl": pnl,
                    "time": datetime.now(timezone.utc),
                }
                self.trade_history.append(trade)
                
                self.log.info("TRADING", f"SELL {coin}", data={
                    "size": f"{pos.size:.6f}",
                    "price": f"${price:,.2f}",
                    "value": f"${value:,.2f}",
                    "pnl": f"${pnl:,.2f}",
                    "balance": f"${self.balance_usd:,.2f}",
                })
                
                return trade, None
        
        return None, "No position to sell"
    
    def run_live_trading(self, coin, duration=60):
        """Run live trading interface for a coin."""
        self.log.separator(f"DAY TRADING: {coin}")
        self.log.info("TRADING", f"Starting live trading session for {coin}", data={
            "duration": f"{duration}s",
            "initial_price": f"${self.prices.get(coin, 0):,.2f}",
        })
        
        # Generate initial candles
        for _ in range(30):
            self._create_new_candle(coin)
            for _ in range(5):
                self._simulate_tick(coin)
        
        start_time = time.time()
        candle_interval = 2.0  # New candle every 2 seconds
        last_candle_time = start_time
        
        def make_layout():
            layout = Layout()
            layout.split_column(
                Layout(name="header", size=3),
                Layout(name="main"),
                Layout(name="footer", size=5),
            )
            layout["main"].split_row(
                Layout(name="chart", ratio=2),
                Layout(name="sidebar", ratio=1),
            )
            layout["sidebar"].split_column(
                Layout(name="orderbook"),
                Layout(name="positions"),
            )
            return layout
        
        def update_display():
            layout = make_layout()
            
            # Header - Ticker
            ticker = self.render_ticker(coin)
            mini_chart = self.render_mini_chart(coin)
            header_content = Group(ticker, mini_chart)
            layout["header"].update(Panel(header_content, border_style="blue", box=box.ROUNDED))
            
            # Main chart
            chart = self.render_candlestick_chart(coin, width=50, height=18)
            layout["chart"].update(Panel(chart, title=f"[bold]{coin}/USD[/bold]", border_style="green", box=box.ROUNDED))
            
            # Order book
            orderbook = self.render_order_book(coin, depth=6)
            layout["orderbook"].update(Panel(orderbook, title="[bold]Order Book[/bold]", border_style="yellow", box=box.ROUNDED))
            
            # Positions
            positions = self.render_positions()
            pnl_color = "green" if self.total_pnl >= 0 else "red"
            positions_panel = Panel(
                Group(
                    positions,
                    Text(f"\nBalance: ${self.balance_usd:,.2f}", style="bold"),
                    Text(f"Total P&L: [{pnl_color}]${self.total_pnl:,.2f}[/{pnl_color}]"),
                ),
                title="[bold]Positions[/bold]",
                border_style="cyan",
                box=box.ROUNDED,
            )
            layout["positions"].update(positions_panel)
            
            # Footer
            elapsed = int(time.time() - start_time)
            remaining = max(0, duration - elapsed)
            footer_text = Text.from_markup(
                f"[bold green]BUY:[/bold green] buy {coin.lower()} <usd>  "
                f"[bold red]SELL:[/bold red] sell {coin.lower()}  "
                f"[bold yellow]EXIT:[/bold yellow] q  "
                f"[dim]Time: {remaining}s[/dim]"
            )
            layout["footer"].update(Panel(footer_text, border_style="dim"))
            
            return layout
        
        self._running = True
        
        with Live(update_display(), console=self.console, refresh_per_second=4, screen=True) as live:
            while self._running and (time.time() - start_time) < duration:
                # Simulate ticks
                self._simulate_tick(coin)
                
                # Create new candle periodically
                if time.time() - last_candle_time >= candle_interval:
                    self._create_new_candle(coin)
                    last_candle_time = time.time()
                
                live.update(update_display())
                time.sleep(0.25)
        
        self.log.info("TRADING", "Trading session ended", data={
            "final_price": f"${self.prices.get(coin, 0):,.2f}",
            "balance": f"${self.balance_usd:,.2f}",
            "total_pnl": f"${self.total_pnl:,.2f}",
            "trades": len(self.trade_history),
        })
    
    def get_summary(self):
        """Get trading session summary."""
        return {
            "balance_usd": self.balance_usd,
            "total_pnl": self.total_pnl,
            "open_positions": len(self.positions),
            "total_trades": len(self.trade_history),
            "prices": dict(self.prices),
        }
