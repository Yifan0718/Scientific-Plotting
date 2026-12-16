"""Lossless numeric TeX bindings, independent of plotting and the operating system.

The original IDs remain authoritative. A reversible UTF-8 encoding gives every
tuple of IDs a distinct all-letter TeX command. Readable aliases are conveniences
and are emitted only when they identify exactly one metric.
"""
from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re

_HEX_TO_LETTERS = str.maketrans("0123456789abcdef", "abcdefghijklmnop")


def metric_macro(*parts: str) -> str:
    """Injectively encode a tuple; capital Z cannot occur in an encoded part."""
    if not parts or any(not isinstance(part, str) or not part for part in parts):
        raise ValueError("Metric IDs must be nonempty strings.")
    return "SFWValue" + "Z".join(part.encode("utf-8").hex().translate(_HEX_TO_LETTERS)
                                for part in parts)


def write_metric_definitions(path: Path, values: dict[str, str]) -> None:
    """Write refreshable local values, or a bound set via figure_metrics.tex."""
    for key, value in values.items():
        if not re.fullmatch(r"[A-Za-z]+", key):
            raise ValueError("Metric macro names must contain ASCII letters only.")
        if not isinstance(value, str) or not re.fullmatch(
                r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", value):
            raise ValueError(f"Metric {key} must contain one finite decimal number.")
        try:
            if not Decimal(value).is_finite():
                raise ValueError(f"Metric {key} is not finite.")
        except InvalidOperation as exc:
            raise ValueError(f"Invalid metric {key}.") from exc
    lines = [
        "% Computed numbers only; caption and prose are maintained in TeX.",
        "% Load inside the figure/body group, or bind with \\SFWBindMetrics.",
        r"\providecommand{\SFWMetricStart}{%",
        r"  \ifdefined\SFWLocalMetricCleanup\SFWLocalMetricCleanup\fi%",
        r"  \def\SFWLocalMetricCleanup{}}%",
        r"\providecommand{\SFWMetricValue}[2]{%",
        r"  \expandafter\def\csname#1\endcsname{#2}%",
        r"  \expandafter\def\expandafter\SFWLocalMetricCleanup\expandafter{%",
        r"    \SFWLocalMetricCleanup\expandafter\let\csname#1\endcsname\SFWMetricUndefined}}%",
        r"\SFWMetricStart%",
    ]
    lines.extend(rf"\SFWMetricValue{{{key}}}{{{value}}}%" for key, value in values.items())
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


class MetricRegistry:
    """Retain source identity and expose any omitted ambiguous aliases."""
    def __init__(self) -> None:
        self.records: list[dict] = []
        self._seen: set[str] = set()

    def add(self, parts: tuple[str, ...], value: str, alias: str | None = None) -> str:
        macro = metric_macro(*parts)
        if macro in self._seen:
            raise ValueError(f"Duplicate metric identity: {parts!r}")
        self._seen.add(macro)
        self.records.append({"parts": list(parts), "macro": macro, "value": value,
                             "requested_alias": alias})
        return macro

    def write(self, path: Path) -> dict:
        aliases: dict[str, list[dict]] = defaultdict(list)
        values = {item["macro"]: item["value"] for item in self.records}
        for item in self.records:
            if item["requested_alias"]:
                aliases[item["requested_alias"]].append(item)
        accepted, omitted = {}, []
        for alias, items in aliases.items():
            if (re.fullmatch(r"[A-Za-z]+", alias) and len(items) == 1
                    and alias not in values):
                values[alias] = items[0]["value"]
                accepted[alias] = items[0]["macro"]
            else:
                omitted.append({"alias": alias, "identities": [x["parts"] for x in items],
                                "reason": "ambiguous or not an ASCII-letter command"})
        write_metric_definitions(path, values)
        report = {"schema_version": 1, "identity_encoding": "UTF-8 hex, nibble a-p, tuple separator Z",
                  "metrics": self.records, "aliases": accepted, "omitted_aliases": omitted,
                  "binding_interface": "figure_metrics.tex / SFWBindMetrics"}
        path.with_name("metrics_index.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        return report
