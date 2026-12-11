"""Build an installable ZIP from a committed A9E knowledge base snapshot."""

import argparse
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile


SKILL = "a9e-greengrass-lookup"
SKILL_PATH = f".agents/skills/{SKILL}"
ROOT = Path(__file__).resolve().parents[4]

SKILL_FILES = {
    f"{SKILL_PATH}/SKILL.md": "SKILL.md",
    f"{SKILL_PATH}/scripts/search_docs.py": "scripts/search_docs.py",
}
KNOWLEDGE_FILES = (
    "README.md",
    "armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf",
    "greengrass-v2-developer-guide.pdf",
)


def write_bundle(snapshot, revision, output):
    required = {*SKILL_FILES, *KNOWLEDGE_FILES, "docs/glossary.md"}
    included = set()
    with tarfile.open(fileobj=snapshot, mode="r:") as files, zipfile.ZipFile(
        output, mode="w", compression=zipfile.ZIP_DEFLATED
    ) as bundle:
        for member in files:
            if member.isdir():
                continue
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts or not member.isfile():
                raise ValueError(f"Unsupported archive entry: {member.name}")
            name = path.as_posix()
            destination = SKILL_FILES.get(name, f"knowledge/{name}")
            included.add(name)
            with files.extractfile(member) as source, bundle.open(f"{SKILL}/{destination}", "w") as entry:
                if destination == "SKILL.md":
                    content = source.read().decode("utf-8")
                    entry.write(content.replace("](../../../docs/", "](knowledge/docs/").encode("utf-8"))
                else:
                    shutil.copyfileobj(source, entry)

        if missing := required - included:
            raise ValueError(f"Required files missing from the snapshot: {', '.join(sorted(missing))}")
        bundle.writestr(f"{SKILL}/knowledge/SOURCE_COMMIT", revision + "\n")


def build_bundle(output):
    revision = subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD^{commit}"], cwd=ROOT, encoding="utf-8"
    ).strip()
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryFile() as snapshot:
        subprocess.run(
            ["git", "archive", "--format=tar", revision, "--", *SKILL_FILES, *KNOWLEDGE_FILES, "docs/"],
            cwd=ROOT,
            stdout=snapshot,
            check=True,
        )
        snapshot.seek(0)
        with tempfile.NamedTemporaryFile(dir=output.parent, suffix=".zip", delete=False) as temporary:
            archive = Path(temporary.name)
        try:
            write_bundle(snapshot, revision, archive)
            archive.replace(output)
        finally:
            archive.unlink(missing_ok=True)
    return revision


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="ZIP file to create")
    args = parser.parse_args()
    try:
        revision = build_bundle(args.output)
    except (OSError, ValueError, subprocess.CalledProcessError, tarfile.TarError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.output.resolve()} ({revision})")


if __name__ == "__main__":
    main()
