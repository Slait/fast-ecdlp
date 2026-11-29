#!/usr/bin/env python3
"""Independent, Sage-free validator for the secp256k1 W-HASH factor-base artifact."""

import csv
import hashlib
import json
import sys
from pathlib import Path

P_SECP = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F", 16)
CURVE_B = 7


def derive_coefficients(p: int, seed_hex: str) -> list[int]:
    seed = bytes.fromhex(seed_hex)
    if len(seed) != 32:
        raise ValueError("seed must be exactly 32 bytes")
    bits = p.bit_length()
    width = (bits + 7) // 8
    mask = (1 << bits) - 1
    stream = hashlib.shake_256(b"W-HASH-PD2-HASH-v1" + seed)
    buf_len = 48 * width * 2
    buf = stream.digest(buf_len)
    offset = 0
    coeffs = []
    while len(coeffs) < 48:
        if offset + width > len(buf):
            buf_len *= 2
            buf = stream.digest(buf_len)
        value = int.from_bytes(buf[offset:offset + width], "big") & mask
        offset += width
        if value < p:
            coeffs.append(value)
    return coeffs


def horner(coeffs: list[int], x: int, p: int) -> int:
    out = 0
    for c in reversed(coeffs):
        out = (out * x + c) % p
    return out


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("usage: verify_secp256k1_hash_factor_base.py CONFIG OUTPUT_JSON OUTPUT_CSV")
    config_path, output_path, csv_path = map(Path, sys.argv[1:])
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    result = json.loads(output_path.read_text(encoding="utf-8"))

    p = int(cfg["p"])
    Y = int(cfg["Y"])
    coeffs = [int(c) for c in cfg["coefficients"]]
    assert p == P_SECP, "not the secp256k1 base-field prime"
    assert Y == 10821, "unexpected HASH threshold"
    assert len(coeffs) == 48 and coeffs[-1] != 0, "HASH must have exact degree 47"
    assert derive_coefficients(p, cfg["seed_hex"]) == coeffs, "seed/coefficients mismatch"

    canonical_config = {
        "p": str(p),
        "Y": Y,
        "seed_hex": cfg["seed_hex"],
        "hash_id": cfg.get("hash_id", "W-HASH-PD2-HASH-v1"),
        "coefficients": [str(c) for c in coeffs],
    }
    config_digest = hashlib.sha256(
        json.dumps(canonical_config, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    assert result["hash_config_sha256"] == config_digest
    assert result["p"] == str(p) and result["Y"] == Y
    assert result["seed_hex"] == cfg["seed_hex"]
    assert result["hash_coefficients_low_to_high"] == [str(c) for c in coeffs]
    assert result["sage_version"], "missing Sage version"
    assert result["root_statistics"]["max_fiber_degree"] == 47

    table = result["factor_base"]
    assert result["curve_statistics"]["curve_factor_base_size"] == len(table)
    assert result["root_statistics"]["hash_seed_count"] >= len(table)
    xs = []
    for i, row in enumerate(table):
        assert row["index"] == i, f"non-contiguous index at row {i}"
        x = int(row["x"])
        y = int(row["y_canonical"])
        t = int(row["hash_value"])
        assert 0 <= x < p and 0 <= y < p and 0 <= t < Y
        assert horner(coeffs, x, p) == t, f"HASH mismatch at index {i}"
        assert (y * y - (x * x * x + CURVE_B)) % p == 0, f"curve mismatch at index {i}"
        assert y <= min((-y) % p, p - y), f"non-canonical sign at index {i}"
        xs.append(x)
    assert xs == sorted(xs) and len(xs) == len(set(xs)), "table is not strictly x-sorted"

    with csv_path.open("r", newline="", encoding="utf-8") as f:
        csv_rows = list(csv.DictReader(f))
    assert len(csv_rows) == len(table), "CSV/JSON row count mismatch"
    for i, (csv_row, row) in enumerate(zip(csv_rows, table)):
        assert int(csv_row["index"]) == i
        assert int(csv_row["x"]) == int(row["x"])
        assert int(csv_row["y_canonical"]) == int(row["y_canonical"])
        assert int(csv_row["hash_value"]) == int(row["hash_value"])

    print(json.dumps({
        "independent_validation": "PASS",
        "field_bits": p.bit_length(),
        "hash_degree": 47,
        "Y": Y,
        "hash_seed_count": result["root_statistics"]["hash_seed_count"],
        "factor_base_size": len(table),
        "table_sorted_strictly_by_x": True,
        "indices_zero_based_contiguous": True,
        "all_hash_values_recomputed": len(table),
        "all_curve_equations_checked": len(table),
        "csv_json_rows_identical": len(table),
        "hash_config_sha256": config_digest,
        "sage_version": result["sage_version"],
        "hash_seed_seconds": result["root_statistics"]["hash_seed_seconds"],
        "curve_factor_base_seconds": result["curve_statistics"]["curve_factor_base_seconds"],
        "total_build_seconds": result["total_build_seconds"],
    }, indent=2))


if __name__ == "__main__":
    main()
