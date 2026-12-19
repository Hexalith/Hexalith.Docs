"""Bound the Markdown preview independently of full JSONL output."""
from collections.abc import Iterable
import html
import json
from pathlib import Path

SUMMARY_LIMIT = 256 * 1024
TRUNCATION_NOTICE = b"\nPreview truncated. See stdout for the full findings.\n"


def append_summary(path: Path, headline: str, records: Iterable[dict[str, object]]) -> None:
    """Append whole escaped records, budgeting every byte of the rendered summary."""
    output = bytearray(f"### {headline}\n\n".encode("utf-8"))
    closing = b"</pre>\n"
    truncated = False
    has_records = False
    for record in records:
        prefix = b"\n" if has_records else b"<pre>"
        encoded = html.escape(json.dumps(record, ensure_ascii=False)).encode("utf-8")
        if len(output) + len(prefix) + len(encoded) + len(closing) + len(TRUNCATION_NOTICE) >= SUMMARY_LIMIT:
            truncated = True
            break
        output.extend(prefix)
        output.extend(encoded)
        has_records = True
    if has_records:
        output.extend(closing)
    if truncated:
        output.extend(TRUNCATION_NOTICE)
    with path.open("ab") as stream:
        stream.write(output)
