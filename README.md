# GREEN ONIONS

A realistic dark web crypto manager simulator — terminal-based, with full logging, wallet, blockchain, mixer, and network simulation. 

## Features
- Multi-coin wallet (BTC, XMR, ETH, LTC)
- Blockchain, mempool, and block mining
- Tor-like network bootstrap and peer discovery
- Coin mixer/tumbler with multi-hop routing
- Every operation is logged (file + console)
- Modern terminal UI (Rich)

## Requirements
- Python 3.8+
- [rich](https://pypi.org/project/rich/)

## Quick Start

### Windows
```sh
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Linux/macOS
```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## Usage
Type `help` in the app for all commands. Example:

```
wallet create BTC
wallet list
deposit BTC 1.5
send BTC 0.5 random
mix BTC 0.3
portfolio
log stats
```

## License
MIT
