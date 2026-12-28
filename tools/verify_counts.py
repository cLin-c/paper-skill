"""Check paired accuracy counts. Uses the Python standard library, never writes files."""
import argparse
import json
from fractions import Fraction
from decimal import Decimal, localcontext, ROUND_HALF_UP


def compare(data, places=2):
    if not isinstance(data, list) or not data:
        raise ValueError("Expected a nonempty list of disjoint groups.")
    if type(places) is not int or not 0 <= places <= 8:
        raise ValueError("Decimal places must be 0..8.")

    def display(n):
        with localcontext() as ctx:
            ctx.prec = max(28, len(str(abs(n.numerator))) + len(str(n.denominator)) + places + 4)
            value = Decimal(n.numerator) / Decimal(n.denominator)
            rounded = value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
            return str(rounded if rounded else abs(rounded))

    def stats(a, b):
        return {"a_pct": display(a * 100), "b_pct": display(b * 100),
                "b_minus_a_pp": display((b - a) * 100)}

    seen = set()
    groups = []
    total = a_total = b_total = 0
    a_sum = b_sum = Fraction(0)
    for index, row in enumerate(data, 1):
        if not isinstance(row, dict) or set(row) != {"id", "n", "a", "b"}:
            raise ValueError(f"Row {index} requires exactly id, n, a, b.")
        label = row["id"]
        if not isinstance(label, str) or not label.strip() or label.strip() in seen:
            raise ValueError(f"Missing or repeated id in row {index}.")
        seen.add(label.strip())
        n, a, b = row["n"], row["a"], row["b"]
        if any(type(x) is not int for x in (n, a, b)) or n <= 0 or not (0 <= a <= n and 0 <= b <= n):
            raise ValueError(f"Invalid integer counts or denominator in row {index}.")
        left, right = Fraction(a, n), Fraction(b, n)
        groups.append({"id": label.strip(), "n": n, **stats(left, right)})
        total += n
        a_total += a
        b_total += b
        a_sum += left
        b_sum += right
    return {"groups": groups, "pooled": {"n": total, "a": a_total, "b": b_total,
            **stats(Fraction(a_total, total), Fraction(b_total, total))},
            "equal_group": stats(a_sum / len(groups), b_sum / len(groups))}


def unique_keys(pairs):
    out = dict(pairs)
    if len(out) != len(pairs):
        raise ValueError("Duplicate JSON key in input.")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", help="UTF-8 JSON file with id, n, a and b per group")
    parser.add_argument("--places", type=int, default=2)
    args = parser.parse_args()
    try:
        with open(args.data, encoding="utf-8-sig") as src:
            report = compare(json.load(src, object_pairs_hook=unique_keys), args.places)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
