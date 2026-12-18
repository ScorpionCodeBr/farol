"""Adversarial repository audit: structural claims that must never regress.

These tests do not prove field performance, pricing, or legality. They
guard the publishable package itself: bilingual structural and numeric
parity, working internal
links, bilingual simulation headings, no personal-data patterns, and no
affirmative version of claims the plan explicitly rejects.
"""

import re
import unittest
from collections import Counter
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


def numbers_in(line, lang):
    """Numeric values in one line, parsed with that language's separators.

    Portuguese uses dot for thousands and comma for decimals; English is
    the reverse. Parenthesised integer pairs such as (100,2) are two
    integers in both languages, not a decimal. A trailing scale word
    (PT "120 mil", EN "120 thousand") multiplies by 1000. Multi-dot
    section references such as 2.2.2 stay strings in both languages.
    """
    line = (
        line.replace("²", " 2")
        .replace("³", " 3")
        .replace("½", " 0.5 ")
        .replace("¼", " 0.25 ")
    )
    line = re.sub(r"\((\d+),(\d+)\)", r"(\1 \2)", line)
    values = []
    for match in re.finditer(r"(\d+(?:[.,]\d+)*)(\s+(?:mil|thousand)\b)?", line):
        token, scale = match.group(1), match.group(2)
        if lang == "pt":
            if "," in token:
                token = token.replace(".", "").replace(",", ".")
            elif token.count(".") >= 1 and all(
                len(part) == 3 for part in token.split(".")[1:]
            ):
                token = token.replace(".", "")
            elif token.count(".") > 1:
                values.append(token)
                continue
        else:
            if "." in token and "," in token:
                token = token.replace(",", "")
            elif "," in token and all(
                len(part) == 3 for part in token.split(",")[1:]
            ):
                token = token.replace(",", "")
            elif "," in token or token.count(".") > 1:
                values.append(token)
                continue
        value = float(token)
        if scale:
            value *= 1000
        values.append(value)
    return values


def tracked_markdown():
    return [
        path
        for path in sorted(ROOT.rglob("*.md"))
        if ".git" not in path.parts
    ]


# Pattern lengths are bounded on purpose: an unbounded e-mail or link
# pattern is quadratic on a long unbroken token (a pasted base64 block
# would stall this audit for seconds), and no real address or link
# target in these documents comes near the bounds.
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

    def test_bilingual_pairs_carry_the_same_numbers(self):
        # Line-for-line numeric parity: every quantitative claim must
        # appear with the same value in both languages. Order within a
        # line may differ (dates), so multisets are compared. The only
        # allowance is a difference made solely of the small integers
        # 0-3, which carry notation rather than quantities in these
        # documents (t-squared spelled out vs t^2, "2-D" vs the
        # Portuguese word for two-dimensional, and similar).
        for pt, en in BILINGUAL_PAIRS:
            pt_lines = read(pt).splitlines()
            en_lines = read(en).splitlines()
            for index, (pt_line, en_line) in enumerate(
                zip(pt_lines, en_lines), start=1
            ):
                pt_numbers = Counter(map(str, numbers_in(pt_line, "pt")))
                en_numbers = Counter(map(str, numbers_in(en_line, "en")))
                difference = (pt_numbers - en_numbers) + (
                    en_numbers - pt_numbers
                )
                if not difference:
                    continue
                # Tightened 2026-12-17: at most ONE such small integer
                # per line. The old rule forgave any number of them,
                # which could hide a real quantity drifting between
                # languages behind notation.
                if sum(difference.values()) <= 1 and all(
                    float(value) == int(float(value)) and 0 <= float(value) <= 3
                    for value in difference
                ):
                    continue
                self.fail(
                    f"{pt}:{index} vs {en}:{index} numeric mismatch "
                    f"pt-only={list((pt_numbers - en_numbers).elements())} "
                    f"en-only={list((en_numbers - pt_numbers).elements())}"
                )

    def test_internal_markdown_links_resolve(self):
        broken = []
        for path in tracked_markdown():
            for match in re.finditer(r"\]\(([^)]{1,500})\)", path.read_text(encoding="utf-8")):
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
        patterns = [
            re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,255}\.[A-Za-z]{2,63}"),
            re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),          # CPF
            re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b"),  # CNPJ
            re.compile(r"\(\d{2}\)\s*\d{4,5}-\d{4}\b"),            # BR phone
            re.compile(r"\b\d{5}-\d{3}\b"),                          # CEP
        ]
        offenders = []
        for path in tracked_markdown():
            text = path.read_text(encoding="utf-8")
            if any(pattern.search(text) for pattern in patterns):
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

    def test_forbidden_claims_also_as_paraphrases(self):
        # Exact phrases let a paraphrase through. Scan sentences for
        # the rejected ideas in either word order, skipping sentences
        # that negate or reject them -- the documents must be free to
        # say what they do NOT claim.
        ideas = [
            re.compile(r"(guarantee|guaranteed|assured|garante|garantid\w*)"
                       r"[^.]{0,60}(accuracy|precis\w*)", re.I),
            re.compile(r"(accuracy|precis\w*)[^.]{0,60}"
                       r"(guarantee|guaranteed|assured|garante|garantid\w*)",
                       re.I),
            re.compile(r"(eLoran)[^.]{0,80}"
                       r"(already authorized|j\u00e1 autorizado)", re.I),
            re.compile(r"(current phones?|celulares? atua\w*)[^.]{0,60}"
                       r"(receive eLoran|recebe\w* eLoran)", re.I),
        ]
        negation = re.compile(
            r"\b(not|never|no|none|reject\w*|cannot|can.t|n\u00e3o|nunca|"
            r"nenhum\w*|sem|rejeita\w*)\b", re.I)
        offenders = []
        for path in tracked_markdown():
            if path.name == "SIMULATION_RESULTS.md":
                continue
            for sentence in re.split(r"(?<=[.;])\s+",
                                     path.read_text(encoding="utf-8")):
                if negation.search(sentence):
                    continue
                if any(idea.search(sentence) for idea in ideas):
                    offenders.append(
                        f"{path.relative_to(ROOT)}: {sentence[:140]}")
        self.assertEqual(offenders, [])

    def test_one_version_everywhere_and_no_reply_pendency(self):
        for name in ("README.md", "README.pt-BR.md", "docs/PLAN.en.md",
                     "docs/PLAN.pt-BR.md", "docs/SOURCES.md",
                     "docs/SIMULATION_RESULTS.md"):
            text = read(name)
            self.assertNotIn("0.1 \u2014 proposal", text, name)
            self.assertNotIn("0.1 \u2014 proposta", text, name)
            self.assertNotIn("Version 0.1", text, name)
            self.assertNotIn("vers\u00e3o 0.1", text, name)
            self.assertNotIn("version 0.1", text, name)
            # No organ reply is a pendency of this repository.
            for phrase in ("No regulator reply", "Sem resposta de regulador",
                           "formal reply from the regulator",
                           "resposta formal de regulador"):
                self.assertNotIn(phrase, text, f"{name}: {phrase}")
        self.assertIn("Version 1.0, with post-v1.0 hardening",
                      read("docs/SIMULATION_RESULTS.md"))
        # One maintained quickstart: the results file points at the
        # README instead of carrying a second, drifting copy.
        self.assertIn("../README.md#test-the-claims",
                      read("docs/SIMULATION_RESULTS.md"))
        self.assertIn("**Version:** 1.0", read("docs/PLAN.en.md"))
        self.assertIn("**Vers\u00e3o:** 1.0", read("docs/PLAN.pt-BR.md"))

    def test_brazilian_bands_and_corrections_are_named(self):
        en, pt = read("docs/PLAN.en.md"), read("docs/PLAN.pt-BR.md")
        for needle in ("902 MHz to 907.5 MHz", "915 MHz to 928 MHz",
                       "868 MHz", "3.7 GHz to 10.6 GHz",
                       "Private Limited Service",
                       "farol_authentication.py", "farol_programme_cost.py",
                       "213,421,037", "hundreds of metres is the honest"):
            self.assertIn(needle, en, needle)
        for needle in ("902 MHz a 907,5 MHz", "915 MHz a 928 MHz",
                       "868 MHz", "3,7 GHz a 10,6 GHz",
                       "Servi\u00e7o Limitado Privado",
                       "farol_authentication.py", "farol_programme_cost.py",
                       "213.421.037", "centenas de metros \u00e9 a expectativa"):
            self.assertIn(needle, pt, needle)

    def test_plan_contents_anchors_resolve(self):
        def slug(heading):
            # GitHub-faithful: lower-case, drop punctuation other than
            # hyphens, then EACH space becomes a hyphen with no
            # collapsing -- an em dash between spaces therefore leaves
            # a double hyphen ("stands--and"). The old slugger
            # collapsed whitespace and so blessed a broken anchor.
            text = heading.lstrip("#").strip().lower()
            text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
            return text.replace(" ", "-")

        def anchors_of(path):
            return {slug(l) for l in path.read_text(encoding="utf-8")
                    .splitlines() if l.startswith("#")}

        self.assertEqual(
            slug("## 2. Where Brazil stands \u2014 and where it is behind"),
            "2-where-brazil-stands--and-where-it-is-behind")
        for name in ("docs/PLAN.en.md", "docs/PLAN.pt-BR.md"):
            linked = [m.group(1) for l in read(name).splitlines()
                      for m in re.finditer(r"\]\(#([^)]{1,500})\)", l)]
            self.assertGreaterEqual(len(linked), 14, name)
        # Every anchor link in every markdown file, same-file or
        # cross-file, must resolve under the GitHub slugger.
        broken = []
        for path in tracked_markdown():
            for match in re.finditer(r"\]\(([^)]{0,500}#[^)]{1,500})\)",
                                     path.read_text(encoding="utf-8")):
                target, _, anchor = match.group(1).partition("#")
                if target.startswith(("http://", "https://")):
                    continue
                dest = path if not target else (path.parent / target)
                if not dest.exists() or anchor not in anchors_of(dest):
                    broken.append(f"{path.relative_to(ROOT)} -> "
                                  f"{match.group(1)}")
        self.assertEqual(broken, [])

    def test_plan_cost_table_matches_cost_code(self):
        # Docs must not drift from code: parse the section 8 table in
        # both languages and pin every cell to farol_programme_cost.
        import sys
        sys.path.insert(0, str(ROOT / "simulations"))
        from farol_programme_cost import PRICED_SCENARIOS, programme_cost
        expected = {}
        for n in PRICED_SCENARIOS:
            low = programme_cost(n)["low_assumptions"]
            high = programme_cost(n)["high_assumptions"]
            expected[n] = [
                float(n),
                float(round(low["capital_gbp_m"])),
                float(round(high["capital_gbp_m"])),
                float(round(low["total_20_years_undiscounted_gbp_m"])),
                float(round(high["total_20_years_undiscounted_gbp_m"])),
                low["total_20_years_per_inhabitant_gbp"],
                high["total_20_years_per_inhabitant_gbp"],
            ]
        for name, lang in (("docs/PLAN.en.md", "en"),
                           ("docs/PLAN.pt-BR.md", "pt")):
            rows = {}
            for line in read(name).splitlines():
                m = re.match(r"\| (20|31|54) \| \u00a3", line)
                if m:
                    rows[int(m.group(1))] = numbers_in(line, lang)
            self.assertEqual(rows, expected, name)

    def test_external_links_are_real_links(self):
        # Offline by design: this checks form, not liveness, and says
        # so. A description of a source is not a source.
        for name in ("README.md", "README.pt-BR.md"):
            text = read(name)
            hybrid = text.split("## ")[-3:]
            self.assertIn("https://", "".join(hybrid), name)
            self.assertNotIn("2023-2026;", text, name)
        for path in tracked_markdown():
            for url in re.findall(r"https?://[^\s)\]]+",
                                  path.read_text(encoding="utf-8")):
                self.assertNotIn("example.", url)
                self.assertNotIn("TODO", url)
                self.assertIn(".", url.split("/")[2], url)

    def test_quickstart_covers_windows_and_success(self):
        for name in ("README.md", "README.pt-BR.md"):
            text = read(name)
            self.assertIn("py -3", text, name)
            self.assertIn("3.12", text, name)
            self.assertIn("OK", text, name)

    def test_no_markdown_file_approaches_the_preview_limit(self):
        # The host only attempts formatted previews of files that are
        # small, generally under 2 MB, and complex files may time out
        # or fall back to plain text. Checked live on 2026-12-18: the
        # largest document here (docs/SIMULATION_RESULTS.md,
        # 1,591,017 bytes) and both plans still rendered in full,
        # last section included, with no truncation notice. This cap
        # keeps real headroom below that limit so growth fails the
        # suite here, with instructions, instead of failing a reader
        # on the rendered page. When it trips, split the document
        # into an index plus parts and update the tests that read it
        # whole; do not raise the cap to make the suite pass.
        cap = 1_800_000
        oversized = {
            str(path.relative_to(ROOT)): path.stat().st_size
            for path in tracked_markdown()
            if path.stat().st_size > cap
        }
        self.assertEqual(
            oversized, {},
            f"markdown over the {cap}-byte preview cap; split it "
            "into an index plus parts instead of raising the cap")

    def test_readme_test_count_is_the_real_count(self):
        # The 2026-12-17 audit found "315 tests" in the README while
        # the suite had grown past it. The claim now fails the suite
        # itself when it goes stale: update the READMEs in the same
        # change that adds or removes a test.
        loader = unittest.TestLoader()
        suite = loader.discover(str(ROOT / "tests"))
        real = suite.countTestCases()
        en = re.search(r"suite of (\d+) tests", read("README.md"))
        pt = re.search(r"su\u00edte de (\d+) testes", read("README.pt-BR.md"))
        self.assertIsNotNone(en, "README must state 'suite of N tests'")
        self.assertIsNotNone(pt, "README.pt-BR must state the test count")
        self.assertEqual(int(en.group(1)), real)
        self.assertEqual(int(pt.group(1)), real)
        for name in ("README.md", "README.pt-BR.md"):
            shown = re.findall(r"Ran (\d+) tests", read(name))
            self.assertEqual([int(n) for n in shown], [real], name)


if __name__ == "__main__":
    unittest.main()
