# Testnet Node Health Checker

A lightweight CLI tool for checking the health of an EVM-compatible RPC endpoint.

It checks:

- RPC availability
- Response latency
- Chain ID
- Latest block number
- Basic node health status

## Requirements

- Python 3.9+
- No external packages required

## Usage

```bash
python node_health.py https://your-rpc-url
