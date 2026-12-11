"""Regression checks for the local A9E and Greengrass document lookup.

Run from the repository root:
    python3 .agents/skills/a9e-greengrass-lookup/tests/test_lookup.py
"""

from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[2]
CLI = SKILL / "scripts/search_docs.py"
GLOSSARY = "docs/glossary.md"
A9E = "docs/a9e/"
AWS = "docs/aws/greengrass-v2/"
SOURCE = AWS + "source/"
PERSISTENCE = A9E + "os/persistence.md"
NETWORK = A9E + "os/network.md"
CONNECTIVITY = SOURCE + "pdf-0454-0498.md"
CROSS_QUERY = "A9E Greengrass ポート ネットワーク"


class LookupTests(unittest.TestCase):
    def cli(self, *args, script=CLI, status=0, env=None):
        completed = subprocess.run(
            [sys.executable, str(script), *map(str, args)],
            cwd=script.parent,
            capture_output=True,
            encoding="utf-8",
            env=env,
            timeout=15,
        )
        self.assertEqual(completed.returncode, status, completed.stdout + completed.stderr)
        self.assertLessEqual(len(completed.stdout), 4000)
        return json.loads(completed.stdout), len(completed.stdout)

    def search(self, query, scope):
        payload, size = self.cli("search", query, "--scope", scope)
        results = payload["results"]
        self.assertLessEqual(len(results), 5)
        self.assertEqual(len(results), len({(r["path"], r["start_line"]) for r in results}))
        for row in results:
            self.assertLessEqual(len(row["snippet"]), 240)
            self.assertTrue((ROOT / row["path"]).is_file())
            self.assertLessEqual(row["start_line"], row["hit_line"])
            self.assertLessEqual(row["hit_line"], row["end_line"])
            if row["path"] != GLOSSARY and scope != "all":
                self.assertTrue(row["path"].startswith(A9E if scope == "a9e" else AWS))
        return results, size

    def read(self, result):
        return self.cli(
            "read", result["path"], "--start-line", result["start_line"],
            "--end-line", result["end_line"],
        )

    def test_ranked_queries(self):
        cases = [
            ("persist_file", "a9e", PERSISTENCE, "persist_file", 3),
            ("swupdate_preserve_files", "a9e", PERSISTENCE, "swupdate_preserve_files", 3),
            ("GPP", "a9e", GLOSSARY, "汎用パーティション", 5),
            ("Wi-SUN", "a9e", A9E + "hardware/interfaces/communication.md", "Wi-SUN", 3),
            ("Nucleus Lite", "greengrass", SOURCE + "pdf-0025-0069.md", "Greengrass nucleus lite", 5),
            ("CloudTrail API コール", "greengrass", SOURCE + "pdf-1607-1650.md", "CloudTrail", 5),
            ("FIPS エンドポイント", "greengrass", SOURCE + "pdf-2198-2242.md", "FIPS エンドポイント", 5),
            ("SubscribeToCertificateUpdates", "greengrass", SOURCE + "pdf-1930-1945.md", "SubscribeToCertificateUpdates", 3),
            ("AWS IoT Device Tester", "greengrass", SOURCE + "pdf-2345-2389.md", "AWS IoT Device Tester", 5),
            ("RecipeFormatVersion", "greengrass", SOURCE + "pdf-1489-1533.md", "RecipeFormatVersion", 3),
        ]
        for query, scope, path, evidence, top in cases:
            with self.subTest(query=query):
                rows, search_size = self.search(query, scope)
                matches = [row for row in rows[:top] if row["path"] == path]
                self.assertTrue(matches, [(row["path"], row["heading"]) for row in rows])
                selected = matches[0]
                page, read_size = self.read(selected)
                self.assertIn(evidence, page["text"])
                print(f"{query}: {len(rows)} candidates, 1 excerpt, {search_size + read_size} chars")

    def test_cross_domain_question(self):
        rows, search_size = self.search(CROSS_QUERY, "all")
        self.assertEqual({row["path"] for row in rows[:2]}, {NETWORK, CONNECTIVITY})
        total = search_size
        for result in rows[:2]:
            row = dict(result, end_line=min(result["end_line"], result["hit_line"] + 12))
            page, size = self.read(row)
            total += size
            source = (ROOT / row["path"]).read_text(encoding="utf-8").splitlines(keepends=True)
            expected = "".join(source[row["start_line"] - 1 : row["end_line"]])
            self.assertFalse(page["truncated"])
            self.assertEqual(page["text"], expected)
            evidence = "ポートフォワーディング" if row["path"] == NETWORK else "ポート 443"
            self.assertIn(evidence, page["text"])
            print(f"  evidence: {row['path']}:{row['start_line']}-{row['end_line']}")
        self.assertLessEqual(total, 12000)
        print(f"ABOS and Greengrass: {len(rows)} candidates, 2 excerpts, {total} chars")

    def test_default_limit_determinism_and_no_results(self):
        first, size = self.cli("search", "ABOS Web")
        self.assertEqual(len(first["results"]), 5)
        self.assertEqual(self.cli("search", "ABOS Web"), (first, size))
        one, _ = self.cli("search", "ABOS Web", "--limit", 1)
        self.assertEqual(one["results"], first["results"][:1])
        rows, no_result_size = self.search("zz-no-such-lookup-test-042", "all")
        self.assertEqual(rows, [])
        print(f"No match: {len(rows)} candidates, 0 excerpts, {no_result_size} chars")

    def test_paginate_real_section(self):
        path = SOURCE + "pdf-0364-0408.md"
        result = {"path": path, "start_line": 1, "end_line": 150}
        first, first_size = self.read(result)
        self.assertTrue(first["truncated"])
        self.assertIsNotNone(first["next_line"])
        chunk, second_size = self.cli(
            "read", path, "--start-line", first["next_line"],
            "--start-column", first["next_column"], "--end-line", 150,
        )
        lines = (ROOT / path).read_text(encoding="utf-8").splitlines(keepends=True)
        original = "".join(lines[:150])
        combined = first["text"] + chunk["text"]
        self.assertEqual(combined, original[: len(combined)])
        print(f"Long section: 0 candidates, 2 excerpts, {first_size + second_size} chars")

    def test_long_line_and_fenced_heading(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            script = root / CLI.relative_to(ROOT)
            script.parent.mkdir(parents=True)
            shutil.copyfile(CLI, script)
            doc = root / (A9E + "fixture.md")
            doc.parent.mkdir(parents=True)
            # JSON escapes increase the serialized size relative to the source text.
            original = "# Actual heading\n\n~~~sh\n# fenced-heading-test\n" + ('字"\\' * 2300) + "\n~~~\n"
            doc.write_text(original, encoding="utf-8")
            (root / GLOSSARY).write_text("# Glossary\n", encoding="utf-8")
            hits, _ = self.cli("search", "fenced-heading-test", "--scope", "a9e", script=script)
            self.assertEqual(len(hits["results"]), 1)
            self.assertEqual(hits["results"][0]["heading"], "Actual heading")
            line, column, text = 1, 1, ""
            for _ in range(10):
                page, _ = self.cli(
                    "read", str(doc.relative_to(root)), "--start-line", line,
                    "--start-column", column, "--end-line", 6, script=script,
                )
                text += page["text"]
                if not page["truncated"]:
                    break
                line, column = page["next_line"], page["next_column"]
            self.assertEqual(text, original)
            self.assertIsNone(page["next_line"])

            alias = doc.with_name("alias.md")
            alias.symlink_to(root / GLOSSARY)
            self.cli(
                "read", str(alias.relative_to(root)), "--start-line", 1, "--end-line", 1,
                script=script, status=2,
            )

    def test_input_errors(self):
        cases = [
            ("search", "ABOS", "--limit", 6),
            ("read", "README.md", "--start-line", 1, "--end-line", 2),
            ("read", A9E + "../../README.md", "--start-line", 1, "--end-line", 2),
            ("read", PERSISTENCE, "--start-line", 3, "--end-line", 2),
        ]
        for args in cases:
            with self.subTest(args=args):
                self.assertIn("error", self.cli(*args, status=2)[0])

    def test_search_without_external_commands(self):
        args = ("search", CROSS_QUERY, "--scope", "all", "--limit", 5)
        normal, _ = self.cli(*args)
        without_path, _ = self.cli(*args, env={"PATH": ""})
        self.assertEqual(without_path, normal)
        self.assertEqual(
            {row["path"] for row in without_path["results"][:2]},
            {NETWORK, CONNECTIVITY},
        )

    def test_greengrass_scope_uses_source_pages(self):
        for term in ("A9E-Pilot", "OpenRC", "swupdate_preserve_files"):
            with self.subTest(term=term):
                rows, _ = self.search(term, "greengrass")
                self.assertEqual(rows, [])

    def test_archive_preserves_numbered_pages_and_transcript(self):
        pages = []
        transcript = re.compile(
            r"<!-- pdf-text-sha256: ([a-f0-9]{64}) -->\n(`{3,})text\n(.*?)\n\2\n",
            re.S,
        )
        for path in sorted((ROOT / SOURCE).glob("pdf-*.md")):
            text = path.read_text(encoding="utf-8")
            page_numbers = [int(number) for number in re.findall(r"^## PDF (\d+)$", text, re.M)]
            recorded = transcript.findall(text)
            self.assertEqual(len(page_numbers), len(recorded), path)
            pages.extend(page_numbers)
            for digest, _, body in recorded:
                self.assertEqual(sha256(body.encode("utf-8")).hexdigest(), digest, path)
        self.assertEqual(pages, list(range(1, 2670)))

    def test_bundled_docs_take_precedence_over_target_docs(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            bundle = root / SKILL.relative_to(ROOT)
            script = bundle / "scripts/search_docs.py"
            script.parent.mkdir(parents=True)
            shutil.copyfile(CLI, script)
            target_doc = root / PERSISTENCE
            target_doc.parent.mkdir(parents=True)
            target_doc.write_text("# Host-only content\n", encoding="utf-8")
            bundled_doc = bundle / "knowledge" / PERSISTENCE
            bundled_doc.parent.mkdir(parents=True)
            bundled_doc.write_text("# Bundled result\n\nThis is the bundled manual.\n", encoding="utf-8")
            (bundle / "knowledge" / GLOSSARY).write_text("# Glossary\n", encoding="utf-8")

            host_hits, _ = self.cli("search", "Host-only content", "--scope", "a9e", script=script)
            self.assertEqual(host_hits["results"], [])
            hits, _ = self.cli("search", "Bundled result", "--scope", "a9e", script=script)
            expected_path = bundled_doc.relative_to(root).as_posix()
            self.assertEqual([hit["path"] for hit in hits["results"]], [expected_path])
            page, _ = self.cli("read", expected_path, "--start-line", 1, "--end-line", 3, script=script)
            self.assertEqual(page["text"], bundled_doc.read_text(encoding="utf-8"))
            self.cli("read", PERSISTENCE, "--start-line", 1, "--end-line", 1, script=script, status=2)

    def test_skill_metadata_and_local_links(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(body.startswith("---\nname: a9e-greengrass-lookup\ndescription: "))
        self.assertIn("\n---\n", body)
        for link in re.findall(r"\]\(([^()\s]+)\)", body):
            self.assertTrue((SKILL / link).is_file(), link)


if __name__ == "__main__":
    unittest.main(verbosity=2)
