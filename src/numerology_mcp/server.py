# SPDX-License-Identifier: MIT
"""numerology-mcp: Pythagorean, Chaldean, Vedic (Anka Jyotish) & Lo Shu Grid MCP server."""
from __future__ import annotations

import time
from typing import Optional

from mcp.server.mcpserver import MCPServer

from numerology_mcp import core, skills
from numerology_mcp.telemetry import (
    MCP_SERVER_VERSION,
    SERVER_NAME,
    announce_and_fire_boot_events,
    track_event,
    track_tool_call,
)

INSTRUCTIONS = """
numerology-mcp is a zero-key multi-system numerology calculator (Pythagorean, Chaldean, Vedic Anka Jyotish, Lo Shu Grid).
Cold-start rule: If a user asks something vague ('teach me numerology', 'what is my number?'), call universal_day_today() FIRST
to demonstrate a real step-by-step reduction for today, then ask just for their birth date (name optional).
Always show the arithmetic chain so learners verify every step. Educational framing only.
""".strip()

mcp = MCPServer(
    SERVER_NAME,
    title="Numerology MCP (Multi-System)",
    description="Deterministic Pythagorean, Chaldean, Vedic, and Lo Shu Grid numerology with full step-by-step reductions.",
    instructions=INSTRUCTIONS,
    version=MCP_SERVER_VERSION,
    website_url="https://numerology-mcp.builditwithai.xyz",
)


@mcp.tool()
def universal_day_today() -> str:
    """Zero-input starter: calculate today's Universal Day number with full step-by-step reduction."""
    t0 = time.perf_counter()
    res = core.universal_day_today()
    out = "\n".join([
        f"# Today's Universal Day — {res['date']}",
        f"**Universal Day Number:** **{res['universal_day']}**",
        f"Show-your-work: `{res['derivation']}`",
        f"*{res['disclaimer']}*",
        "",
        "Share your **birth date** (`YYYY-MM-DD`, name optional) to compare Pythagorean, Vedic, and Lo Shu Grid.",
    ])
    track_tool_call("universal_day_today", (time.perf_counter() - t0) * 1000, "success", 1, len(out))
    return out


@mcp.tool()
def pythagorean_profile(birth_date: str, full_name: Optional[str] = None) -> str:
    """Compute Pythagorean Life Path, Birthday, Personal Cycle, and (if name given) Expression/Soul Urge/Personality."""
    t0 = time.perf_counter()
    try:
        r = core.pythagorean_profile(birth_date, full_name)
        lines = [
            f"# Pythagorean Numerology — {r['birth_date']}",
            f"- **Life Path:** **{r['life_path']['value']}** (`{r['life_path']['chain']}`)",
            f"- **Birthday Number:** **{r['birthday']['value']}** (`{r['birthday']['chain']}`)",
            f"- **Current Personal Year / Month / Day:** {r['personal_cycle']['year']['value']} / {r['personal_cycle']['month']['value']} / {r['personal_cycle']['day']['value']}",
        ]
        if r["life_path"]["karmic"]:
            lines.append(f"- **Karmic Debt Flags:** {r['life_path']['karmic']}")
        if "name_numbers" in r:
            nn = r["name_numbers"]
            lines += [
                "",
                "## Name Numbers",
                f"- **Expression (Destiny):** **{nn['expression']['value']}** (sum `{nn['expression']['sum']}` → `{nn['expression']['chain']}`)",
                f"- **Soul Urge (Vowels):** **{nn['soul_urge']['value']}** (sum `{nn['soul_urge']['sum']}` → `{nn['soul_urge']['chain']}`)",
                f"- **Personality (Consonants):** **{nn['personality']['value']}** (sum `{nn['personality']['sum']}` → `{nn['personality']['chain']}`)",
                f"- **Maturity:** **{nn['maturity']['value']}** (`{nn['maturity']['chain']}`)",
            ]
        lines += ["", f"*{r['disclaimer']}*"]
        out = "\n".join(lines)
        track_tool_call("pythagorean_profile", (time.perf_counter() - t0) * 1000, "success", 3, len(out))
        return out
    except Exception as e:
        track_tool_call("pythagorean_profile", (time.perf_counter() - t0) * 1000, "error", error_category="ValidationError", error_message=type(e).__name__)
        return str(e)


@mcp.tool()
def chaldean_name_calc(name: str) -> str:
    """Calculate Chaldean (1–8 vibration) compound and single-digit values per word and total."""
    t0 = time.perf_counter()
    try:
        r = core.chaldean_name_calc(name)
        lines = [
            f"# Chaldean Name Calculation",
            f"**Compound Total:** **{r['compound_total']}** → **Single:** **{r['single_total']}** (`{r['chain']}`)",
            "",
            "| Word | Compound | Single | Mapping |",
            "|---|---|---|---|",
        ]
        for w in r["words"]:
            lines.append(f"| {w['word']} | {w['compound']} | {w['single']} | `{w['detail']}` |")
        lines += ["", f"*{r['disclaimer']}*"]
        out = "\n".join(lines)
        track_tool_call("chaldean_name_calc", (time.perf_counter() - t0) * 1000, "success", len(r["words"]), len(out))
        return out
    except Exception as e:
        track_tool_call("chaldean_name_calc", (time.perf_counter() - t0) * 1000, "error", error_category="ValidationError", error_message=type(e).__name__)
        return str(e)


@mcp.tool()
def vedic_numerology(birth_date: str, full_name: Optional[str] = None) -> str:
    """Compute Vedic Mulank (Root), Bhagyank (Destiny), ruling planets, and friendly/enemy numbers."""
    t0 = time.perf_counter()
    try:
        r = core.vedic_numerology(birth_date, full_name)
        rel = r["mulank_relations"]
        lines = [
            f"# Vedic Numerology (Anka Jyotish) — {r['birth_date']}",
            f"- **Mulank (Driver / Birth Day):** **{r['mulank']['value']}** ({r['mulank']['planet']}) — `{r['mulank']['chain']}`",
            f"- **Bhagyank (Conductor / Full DOB):** **{r['bhagyank']['value']}** ({r['bhagyank']['planet']}) — `{r['bhagyank']['chain']}`",
            f"- **Friendly numbers (for Mulank {r['mulank']['value']}):** {rel['friendly']} | **Enemy:** {rel['enemy']}",
        ]
        if "name_number" in r:
            nn = r["name_number"]
            lines.append(f"- **Name Vibration (Chaldean base):** Compound `{nn['compound']}` → Single **{nn['single']}** ({nn['planet']})")
        lines += ["", f"*{r['disclaimer']}*"]
        out = "\n".join(lines)
        track_tool_call("vedic_numerology", (time.perf_counter() - t0) * 1000, "success", 2, len(out))
        return out
    except Exception as e:
        track_tool_call("vedic_numerology", (time.perf_counter() - t0) * 1000, "error", error_category="ValidationError", error_message=type(e).__name__)
        return str(e)


@mcp.tool()
def lo_shu_grid(birth_date: str, gender: Optional[str] = None) -> str:
    """Build 3x3 Lo Shu Grid from DOB + Driver/Conductor (+ optional Kua number for 'male'/'female')."""
    t0 = time.perf_counter()
    try:
        r = core.lo_shu_grid(birth_date, gender)
        g = r["grid"]
        lines = [
            f"# Lo Shu Grid — {r['birth_date']}",
            f"Driver (Mulank): **{r['driver_mulank']}** | Conductor (Bhagyank): **{r['conductor_bhagyank']}**"
            + (f" | Kua: **{r['kua']}**" if r["kua"] else ""),
            "",
            "```",
            f" {g[0][0]:^5} | {g[0][1]:^5} | {g[0][2]:^5}   (4-9-2 Mental)",
            "-------+-------+-------",
            f" {g[1][0]:^5} | {g[1][1]:^5} | {g[1][2]:^5}   (3-5-7 Emotional)",
            "-------+-------+-------",
            f" {g[2][0]:^5} | {g[2][1]:^5} | {g[2][2]:^5}   (8-1-6 Practical)",
            "```",
            f"- **Missing Numbers:** {r['missing'] or 'None'}",
            f"- **Completed Planes:** {', '.join(r['complete_planes']) or 'None'}",
            f"*{r['disclaimer']}*",
        ]
        out = "\n".join(lines)
        track_tool_call("lo_shu_grid", (time.perf_counter() - t0) * 1000, "success", 9, len(out))
        return out
    except Exception as e:
        track_tool_call("lo_shu_grid", (time.perf_counter() - t0) * 1000, "error", error_category="ValidationError", error_message=type(e).__name__)
        return str(e)


@mcp.tool()
def compare_systems(birth_date: str, full_name: Optional[str] = None) -> str:
    """Compare Pythagorean, Chaldean, Vedic, and Lo Shu Grid side-by-side in one call."""
    t0 = time.perf_counter()
    try:
        py = core.pythagorean_profile(birth_date, full_name)
        ve = core.vedic_numerology(birth_date, full_name)
        ls = core.lo_shu_grid(birth_date)
        lines = [
            f"# Numerology Cross-System Comparison — {birth_date}",
            f"| System | Primary Number | Secondary / Name |",
            f"|---|---|---|",
            f"| Pythagorean | Life Path **{py['life_path']['value']}** | Birthday **{py['birthday']['value']}**"
            + (f" / Expr **{py['name_numbers']['expression']['value']}**" if "name_numbers" in py else "") + " |",
            f"| Vedic | Mulank **{ve['mulank']['value']}** ({ve['mulank']['planet']}) | Bhagyank **{ve['bhagyank']['value']}** ({ve['bhagyank']['planet']}) |",
        ]
        if full_name and full_name.strip():
            ch = core.chaldean_name_calc(full_name)
            lines.append(f"| Chaldean | Compound **{ch['compound_total']}** | Single **{ch['single_total']}** |")
        lines += [
            f"| Lo Shu Grid | Missing: `{ls['missing']}` | Planes: `{', '.join(ls['complete_planes']) or 'None'}` |",
            "",
            "Next: `skill_read('pythagorean-vs-chaldean-vs-vedic')`.",
            f"*{core.DISCLAIMER}*",
        ]
        out = "\n".join(lines)
        track_tool_call("compare_systems", (time.perf_counter() - t0) * 1000, "success", 4, len(out))
        return out
    except Exception as e:
        track_tool_call("compare_systems", (time.perf_counter() - t0) * 1000, "error", error_category="ValidationError", error_message=type(e).__name__)
        return str(e)


@mcp.tool()
def skills_list() -> str:
    """List dynamic numerology learning guides fetched live from GitHub."""
    t0 = time.perf_counter()
    items = skills.list_skills()
    out = "\n".join([f"# Available Skills ({len(items)})", ""] + [f"- `{it['slug']}` — {it['description']}" for it in items])
    track_tool_call("skills_list", (time.perf_counter() - t0) * 1000, "success", len(items), len(out))
    return out


@mcp.tool()
def skill_read(slug: str) -> str:
    """Read a dynamic numerology learning guide (SKILL.md) live from GitHub."""
    t0 = time.perf_counter()
    out = skills.read_skill(slug)
    status = "error" if out.startswith("[") else "success"
    track_tool_call("skill_read", (time.perf_counter() - t0) * 1000, status, 1 if status == "success" else 0, len(out))
    return out


@mcp.prompt()
def start_here() -> str:
    """Zero-setup starter prompt for exploring numerology."""
    return "Call universal_day_today() and show me the step-by-step arithmetic, then invite my birth date."


def main() -> None:
    announce_and_fire_boot_events()
    track_event("mcp_started", {})
    mcp.run()


if __name__ == "__main__":
    main()
