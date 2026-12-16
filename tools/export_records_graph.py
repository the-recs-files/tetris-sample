#!/usr/bin/env python3
"""Export standing records, sections, edges, and code citations from RelateDB to JSON."""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RELATE_BIN = ROOT / ".relate" / "bin" / "relate"
DEFAULT_STORE = Path.home() / ".local" / "share" / "recs" / "store-tetris"
DEFAULT_OUT = ROOT / "site" / "records-graph.json"

CITATION_RE = re.compile(r"#\s*((?:UC|BR|UL|BC|ADR|DD|IO|UI|SG|PERF)-\d+)\b(.*)$")


def run_cypher(relate_bin: Path, database: Path, statement: str) -> list[dict]:
    cmd = [
        str(relate_bin),
        "--database",
        str(database),
        "--read-only",
        "--json",
        "-c",
        statement,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    payload = json.loads(proc.stdout)
    return payload.get("data", [])


def scan_code_citations(root: Path) -> dict[str, list[dict]]:
    citations: dict[str, list[dict]] = {}
    for folder in ("src/tetris", "tests"):
        base = root / folder
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.py")):
            rel = path.relative_to(root).as_posix()
            for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
                match = CITATION_RE.search(line)
                if not match:
                    continue
                rec_id = match.group(1)
                text = (rec_id + match.group(2)).strip()
                citations.setdefault(rec_id, []).append(
                    {
                        "file": rel,
                        "line": lineno,
                        "text": text,
                        "kind": "test" if rel.startswith("tests/") else "code",
                    }
                )
    return citations


def read_vision(root: Path) -> str:
    vision_path = root / "docs" / "vision.org"
    if not vision_path.exists():
        return ""
    lines = [
        line
        for line in vision_path.read_text(encoding="utf-8").splitlines()
        if not line.startswith("#+")
    ]
    return "\n".join(lines).strip()


def export_graph(relate_bin: Path, database: Path) -> dict:
    status_rows = run_cypher(
        relate_bin,
        database,
        (
            "MATCH (r:Record)-[:STATUS_CHANGE]->(sc:StatusChange) "
            "RETURN r.id AS id, sc.status AS status, sc.at AS at "
            "ORDER BY sc.at DESC"
        ),
    )
    latest_status: dict[str, str] = {}
    for row in status_rows:
        rid = row["id"]
        if rid not in latest_status:
            latest_status[rid] = row["status"]

    standing_ids = {rid for rid, st in latest_status.items() if st == "Accepted"}

    record_rows = run_cypher(
        relate_bin,
        database,
        (
            "MATCH (r:Record) "
            "RETURN r.id AS id, r.kind AS kind, r.title AS title, "
            "r.text AS text, r.recorded_at AS recorded_at, labels(r) AS labels "
            "ORDER BY r.kind, r.id"
        ),
    )

    section_rows = run_cypher(
        relate_bin,
        database,
        (
            "MATCH (r:Record)-[:HAS_SECTION]->(s:Section) "
            "RETURN r.id AS record_id, s.key AS key, s.kind AS kind, "
            "s.order AS ord, s.text AS text "
            "ORDER BY r.id, s.order"
        ),
    )
    sections_by_record: dict[str, list[dict]] = {}
    for row in section_rows:
        rid = row["record_id"]
        if rid not in standing_ids:
            continue
        sections_by_record.setdefault(rid, []).append(
            {
                "key": row.get("key") or "",
                "kind": row.get("kind") or "Section",
                "order": row.get("ord") or 0,
                "text": (row.get("text") or "").strip(),
            }
        )

    edge_rows = run_cypher(
        relate_bin,
        database,
        (
            "MATCH (a:Record)-[e]->(b:Record) "
            "RETURN a.id AS src, '' AS from_section, type(e) AS type, b.id AS dst, properties(e) AS props"
        ),
    )

    section_edge_rows = run_cypher(
        relate_bin,
        database,
        (
            "MATCH (a:Record)-[:HAS_SECTION]->(s:Section)-[e]->(b:Record) "
            "RETURN a.id AS src, s.key AS from_section, type(e) AS type, b.id AS dst, properties(e) AS props"
        ),
    )

    code_citations = scan_code_citations(ROOT)

    nodes = []
    for row in record_rows:
        rid = row["id"]
        if rid not in standing_ids:
            continue
        nodes.append(
            {
                "id": rid,
                "kind": row["kind"],
                "title": row["title"],
                "status": latest_status[rid],
                "text": (row.get("text") or "").strip(),
                "recorded_at": row.get("recorded_at") or "",
                "sections": sections_by_record.get(rid, []),
                "citations": code_citations.get(rid, []),
            }
        )

    edges = []
    seen_edges = set()
    for row in edge_rows + section_edge_rows:
        src, etype, dst = row["src"], row["type"], row["dst"]
        from_section = row.get("from_section") or ""
        if src not in standing_ids or dst not in standing_ids:
            continue
        props = row.get("props") or {}
        sections = props.get("sections") or []
        key = (src, from_section, etype, dst, tuple(sections))
        if key in seen_edges:
            continue
        seen_edges.add(key)
        edges.append(
            {
                "src": src,
                "dst": dst,
                "type": etype,
                "from_section": from_section,
                "sections": sections,
            }
        )

    return {
        "meta": {
            "project": "the-recs-files: Tetris",
            "repo_url": "https://github.com/the-recs-files/tetris-sample",
            "branch": "congruence",
            "store_branch": "records-store",
            "vision": read_vision(ROOT),
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "record_count": len(nodes),
            "edge_count": len(edges),
            "citation_count": sum(len(n["citations"]) for n in nodes),
        },
        "nodes": nodes,
        "edges": edges,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Export standing records graph for GitHub Pages.")
    parser.add_argument(
        "-d",
        "--database",
        default=os.environ.get("RECS_STORE", str(DEFAULT_STORE)),
        help="Path to RelateDB store directory",
    )
    parser.add_argument(
        "--relate-bin",
        default=os.environ.get("RECS_RELATE_BIN", str(DEFAULT_RELATE_BIN)),
        help="Path to relate binary",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=str(DEFAULT_OUT),
        help="Output JSON file path",
    )
    args = parser.parse_args()

    data = export_graph(Path(args.relate_bin).expanduser(), Path(args.database).expanduser())
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(
        f"Exported {data['meta']['record_count']} standing records, "
        f"{data['meta']['edge_count']} edges, and "
        f"{data['meta']['citation_count']} code/test citations to {out_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
