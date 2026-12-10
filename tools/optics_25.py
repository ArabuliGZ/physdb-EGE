"""Editorial suitability for optics at position 25 of the 2027 catalogue."""
import sqlite3
from pathlib import Path


def optics_reason(points: int) -> str:
    reason = "Оптика. По редакционному правилу каталога задача частично подходит для позиции №25 ЕГЭ 2027."
    if points != 3:
        reason += f" В исходном варианте максимум баллов — {points}, в позиции №25 — 3."
    return reason


def apply_to_catalogue(con: sqlite3.Connection) -> int:
    # Reviewed source occurrences, including the historical numbering.
    sources = {
        (2022, 29): ("1", "2", "3", "4"),
        (2023, 26): ("1", "3"),
        (2026, 25): ("1", "2", "3", "4", "ДОСРОК-1", "ОСНОВ-ДВ-1", "ОТКРЫТ-1"),
    }
    changed = 0
    for (year, number), variants in sources.items():
        for variant in variants:
            row = con.execute("""SELECT p.id,p.max_points FROM problems p JOIN variants v ON v.id=p.variant_id
                JOIN relevance r ON r.problem_id=p.id AND r.exam_year=2027 AND r.target_problem_number=25
                WHERE v.exam_year=? AND v.variant_number=? AND p.problem_number=? AND p.alternative_number=1""",
                (year, variant, number)).fetchone()
            if row is None:
                raise ValueError(f"Missing assessment: {year}-{variant} №{number}")
            pid, points = row
            reason = optics_reason(points)
            changed += con.execute("""UPDATE relevance SET verdict='partial',topic_match=1,format_match=1,
                reason=?,assessed_at=CURRENT_TIMESTAMP WHERE problem_id=? AND exam_year=2027
                AND target_problem_number=25 AND (verdict<>'partial' OR topic_match<>1 OR format_match<>1 OR reason<>?)""",
                (reason, pid, reason)).rowcount
            if year == 2022:
                con.execute("UPDATE problems SET topic='electrodynamics' WHERE id=? AND topic='quantum'", (pid,))
    return changed


if __name__ == "__main__":
    with sqlite3.connect(Path(__file__).resolve().parents[1] / "data/phyege.sqlite3") as con:
        print("Updated optics assessments:", apply_to_catalogue(con))
