"""Search the A9E and Greengrass knowledge base without loading it into the agent."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path, PurePosixPath
import re
import sys
import unicodedata


SKILL_ROOT = Path(__file__).resolve().parents[1]
ROOT = SKILL_ROOT.parents[2]
BUNDLED_KNOWLEDGE = SKILL_ROOT / "knowledge"
KNOWLEDGE_ROOT = BUNDLED_KNOWLEDGE if BUNDLED_KNOWLEDGE.is_dir() else ROOT
A9E = "docs/a9e"
GREENGRASS = "docs/aws/greengrass-v2"
GREENGRASS_SOURCE = GREENGRASS + "/source"
GLOSSARY = "docs/glossary.md"
SCOPES = {"a9e": (A9E,), "greengrass": (GREENGRASS,), "all": (A9E, GREENGRASS)}
MAX_RESULTS = 5
MAX_SNIPPET = 240
MAX_OUTPUT = 4000

HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
DEVICE_QUERY = re.compile(r"(?<![a-z0-9_])(?:a9e|abos)(?![a-z0-9_])")
CLOUD_QUERY = re.compile(r"(?<![a-z0-9_])(?:greengrass|nucleus)(?![a-z0-9_])")
QUERY_PART = re.compile(
    r"[a-z0-9_]+(?:[./-][a-z0-9_]+)*|[一-龯々]+|[ァ-ヺー]+|[ぁ-ゖ]+"
)
DOMAIN_WORDS = {"a9e", "abos", "aws", "iot", "greengrass"}


@dataclass(frozen=True)
class Section:
    heading: str
    start: int
    end: int


@dataclass(frozen=True)
class Match:
    path: str
    section: Section
    score: tuple
    hit_line: int
    snippet: str

    def as_result(self):
        return {
            "path": (KNOWLEDGE_ROOT / self.path).relative_to(ROOT).as_posix(),
            "heading": compact(self.section.heading, 160),
            "start_line": self.section.start,
            "end_line": self.section.end,
            "hit_line": self.hit_line,
            "snippet": self.snippet,
        }


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def compact(text, limit):
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1] + "…"


def encode(payload):
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"


def document_path(name):
    relative = PurePosixPath(name)
    if relative.is_absolute() or ".." in relative.parts or relative.suffix != ".md":
        raise ValueError("expected a repository-relative Markdown path")
    if relative.as_posix() != GLOSSARY and not any(
        relative.is_relative_to(directory) for directory in SCOPES["all"]
    ):
        raise ValueError("path is outside the searchable documentation")
    path = KNOWLEDGE_ROOT / relative
    if path.resolve() != path or not path.is_file():
        raise ValueError("document does not exist or is a symlink")
    return path


def markdown_sections(lines):
    headings = []
    open_fence = None
    for number, line in enumerate(lines, 1):
        fence = FENCE.match(line)
        if fence:
            run, info = fence.groups()
            if open_fence is None:
                open_fence = run
                continue
            if run[0] == open_fence[0] and len(run) >= len(open_fence) and not info.strip():
                open_fence = None
            continue
        if open_fence:
            continue
        heading = HEADING.match(line)
        if heading:
            title = re.sub(r"[ \t]+#+$", "", heading[1])
            headings.append((number, title))
    if not headings or headings[0][0] > 1:
        headings.insert(0, (1, "（見出しなし）"))
    ends = [number - 1 for number, _ in headings[1:]] + [len(lines)]
    return [Section(title, start, end) for (start, title), end in zip(headings, ends)]


def query_patterns(query):
    parts = list(dict.fromkeys(QUERY_PART.findall(query)))
    tokens = [part for part in parts if len(part) > 1 or part.isascii()]
    topic_tokens = [token for token in tokens if token not in DOMAIN_WORDS]
    return [match_pattern(part) for part in (topic_tokens or tokens)[:16]]


def match_pattern(value):
    if value.isascii() and re.fullmatch(r"[a-z0-9_./ -]+", value):
        return re.compile(r"(?<![a-z0-9_])" + re.escape(value) + r"(?![a-z0-9_])")
    return re.compile(re.escape(value))


def find_documents(scope):
    source_available = (KNOWLEDGE_ROOT / GREENGRASS_SOURCE).is_dir()
    documents = {GLOSSARY} if scope != "greengrass" or not source_available else set()
    for area in SCOPES[scope]:
        directory = GREENGRASS_SOURCE if area == GREENGRASS and source_available else area
        for path in (KNOWLEDGE_ROOT / directory).rglob("*.md"):
            relative = path.relative_to(KNOWLEDGE_ROOT)
            if path.is_file() and not path.is_symlink() and not any(
                part.startswith(".") for part in relative.parts
            ):
                if directory == GREENGRASS_SOURCE and not re.fullmatch(r"pdf-\d{4}-\d{4}\.md", path.name):
                    continue
                documents.add(relative.as_posix())
    return sorted(documents)


def snippet_for(line, exact, terms):
    line = " ".join(line.split())
    if len(line) <= MAX_SNIPPET:
        return line
    # Normalize prefixes for matching, but take the excerpt from the original text.
    normalized = normalize(line)
    match = exact.search(normalized)
    if match is None:
        match = next((hit for term in terms if (hit := term.search(normalized))), None)
    start = max(0, match.start() - 50) if match else 0
    prefix = "…" if start else ""
    return prefix + compact(line[start:], MAX_SNIPPET - len(prefix))


def document_matches(path, scope, exact, terms):
    with document_path(path).open(encoding="utf-8") as document:
        lines = document.readlines()
    if not lines:
        return
    sections = markdown_sections(lines)
    filename = normalize(PurePosixPath(path).stem.replace("-", " "))
    title = normalize(sections[0].heading)
    is_source = path.startswith(GREENGRASS_SOURCE + "/")
    navigation = PurePosixPath(path).name in {
        "README.md", "guide-index.md", "manual-index.md", "pdf-0001-0024.md",
    }
    stem_exact = exact.search(filename) is not None
    title_terms = {i for i, term in enumerate(terms) if term.search(title)}
    for section in sections:
        if path == GLOSSARY and scope != "all":
            expected = "armadillo a9e" if scope == "a9e" else "aws iot greengrass v2"
            if normalize(section.heading) != expected:
                continue

        heading = normalize(section.heading)
        heading_exact = exact.search(heading) is not None
        heading_terms = {i for i, term in enumerate(terms) if term.search(heading)}
        all_terms = heading_terms.copy()
        best_line = section.start
        best_score = (heading_exact, len(heading_terms), 0)
        source_bookmarks = is_source
        for number in range(section.start + 1, section.end + 1):
            line = lines[number - 1]
            if is_source and line.startswith("<details>"):
                break
            if line.startswith("<!-- pdf-text-sha256:"):
                source_bookmarks = False
            text = normalize(line)
            if is_source and text.endswith("デベロッパーガイド、バージョン 2"):
                continue
            line_exact = exact.search(text) is not None
            line_terms = {i for i, term in enumerate(terms) if term.search(text)}
            all_terms.update(line_terms)
            is_bookmark = source_bookmarks and line.startswith("- ")
            if is_bookmark:
                heading_exact = heading_exact or line_exact
                heading_terms.update(line_terms)
            source_label = is_source and line_exact and exact.fullmatch(text) is not None
            line_score = (line_exact, len(line_terms), 2 if source_label else int(is_bookmark))
            if line_score > best_score:
                best_line, best_score = number, line_score

        direct_path = stem_exact and section == sections[0]
        if not (best_score[0] or all_terms or direct_path):
            continue

        # Heading and filename matches outrank incidental mentions in the body.
        exact_rank = 3 if heading_exact or direct_path or best_score[2] == 2 else 2 if best_score[0] else 0
        score = (
            exact_rank - (1 if navigation else 0),
            len(heading_terms | title_terms),
            len(all_terms | title_terms),
            len(heading_terms),
            best_score[1],
        )
        if path == GLOSSARY and lines[best_line - 1].lstrip().startswith("|"):
            section = Section(section.heading, best_line, best_line)
        yield Match(
            path, section, score, best_line, snippet_for(lines[best_line - 1], exact, terms)
        )


def search_docs(query, scope, limit):
    query = normalize(query)
    if not query or len(query) > 300:
        raise ValueError("query must contain between 1 and 300 characters")
    if not 1 <= limit <= MAX_RESULTS:
        raise ValueError(f"limit must be between 1 and {MAX_RESULTS}")
    exact = match_pattern(query)
    terms = query_patterns(query)
    matches = [
        match
        for path in find_documents(scope)
        for match in document_matches(path, scope, exact, terms)
    ]
    matches.sort(
        key=lambda match: (tuple(-part for part in match.score), match.path, match.section.start)
    )

    # Offer one candidate per document before filling spare slots with additional sections.
    primary, secondary, seen = [], [], set()
    for match in matches:
        (secondary if match.path in seen else primary).append(match)
        seen.add(match.path)
    candidates = primary + secondary
    if scope == "all" and limit >= 2 and DEVICE_QUERY.search(query) and CLOUD_QUERY.search(query):
        # An explicit cross-domain question needs evidence from both document sets.
        lead = [
            next((match for match in primary if match.path.startswith(directory + "/")), None)
            for directory in SCOPES["all"]
        ]
        cross_domain = [match for match in candidates if match in lead]
        candidates = cross_domain + [match for match in candidates if match not in cross_domain]

    results = []
    for match in candidates[:limit]:
        result = match.as_result()
        if len(encode({"results": [*results, result]})) > MAX_OUTPUT:
            break
        results.append(result)
    return {"results": results}


def position(text, offset, start_line, start_column):
    """Map a character offset to a one-based line and column in the document."""
    prefix = text[:offset]
    newlines = prefix.count("\n")
    column = offset - prefix.rfind("\n") if newlines else start_column + offset
    return start_line + newlines, column


def read_doc(name, start_line, end_line, start_column):
    try:
        relative_to_knowledge = PurePosixPath(name).relative_to(KNOWLEDGE_ROOT.relative_to(ROOT))
    except ValueError:
        raise ValueError("expected a repository-relative path in the searchable documentation") from None
    path = document_path(relative_to_knowledge.as_posix())
    with path.open(encoding="utf-8") as document:
        lines = document.readlines()
    if not 1 <= start_line <= end_line <= len(lines):
        raise ValueError(f"line range must be within 1–{len(lines)}")
    if not 1 <= start_column <= len(lines[start_line - 1]):
        raise ValueError("start column is outside the first requested line")

    text = "".join(lines[start_line - 1 : end_line])[start_column - 1 :]
    relative = path.relative_to(ROOT).as_posix()

    def page(length):
        last_line, _ = position(text, length - 1, start_line, start_column)
        truncated = length < len(text)
        next_line, next_column = position(text, length, start_line, start_column)
        return {
            "path": relative,
            "start_line": start_line,
            "start_column": start_column,
            "end_line": last_line,
            "text": text[:length],
            "truncated": truncated,
            "next_line": next_line if truncated else None,
            "next_column": next_column if truncated else None,
        }

    # Measure encoded JSON, including escape characters and the trailing newline.
    low, high = 1, min(len(text), MAX_OUTPUT)
    while low <= high:
        middle = (low + high) // 2
        if len(encode(page(middle))) <= MAX_OUTPUT:
            low = middle + 1
        else:
            high = middle - 1
    if not high:
        raise ValueError("document path is too long for the output budget")
    return page(high)


class ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def parse_args(argv):
    parser = ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("search", help="rank relevant Markdown sections")
    search.add_argument("query")
    search.add_argument("--scope", choices=SCOPES, default="all")
    search.add_argument("--limit", type=int, default=MAX_RESULTS, help="number of results (1–5)")
    read = commands.add_parser("read", help="read a bounded range of document lines")
    read.add_argument("path", help="repository-relative Markdown path")
    read.add_argument("--start-line", type=int, required=True, help="one-based first line")
    read.add_argument("--end-line", type=int, required=True, help="inclusive last line")
    read.add_argument("--start-column", type=int, default=1, help="use next_column to continue a page")
    return parser.parse_args(argv)


def main(argv=None):
    try:
        args = parse_args(argv)
        if args.command == "search":
            result = search_docs(args.query, args.scope, args.limit)
        else:
            result = read_doc(args.path, args.start_line, args.end_line, args.start_column)
    except (OSError, ValueError) as error:
        sys.stdout.write(encode({"error": compact(str(error), 300)}))
        return 2
    sys.stdout.write(encode(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
