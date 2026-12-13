"""Adversarial repository audit: structural claims that must never regress.

These tests do not prove field performance, pricing, or legality. They
guard the publishable package itself: bilingual parity, working internal
links, bilingual simulation headings, no personal-data patterns, and no
affirmative version of claims the plan explicitly rejects.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BILINGUAL_PAIRS = [
    ("README.pt-BR.md", "README.md"),
    ("docs/MANIFESTO.pt-BR.md", "docs/MANIFESTO.en.md"),
    ("docs/PLAN.pt-BR.md", "docs/PLAN.en.md"),
]

# Affirmative claims the plan rejects; negated or quoted-as-false forms in
# the documents deliberately do not match these exact phrases.
FORBIDDEN_AFFIRMATIVE_CLAIMS = [
    "celular atual recebe eLoran",
    "current phone receives eLoran",
    "celular recebe eLoran só por software",
    "phone receives eLoran by software alone",
    "garante precisão de",
    "guarantees accuracy of",
    "precisão garantida",
    "guaranteed accuracy",
    "substitui o GNSS em todo o território",
    "replaces GNSS across the whole territory",
]


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def tracked_markdown():
    return [
        path
        for path in sorted(ROOT.rglob("*.md"))
        if ".git" not in path.parts
    ]


class RepositoryAuditTest(unittest.TestCase):
    def test_bilingual_pairs_have_equal_lines_and_headings(self):
        for pt, en in BILINGUAL_PAIRS:
            with self.subTest(pair=(pt, en)):
                pt_lines = read(pt).splitlines()
                en_lines = read(en).splitlines()
                self.assertEqual(len(pt_lines), len(en_lines))
                pt_headings = [l for l in pt_lines if l.startswith("#")]
                en_headings = [l for l in en_lines if l.startswith("#")]
                self.assertEqual(len(pt_headings), len(en_headings))
                self.assertEqual(
                    [len(l) - len(l.lstrip("#")) for l in pt_headings],
                    [len(l) - len(l.lstrip("#")) for l in en_headings],
                )

    def test_internal_markdown_links_resolve(self):
        broken = []
        for path in tracked_markdown():
            for match in re.finditer(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                target = match.group(1).split("#")[0].strip()
                if not target or target.startswith(("http://", "https://", "mailto:")):
                    continue
                if not (path.parent / target).exists():
                    broken.append(f"{path.relative_to(ROOT)} -> {target}")
        self.assertEqual(broken, [])

    def test_simulation_headings_are_bilingual(self):
        headings = [
            line
            for line in read("docs/SIMULATION_RESULTS.md").splitlines()
            if line.startswith("## ")
        ]
        self.assertTrue(headings)
        self.assertEqual([h for h in headings if " / " not in h], [])

    def test_no_personal_data_patterns_in_markdown(self):
        email = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        cpf = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
        offenders = []
        for path in tracked_markdown():
            text = path.read_text(encoding="utf-8")
            if email.search(text) or cpf.search(text):
                offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [])

    def test_no_forbidden_affirmative_claims(self):
        offenders = []
        for path in tracked_markdown():
            text = path.read_text(encoding="utf-8")
            for claim in FORBIDDEN_AFFIRMATIVE_CLAIMS:
                if claim in text:
                    offenders.append(f"{path.relative_to(ROOT)}: {claim}")
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
