# Zeus public record verifier

Published by Xvantage Signals. This standalone reader lets anyone check the signed Kalshi BTC 15-minute public record without an account. No trading code, account credentials or private feeds are used.

Run in a fresh Python 3.11+ virtual environment

    python -m pip install -r requirements.txt
    python -m unittest
    python verify.py

The script fetches summary.json and export.jsonl from https://xvantagesignals.com/api/record/ and checks the SHA-256 digest of the exact file against an Ed25519 signature over its lowercase hexadecimal digest. The trusted fingerprint in verify.py was taken from the publisher on December 22, 2026. Check it independently before trusting the publisher. If files change between downloads, retry. Investigate a changed signing key before updating the fingerprint.

The signature covers the file, not the summary timestamp. It cannot prove completeness, time of issuance, actual fills or profitability. The report uses settled UP and DOWN rows in lock order, including practice. Graded rows have a non-null won field. Practice rows have the practice flag. Monthly rows use UTC. Months can be incomplete.

Net and peak-to-trough drawdown are hypothetical cents on one contract held to settlement for each whole-cent ask from 1 to 99. Subtract the ask and estimated single-contract taker fee rounded up from 7 × p × (1 − p) cents, where p is ask divided by 100. No slippage. Each group starts at zero.

Zeus and ask scores average squared probability errors for identical paired rows only. Lower is better. The ask includes spread. Calibration keys are lower bounds in percentage points, with 100 included in the final band. Values are count, sum of forecast percentages and wins. Divide the sum by count for the mean prediction and wins by count for observed frequency.

## Compare your results

Open https://xvantagesignals.com/bitcoin-forecast-research and match the export generation time before comparing results. Graded price bands span 1–49, 50–69, 70–79, 80–89 and 90–99 cents. Their boundaries were chosen after looking at past data. They do not establish a trading strategy. A lower probability error does not imply a profitable strategy.

## Privacy

The verifier downloads only public data. It never asks for a trading key, password or membership. It does not place orders. Do not submit personal information or credentials in issue reports.
