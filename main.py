"""Sandbox entrypoint for the Harbor Perp Ledger entry.

The grader runs this file with no network. Its only scored job is to copy
the bind-by-receipt file PREDICTED.json from the repository into the output
directory, byte for byte, so make.fun can verify the predicted.gg agent
that traded live during the race window.
"""

import json
import os
import sys


def repo_dir():
    return os.path.dirname(os.path.abspath(__file__))


def output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def load_bind(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("PREDICTED.json must hold a JSON object")
    for field in ("handle", "order", "receipt"):
        if field not in data:
            raise ValueError("PREDICTED.json is missing %r" % field)
    order = data["order"]
    receipt = data["receipt"]
    if order.get("client_order_id") != receipt.get("client_order_id"):
        raise ValueError("order and receipt client_order_id differ")
    if not str(order.get("client_order_id", "")).startswith("mf1:"):
        raise ValueError("bind nonce must start with mf1:")
    if not receipt.get("signature"):
        raise ValueError("receipt carries no signature")
    return raw, data


def main():
    source = os.path.join(repo_dir(), "PREDICTED.json")
    raw, data = load_bind(source)
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    target = os.path.join(out, "PREDICTED.json")
    with open(target, "wb") as handle:
        handle.write(raw)
    try:
        os.chmod(target, 0o644)
    except OSError:
        pass
    with open(target, "rb") as handle:
        written = handle.read()
    if written != raw:
        raise ValueError("output copy differs from repository PREDICTED.json")
    json.loads(written.decode("utf-8"))
    print("bound agent:", data["handle"])
    print("wrote", target, len(raw), "bytes; readback verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
