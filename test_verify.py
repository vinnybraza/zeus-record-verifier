import unittest
import base64
import hashlib
import verify
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.exceptions import InvalidSignature


class Test(unittest.TestCase):
    def test_scores(self):
        result = verify.report([dict(hit=h, practice=False, honest_pct=80, ask_at_lock_c=50)
                                for h in (True, False)])
        self.assertEqual((result["zeus"],result["ask"],result["net_cents"],result["drawdown_cents"]),
                         (0.34,0.25,-4,52))

    def test_changes(self):
        sk = Ed25519PrivateKey.generate()
        key = sk.public_key().public_bytes(Encoding.DER,PublicFormat.SubjectPublicKeyInfo)
        digest = hashlib.sha256(b"good").hexdigest()
        meta = dict(publicKey=base64.b64encode(key), digestSha256=digest,
                    signature=base64.b64encode(sk.sign(digest.encode())))
        with self.assertRaises(ValueError):
            verify.verify(meta,b"good")
        with patch.object(verify,"PIN",hashlib.sha256(key).hexdigest()):
            self.assertEqual(verify.verify(meta,b"good"),digest)
            with self.assertRaises(ValueError):
                verify.verify(meta,b"bad")
            meta["digestSha256"] = hashlib.sha256(b"bad").hexdigest()
            with self.assertRaises(InvalidSignature):
                verify.verify(meta,b"bad")

class RowTest(unittest.TestCase):
    def test_pending_and_mismatched_series(self):
        import json
        meta = dict(series="KXBTC15M", generatedAt="2026-12-22T12:00:00Z")
        row = dict(ticker="KXBTC15M-EXAMPLE", side="UP", hit=True,
                   locked_at=meta["generatedAt"], round_id=1)
        data = json.dumps(row) + "\n" + json.dumps(dict(ticker=None, hit=None))
        self.assertEqual(verify.settled_rows(meta, data), [row])
        for ticker in [None, "OTHER"]:
            with self.assertRaises(ValueError):
                verify.settled_rows(meta, json.dumps(dict(row, ticker=ticker)))
