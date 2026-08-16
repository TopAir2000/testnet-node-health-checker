
### 2. فایل `node_health.py`

```python
#!/usr/bin/env python3

import argparse
import json
import time
import urllib.request
import sys


def rpc_call(url, method, params=None, timeout=10):
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
        "params": params or [],
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "testnet-node-health-checker/1.0"
        },
        method="POST",
    )

    started = time.perf_counter()

    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))

    latency_ms = round(
        (time.perf_counter() - started) * 1000,
        2
    )

    if "error" in body:
        raise RuntimeError(body["error"])

    return body["result"], latency_ms


def check_node(url):
    result = {
        "rpc_url": url,
        "status": "unhealthy",
        "latency_ms": None,
        "chain_id": None,
        "latest_block": None,
        "error": None,
    }

    try:
        chain_id, latency = rpc_call(
            url,
            "eth_chainId"
        )

        block_hex, _ = rpc_call(
            url,
            "eth_blockNumber"
        )

        result["latency_ms"] = latency
        result["chain_id"] = int(chain_id, 16)
        result["latest_block"] = int(block_hex, 16)
        result["status"] = "healthy"

    except Exception as exc:
        result["error"] = str(exc)

    return result


def main():

    parser = argparse.ArgumentParser(
        description="Check the health of an EVM RPC endpoint."
    )

    parser.add_argument(
        "rpc_url",
        help="EVM JSON-RPC endpoint"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Print JSON output"
    )

    args = parser.parse_args()

    result = check_node(args.rpc_url)

    if args.json:

        print(
            json.dumps(
                result,
                indent=2
            )
        )

    else:

        print(f"RPC:          {result['rpc_url']}")
        print(f"Status:       {result['status']}")
        print(f"Latency:      {result['latency_ms']} ms")
        print(f"Chain ID:     {result['chain_id']}")
        print(f"Latest block: {result['latest_block']}")

        if result["error"]:
            print(
                f"Error:        {result['error']}"
            )

    sys.exit(
        0 if result["status"] == "healthy" else 1
    )


if __name__ == "__main__":
    main()
