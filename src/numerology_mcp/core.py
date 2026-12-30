# SPDX-License-Identifier: MIT
"""Multi-system numerology engine: Pythagorean, Chaldean, Vedic (Anka Jyotish), Lo Shu Grid.

Pure Python, zero external dependencies. Always returns step-by-step reduction traces.
"""
from __future__ import annotations

import datetime as _dt
from typing import Any, Dict, List, Optional, Tuple

DISCLAIMER = "Educational / traditional calculation — not medical, financial, or legal advice."

PYTHAGOREAN = {
    "A": 1, "J": 1, "S": 1,
    "B": 2, "K": 2, "T": 2,
    "C": 3, "L": 3, "U": 3,
    "D": 4, "M": 4, "V": 4,
    "E": 5, "N": 5, "W": 5,
    "F": 6, "O": 6, "X": 6,
    "G": 7, "P": 7, "Y": 7,
    "H": 8, "Q": 8, "Z": 8,
    "I": 9, "R": 9,
}
CHALDEAN = {
    "A": 1, "I": 1, "J": 1, "Q": 1, "Y": 1,
    "B": 2, "K": 2, "R": 2,
    "C": 3, "G": 3, "L": 3, "S": 3,
    "D": 4, "M": 4, "T": 4,
    "E": 5, "H": 5, "N": 5, "X": 5,
    "U": 6, "V": 6, "W": 6,
    "O": 7, "Z": 7,
    "F": 8, "P": 8,
}
VOWELS = set("AEIOU")
MASTER_NUMBERS = {11, 22, 33}
KARMIC_DEBTS = {13, 14, 16, 19}

VEDIC_PLANETS = {
    1: "Sun", 2: "Moon", 3: "Jupiter", 4: "Rahu", 5: "Mercury",
    6: "Venus", 7: "Ketu", 8: "Saturn", 9: "Mars",
}
VEDIC_FRIENDS = {
    1: {"friendly": [1, 2, 3, 9], "enemy": [6, 8]},
    2: {"friendly": [1, 2, 5], "enemy": [4, 7, 8, 9]},
    3: {"friendly": [1, 2, 3, 9], "enemy": [5, 6]},
    4: {"friendly": [1, 5, 6, 7], "enemy": [2, 8, 9]},
    5: {"friendly": [1, 5, 6], "enemy": [2]},
    6: {"friendly": [4, 5, 6, 8], "enemy": [1, 2]},
    7: {"friendly": [1, 3, 4, 5], "enemy": [2, 8, 9]},
    8: {"friendly": [5, 6], "enemy": [1, 2, 4, 9]},
    9: {"friendly": [1, 2, 3, 9], "enemy": [4, 5]},
}

LO_SHU_PLANES = {
    "Mental (4-9-2)": (4, 9, 2),
    "Emotional (3-5-7)": (3, 5, 7),
    "Practical (8-1-6)": (8, 1, 6),
    "Thought (4-3-8)": (4, 3, 8),
    "Will (9-5-1)": (9, 5, 1),
    "Action (2-7-6)": (2, 7, 6),
    "Golden Yoga (4-5-6)": (4, 5, 6),
    "Silver Yoga (2-5-8)": (2, 5, 8),
}


def _parse_date(date_str: str) -> _dt.date:
    try:
        return _dt.date.fromisoformat(date_str.strip())
    except Exception as exc:
        raise ValueError(f"[INPUT_FIXABLE] Invalid date '{date_str}'. Use YYYY-MM-DD (e.g. '1995-05-14').") from exc


def reduce_number(n: int, preserve_master: bool = True) -> Tuple[int, str, List[int]]:
    """Reduce integer to 1-9 (optionally keeping 11/22/33) with full chain and karmic debt check."""
    cur = abs(int(n))
    steps = [str(cur)]
    karmic = [cur] if cur in KARMIC_DEBTS else []
    while cur > 9 and not (preserve_master and cur in MASTER_NUMBERS):
        digits = [int(c) for c in str(cur)]
        cur = sum(digits)
        steps.append(f"{'+'.join(str(d) for d in digits)}={cur}")
        if cur in KARMIC_DEBTS and cur not in karmic:
            karmic.append(cur)
    return cur, " → ".join(steps), karmic


def _letter_sum(text: str, table: Dict[str, int], mode: str = "all") -> Tuple[int, str]:
    letters = [c for c in text.upper() if c in table]
    if mode == "vowels":
        letters = [c for c in letters if c in VOWELS]
    elif mode == "consonants":
        letters = [c for c in letters if c not in VOWELS]
    pairs = [f"{c}({table[c]})" for c in letters]
    total = sum(table[c] for c in letters)
    return total, " + ".join(pairs)


def universal_day_today() -> Dict[str, Any]:
    today = _dt.date.today()
    y, yc, _ = reduce_number(today.year, False)
    m, mc, _ = reduce_number(today.month, False)
    d, dc, _ = reduce_number(today.day, False)
    u_val, u_chain, _ = reduce_number(y + m + d, True)
    return {
        "date": today.isoformat(),
        "universal_day": u_val,
        "derivation": f"Year {yc} | Month {mc} | Day {dc} → {y}+{m}+{d}={y+m+d} → {u_chain}",
        "disclaimer": DISCLAIMER,
    }


def pythagorean_profile(birth_date: str, full_name: Optional[str] = None) -> Dict[str, Any]:
    d = _parse_date(birth_date)
    yr, yc, yk = reduce_number(d.year, True)
    mr, mc, mk = reduce_number(d.month, True)
    dr, dc, dk = reduce_number(d.day, True)
    lp, lpc, lpk = reduce_number(yr + mr + dr, True)
    bd, bdc, bdk = reduce_number(d.day, True)

    today = _dt.date.today()
    py, pyc, _ = reduce_number(today.year + d.month + d.day, False)
    pm, pmc, _ = reduce_number(py + today.month, False)
    pd, pdc, _ = reduce_number(pm + today.day, False)

    out: Dict[str, Any] = {
        "birth_date": d.isoformat(),
        "life_path": {"value": lp, "chain": f"({yc}) + ({mc}) + ({dc}) → {lpc}", "karmic": sorted(set(yk + mk + dk + lpk))},
        "birthday": {"value": bd, "chain": bdc, "karmic": bdk},
        "personal_cycle": {
            "year": {"value": py, "chain": pyc},
            "month": {"value": pm, "chain": pmc},
            "day": {"value": pd, "chain": pdc},
        },
        "disclaimer": DISCLAIMER,
    }
    if full_name and full_name.strip():
        es, ep = _letter_sum(full_name, PYTHAGOREAN, "all")
        ss, sp = _letter_sum(full_name, PYTHAGOREAN, "vowels")
        ps, pp = _letter_sum(full_name, PYTHAGOREAN, "consonants")
        ev, ec, ek = reduce_number(es, True)
        sv, sc, sk = reduce_number(ss, True)
        pv, pc, pk = reduce_number(ps, True)
        mv, mc2, _ = reduce_number(lp + ev, True)
        out["name_numbers"] = {
            "expression": {"value": ev, "sum": es, "chain": ec, "karmic": ek, "detail": ep},
            "soul_urge": {"value": sv, "sum": ss, "chain": sc, "karmic": sk, "detail": sp},
            "personality": {"value": pv, "sum": ps, "chain": pc, "karmic": pk, "detail": pp},
            "maturity": {"value": mv, "chain": f"{lp}+{ev}={lp+ev} → {mc2}"},
        }
    return out


def chaldean_name_calc(name: str) -> Dict[str, Any]:
    if not name or not any(c.upper() in CHALDEAN for c in name):
        raise ValueError("[INPUT_FIXABLE] Provide a non-empty name containing Latin letters A-Z.")
    parts = []
    grand = 0
    for word in name.strip().split():
        s, detail = _letter_sum(word, CHALDEAN, "all")
        red, chain, _ = reduce_number(s, False)
        parts.append({"word": word, "compound": s, "single": red, "chain": chain, "detail": detail})
        grand += s
    single, chain, _ = reduce_number(grand, False)
    return {"name": name.strip(), "compound_total": grand, "single_total": single, "chain": chain, "words": parts, "disclaimer": DISCLAIMER}


def vedic_numerology(birth_date: str, full_name: Optional[str] = None) -> Dict[str, Any]:
    d = _parse_date(birth_date)
    mulank, m_chain, _ = reduce_number(d.day, False)
    all_digits = [int(c) for c in f"{d.year:04d}{d.month:02d}{d.day:02d}"]
    bhagyank, b_chain, _ = reduce_number(sum(all_digits), False)
    out: Dict[str, Any] = {
        "birth_date": d.isoformat(),
        "mulank": {"value": mulank, "planet": VEDIC_PLANETS[mulank], "chain": m_chain},
        "bhagyank": {"value": bhagyank, "planet": VEDIC_PLANETS[bhagyank], "chain": b_chain},
        "mulank_relations": VEDIC_FRIENDS[mulank],
        "disclaimer": DISCLAIMER,
    }
    if full_name and full_name.strip():
        ch = chaldean_name_calc(full_name)
        out["name_number"] = {"compound": ch["compound_total"], "single": ch["single_total"], "planet": VEDIC_PLANETS[ch["single_total"]]}
    return out


def lo_shu_grid(birth_date: str, gender: Optional[str] = None) -> Dict[str, Any]:
    d = _parse_date(birth_date)
    digits = [int(c) for c in f"{d.day:02d}{d.month:02d}{d.year:04d}" if c != "0"]
    mulank, _, _ = reduce_number(d.day, False)
    bhagyank, _, _ = reduce_number(sum(int(c) for c in f"{d.year:04d}{d.month:02d}{d.day:02d}"), False)
    # Include Driver (only if day >= 10) and Conductor classically
    extra = [bhagyank] + ([mulank] if d.day >= 10 else [])
    counts = {i: 0 for i in range(1, 10)}
    for n in digits + extra:
        counts[n] += 1
    kua = None
    if gender and gender.strip().lower() in ("m", "male", "f", "female"):
        ys, _, _ = reduce_number(d.year, False)
        if gender.strip().lower().startswith("m"):
            k, _, _ = reduce_number(11 - ys, False)
        else:
            k, _, _ = reduce_number(4 + ys, False)
        kua = k
        counts[k] += 1
    present_planes = [name for name, nums in LO_SHU_PLANES.items() if all(counts[n] > 0 for n in nums)]
    missing = [i for i in range(1, 10) if counts[i] == 0]
    grid_rows = [[4, 9, 2], [3, 5, 7], [8, 1, 6]]
    return {
        "birth_date": d.isoformat(),
        "driver_mulank": mulank,
        "conductor_bhagyank": bhagyank,
        "kua": kua,
        "counts": counts,
        "grid": [[f"{n}x{counts[n]}" if counts[n] else "·" for n in row] for row in grid_rows],
        "missing": missing,
        "complete_planes": present_planes,
        "disclaimer": DISCLAIMER,
    }
