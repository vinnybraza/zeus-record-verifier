"""Check the published BTC snapshot, then independently summarize its rows."""
import base64
import hashlib
import json
from urllib.request import urlopen, Request
from datetime import datetime, timezone
from cryptography.hazmat.primitives.serialization import load_der_public_key

PIN = "a88d48731d6727c4620eb804bb627b45085810a44195dc206c49aaf4cd6d0c75"


def verify(meta, data):
    key = base64.b64decode(meta["publicKey"], validate=True)
    if hashlib.sha256(key).hexdigest() != PIN:
        raise ValueError("Unexpected signing key")
    digest = hashlib.sha256(data).hexdigest()
    if digest != meta["digestSha256"]:
        raise ValueError("File mismatch. Retry both downloads together.")
    load_der_public_key(key).verify(base64.b64decode(meta["signature"], validate=True), digest.encode())
    return digest


def report(rows):
    peak = net = draw = priced = z = a = pairs = wins = 0
    bins = {}
    for r in rows:
        y = 100 * r["hit"]
        wins += r["hit"]
        q, p = r["ask_at_lock_c"], r["honest_pct"]
        if type(q) is not int or not 1 <= q <= 99:
            continue
        priced += 1
        net += y - q - (7*q*(100-q)+9999)//10000
        peak = max(peak, net)
        draw = max(draw, peak-net)
        if type(p) is not int or not 0 <= p <= 100:
            continue
        pairs += 1
        z += (p-y)**2
        a += (q-y)**2
        b = bins.setdefault(min(9,p//10)*10, [0,0,0])
        b[0] += 1
        b[1] += p
        b[2] += r["hit"]
    return dict(calls=len(rows), wins=wins, practice=sum(r["practice"] for r in rows),
                priced=priced, net_cents=net if priced else None, drawdown_cents=draw if priced else None,
                paired=pairs, zeus=z/(pairs*10000) if pairs else None,
                ask=a/(pairs*10000) if pairs else None, calibration=bins)


def get(name):
    with urlopen(Request("https://xvantagesignals.com/api/record/"+name, headers={"User-Agent":"Mozilla/5.0 (compatible; ZeusRecordVerifier/1.0)"}), timeout=30) as response:
        return response.read()


def utc(value):
    return datetime.fromisoformat(value.replace("Z","+00:00")).astimezone(timezone.utc)


def settled_rows(meta, data):
    rows = [json.loads(line) for line in data.splitlines()]
    rows = [r for r in rows if r["hit"] is not None]
    if meta["series"] != "KXBTC15M" or not rows or any(not (r["ticker"] or "").startswith("KXBTC15M-") for r in rows):
        raise ValueError("Unexpected series or empty file")
    rows = [r for r in rows if r["side"] in ("UP","DOWN") and type(r["hit"]) is bool
            and utc(r["locked_at"]) <= utc(meta["generatedAt"])]
    rows.sort(key=lambda r: (utc(r["locked_at"]),r["round_id"]))
    return rows


if __name__ == "__main__":
    meta = json.loads(get("summary.json"))
    data = get("export.jsonl")
    print("Verified", verify(meta, data), "reported generation time", meta["generatedAt"])
    rows = settled_rows(meta, data)
    print("All",report(rows))
    print("Graded subset", report([r for r in rows if r["won"] is not None]))
    print("Practice subset", report([r for r in rows if r["practice"]]))
    for low, high in [(1,49),(50,69),(70,79),(80,89),(90,99)]:
        group = [r for r in rows if r["won"] is not None and type(r["ask_at_lock_c"]) is int
                 and low <= r["ask_at_lock_c"] <= high]
        print("Graded ask",low,high,report(group))
    months = {}
    for row in rows:
        months.setdefault(utc(row["locked_at"]).strftime("%Y-%m"), []).append(row)
    for month, group in months.items():
        print(month,report(group))
