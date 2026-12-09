"""Sync the managed prompt block without touching project-specific attributes."""
import argparse
import re
from pathlib import Path

START = "# BEGIN shared GenAI prompt attributes"
END = "# END shared GenAI prompt attributes"


def sync(original, preset):
    if not re.fullmatch(
        r"#[^\r\n]+\n(?:\*\.[A-Za-z0-9_-]+ linguist-language=[A-Za-z0-9_+-]+\n)+",
        preset,
    ):
        raise ValueError("Invalid shared attributes preset")
    pattern = re.compile(r"^" + START + r"\n.*?^" + END + r"(?=\n|$)", re.M | re.S)
    block = START + "\n" + preset + END
    if START in original or END in original:
        if original.count(START) != 1 or original.count(END) != 1 or not pattern.search(original):
            raise ValueError("Malformed or duplicated managed block")
        return pattern.sub(lambda _: block, original, count=1)
    return original + ("" if not original or original.endswith("\n\n") else "\n" if original.endswith("\n") else "\n\n") + block + "\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--preset", type=Path, default=Path(__file__).with_name("prompt.gitattributes"))
    cli.add_argument("--target", type=Path, default=Path(".gitattributes"))
    args = cli.parse_args()
    original = args.target.read_bytes().decode("utf-8") if args.target.exists() else ""
    eol = "\r\n" if "\r\n" in original else "\n"
    updated = sync(original.replace("\r\n", "\n"), args.preset.read_text(encoding="utf-8"))
    result = updated.replace("\n", eol)
    if result != original:
        args.target.write_bytes(result.encode("utf-8"))
