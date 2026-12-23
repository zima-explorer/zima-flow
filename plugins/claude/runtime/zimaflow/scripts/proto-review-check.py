#!/usr/bin/env python3
"""Check the declared page states and transitions in a proto-review artifact pair."""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

STATE_ID = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
INDEX_HEADING = re.compile(r"##\s+(?:[^\s、]+、)?页面 / 状态—跳转清单\s*")
VOID_TAGS = frozenset("area base br col embed hr img input link meta param source track wbr".split())


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip()[1:-1])]


def read_index(markdown: str, errors: list[str]) -> dict[str, set[str]]:
    sections = []
    in_section = False
    fence = ""
    for line in markdown.splitlines():
        boundary = re.match(r" {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if boundary and boundary[1].startswith(fence) and not boundary[2].strip():
                fence = ""
            continue
        if boundary:
            fence = boundary[1]
            if in_section:
                sections[-1].append("")
            continue
        if re.match(r"#{1,2}\s+", line):
            in_section = INDEX_HEADING.fullmatch(line) is not None
            if in_section:
                sections.append([])
        elif in_section:
            sections[-1].append(line.strip())

    if len(sections) != 1:
        errors.append("review notes: expected one 页面 / 状态—跳转清单 heading")
        return {}

    lines = sections[0]
    headers = []
    for index, line in enumerate(lines):
        if line.startswith("|") and line.endswith("|"):
            cells = table_cells(line)
            if "状态 ID" in cells and "跳转目标" in cells:
                headers.append((index, cells))
    if len(headers) != 1:
        errors.append("review notes: expected one table with 状态 ID and 跳转目标")
        return {}

    header_index, columns = headers[0]
    if len(columns) != len(set(columns)):
        errors.append("review notes: duplicate table column")
        return {}
    id_column = columns.index("状态 ID")
    links_column = columns.index("跳转目标")
    table_lines = []
    for line in lines[header_index + 1:]:
        if not (line.startswith("|") and line.endswith("|")):
            break
        table_lines.append(table_cells(line))
    if (
        not table_lines
        or len(table_lines[0]) != len(columns)
        or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in table_lines[0])
    ):
        errors.append("review notes: expected a Markdown table separator")
        return {}

    states = {}
    for row_number, row in enumerate(table_lines[1:], start=1):
        if len(row) != len(columns):
            errors.append(f"review notes: wrong column count in row {row_number}")
            continue
        state_match = re.fullmatch(rf"`({STATE_ID})`", row[id_column])
        if not state_match:
            errors.append(f"review notes: invalid state ID in row {row_number}: {row[id_column]!r}")
            continue
        state = state_match[1]
        if state in states:
            errors.append(f"review notes: duplicate state ID {state!r}")
            continue
        targets = set()
        states[state] = targets
        if row[links_column] == "-":
            continue
        for target in row[links_column].split(","):
            target_match = re.fullmatch(rf"`({STATE_ID})`", target.strip())
            if target_match:
                targets.add(target_match[1])
            else:
                errors.append(f"review notes: invalid target for {state!r}: {target.strip()!r}")
    if not states:
        errors.append("review notes: state table has no valid rows")
    return states


class PrototypeHTML(HTMLParser):
    def __init__(self, errors: list[str]) -> None:
        super().__init__()
        self.errors = errors
        self.ids: set[str] = set()
        self.states: dict[str, set[str]] = {}
        self.nav_count = 0
        self.nav_targets: set[str] = set()
        self.open_tags: list[tuple[str, str | None, bool]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        _, owner, in_nav = self.open_tags[-1] if self.open_tags else ("", None, False)
        if any(open_tag in {"template", "textarea", "title"} for open_tag, _, _ in self.open_tags):
            if tag not in VOID_TAGS:
                self.open_tags.append((tag, owner, in_nav))
            return
        # HTML keeps the first occurrence of a duplicate attribute.
        attributes = {}
        for name, value in attrs:
            attributes.setdefault(name, value)
        state_id = attributes.get("id") or ""
        line = self.getpos()[0]
        if state_id:
            if state_id in self.ids:
                self.errors.append(f"HTML line {line}: duplicate id {state_id!r}")
            self.ids.add(state_id)
        if "data-proto-nav" in attributes:
            if tag != "nav" or owner is not None:
                self.errors.append(f"HTML line {line}: expected a review nav outside state elements")
            else:
                self.nav_count += 1
                in_nav = True
        if "data-proto-state" in attributes:
            if in_nav:
                self.errors.append(f"HTML line {line}: state element inside the review nav")
            if not re.fullmatch(STATE_ID, state_id) or tag in VOID_TAGS:
                self.errors.append(f"HTML line {line}: invalid state element or ID {state_id!r}")
            else:
                if owner is not None:
                    self.errors.append(f"HTML line {line}: nested state {state_id!r}")
                owner = state_id
                self.states.setdefault(owner, set())

        href = attributes.get("href") or ""
        if in_nav and tag == "a":
            target = re.fullmatch(rf"#({STATE_ID})", href)
            if not target:
                self.errors.append(f"HTML line {line}: invalid review nav href {href!r}")
            elif target[1] in self.nav_targets:
                self.errors.append(f"HTML line {line}: duplicate review nav target {target[1]!r}")
            else:
                self.nav_targets.add(target[1])
        if "data-proto-link" in attributes:
            target = re.fullmatch(rf"#({STATE_ID})", href)
            if tag != "a" or owner is None or not target:
                self.errors.append(
                    f"HTML line {line}: expected a link inside a state with href='#state-id', got {href!r}"
                )
            else:
                self.states[owner].add(target[1])

        if tag not in VOID_TAGS:
            self.open_tags.append((tag, owner, in_nav))

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.open_tags) - 1, -1, -1):
            if self.open_tags[index][0] == tag:
                del self.open_tags[index:]
                return


def check(html: str, markdown: str) -> list[str]:
    errors: list[str] = []
    expected = read_index(markdown, errors)
    document = PrototypeHTML(errors)
    document.feed(html)
    document.close()
    actual = document.states
    if not actual:
        errors.append("HTML: no elements with data-proto-state and a valid id")
    if document.nav_count != 1:
        errors.append("HTML: expected one nav with data-proto-nav")
    for state in sorted(actual.keys() - document.nav_targets):
        errors.append(f"HTML: review nav is missing state {state!r}")
    for target in sorted(document.nav_targets - actual.keys()):
        errors.append(f"HTML: review nav references unknown state {target!r}")
    for state in sorted(expected.keys() - actual.keys()):
        errors.append(f"HTML: missing state {state!r}")
    for state in sorted(actual.keys() - expected.keys()):
        errors.append(f"review notes: missing state {state!r} found in HTML")
    for label, states in (("review notes", expected), ("HTML", actual)):
        for state, targets in sorted(states.items()):
            for target in sorted(targets - states.keys()):
                errors.append(f"{label}: state {state!r} references unknown target {target!r}")
    for state in sorted(expected.keys() & actual.keys()):
        for target in sorted(expected[state] - actual[state]):
            errors.append(f"HTML: missing declared link {state!r} -> {target!r}")
        for target in sorted(actual[state] - expected[state]):
            errors.append(f"review notes: missing declared link {state!r} -> {target!r} found in HTML")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prototype", type=Path, help="prototype HTML file (UTF-8)")
    parser.add_argument("notes", type=Path, help="review notes Markdown file (UTF-8)")
    args = parser.parse_args()
    try:
        errors = check(
            args.prototype.read_text(encoding="utf-8-sig"),
            args.notes.read_text(encoding="utf-8-sig"),
        )
    except (OSError, UnicodeError) as error:
        print(f"proto-review check: {error}", file=sys.stderr)
        return 1
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print("proto-review check passed: declared states and links match")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
