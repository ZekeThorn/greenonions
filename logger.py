"""
GREEN ONIONS — Logging Engine
Every. Single. Thing. Gets. Logged.
"""

import os
import time
import random
import threading
from datetime import datetime, timezone

from config import LOG_DIR, LOG_FILE, MAX_LOG_SIZE, generate_session_id


class GreenLogger:
    """Verbose logging system that records every operation to file and memory."""

    LEVELS = {
        "TRACE": 0,
        "DEBUG": 1,
        "INFO": 2,
        "NOTICE": 3,
        "WARN": 4,
        "ERROR": 5,
        "CRITICAL": 6,
        "FATAL": 7,
    }

    LEVEL_COLORS = {
        "TRACE": "dim",
        "DEBUG": "cyan",
        "INFO": "green",
        "NOTICE": "blue",
        "WARN": "yellow",
        "ERROR": "red",
        "CRITICAL": "bold red",
        "FATAL": "bold white on red",
    }

    def __init__(self, console=None):
        self.session_id = generate_session_id()
        self.console = console
        self.entries = []
        self._lock = threading.Lock()
        self._seq = 0
        self._start_time = time.time()

        os.makedirs(LOG_DIR, exist_ok=True)

        # Write session header to log file
        self._write_to_file(
            f"\n{'='*80}\n"
            f"  GREEN ONIONS — Session Started\n"
            f"  Session ID : {self.session_id}\n"
            f"  Timestamp  : {datetime.now(timezone.utc).isoformat()}\n"
            f"  PID        : {os.getpid()}\n"
            f"{'='*80}\n"
        )

    def _write_to_file(self, text):
        """Append text to the log file with size rotation."""
        try:
            if os.path.exists(LOG_FILE) and os.path.getsize(LOG_FILE) > MAX_LOG_SIZE:
                rotated = LOG_FILE + f".{int(time.time())}.bak"
                os.rename(LOG_FILE, rotated)
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(text)
        except OSError:
            pass

    def log(self, level, component, message, data=None, to_console=True):
        """
        Log an event at the given level.

        Args:
            level: One of TRACE, DEBUG, INFO, NOTICE, WARN, ERROR, CRITICAL, FATAL
            component: Subsystem name (e.g. 'WALLET', 'NETWORK', 'MIXER')
            message: Human-readable log message
            data: Optional dict of structured data to attach
            to_console: Whether to print to the rich console
        """
        with self._lock:
            self._seq += 1
            seq = self._seq

        now = datetime.now(timezone.utc)
        elapsed = time.time() - self._start_time
        nonce = ''.join(random.choices('0123456789abcdef', k=8))

        entry = {
            "seq": seq,
            "ts": now.isoformat(),
            "elapsed": f"{elapsed:.3f}s",
            "level": level,
            "component": component,
            "msg": message,
            "nonce": nonce,
            "session": self.session_id[:12],
        }
        if data:
            entry["data"] = data

        self.entries.append(entry)

        # Format file line
        data_str = ""
        if data:
            pairs = " | ".join(f"{k}={v}" for k, v in data.items())
            data_str = f" [{pairs}]"
        file_line = (
            f"[{now.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}] "
            f"[{elapsed:>10.3f}s] "
            f"[#{seq:06d}] "
            f"[{level:<8}] "
            f"[{component:<12}] "
            f"[nonce:{nonce}] "
            f"{message}{data_str}\n"
        )
        self._write_to_file(file_line)

        # Console output
        if to_console and self.console:
            lvl_style = self.LEVEL_COLORS.get(level, "white")
            ts_short = now.strftime("%H:%M:%S.%f")[:-3]
            console_text = (
                f"[dim]{ts_short}[/dim] "
                f"[{lvl_style}]{level:<8}[/{lvl_style}] "
                f"[bold dim]\\[{component}][/bold dim] "
                f"{message}"
            )
            if data:
                for k, v in data.items():
                    console_text += f"\n           [dim]  └─ {k}: {v}[/dim]"
            self.console.print(console_text)

    # ── Convenience methods ────────────────────────────
    def trace(self, component, msg, **kw):
        self.log("TRACE", component, msg, **kw)

    def debug(self, component, msg, **kw):
        self.log("DEBUG", component, msg, **kw)

    def info(self, component, msg, **kw):
        self.log("INFO", component, msg, **kw)

    def notice(self, component, msg, **kw):
        self.log("NOTICE", component, msg, **kw)

    def warn(self, component, msg, **kw):
        self.log("WARN", component, msg, **kw)

    def error(self, component, msg, **kw):
        self.log("ERROR", component, msg, **kw)

    def critical(self, component, msg, **kw):
        self.log("CRITICAL", component, msg, **kw)

    def fatal(self, component, msg, **kw):
        self.log("FATAL", component, msg, **kw)

    def separator(self, label=""):
        """Print a visual separator in both file and console."""
        line = f"{'─'*60}"
        if label:
            line = f"──── {label} {'─' * max(0, 54 - len(label))}"
        self._write_to_file(f"\n{line}\n")
        if self.console:
            self.console.print(f"[dim]{line}[/dim]")

    def get_stats(self):
        """Return logging statistics."""
        counts = {}
        for entry in self.entries:
            lvl = entry["level"]
            counts[lvl] = counts.get(lvl, 0) + 1
        return {
            "total_entries": len(self.entries),
            "session_id": self.session_id,
            "by_level": counts,
        }
