"""Derive the Git attributes preset and Metrics inputs from models.json."""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build(models):
    if not isinstance(models, list) or not models:
        raise ValueError("models.json must contain a nonempty model list")
    names, colors, aliases, rules = {}, [], {}, {}
    token = re.compile(r"[A-Za-z0-9][A-Za-z0-9_+-]*")
    for model in models:
        name, color, languages = model["name"], model["color"], model["languages"]
        if not token.fullmatch(name) or name.lower() in names:
            raise ValueError(f"Invalid or duplicate model: {name}")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color) or not languages:
            raise ValueError(f"Invalid color or empty language mapping: {name}")
        names[name.lower()] = name
        colors.append(f"{name.lower()}:{color}")
        for language, extensions in languages.items():
            if not token.fullmatch(language) or language.lower() in aliases:
                raise ValueError(f"Invalid or duplicate Linguist language: {language}")
            aliases[language.lower()] = f"{language}:{name}"
            for extension in extensions:
                if not re.fullmatch(r"\.[A-Za-z0-9_-]+", extension) or extension.lower() in rules:
                    raise ValueError(f"Invalid or duplicate extension: {extension}")
                rules[extension.lower()] = f"*{extension} linguist-language={language}\n"
    return {
        "only": ",".join(names.values()),
        "aliases": ",".join(aliases.values()),
        "colors": ",".join(colors),
    }, "# Generated from genai/models.json; do not edit directly.\n" + "".join(rules.values())


if __name__ == "__main__":
    outputs, preset = build(json.loads((ROOT / "models.json").read_text(encoding="utf-8")))
    (ROOT / "prompt.gitattributes").write_text(preset, encoding="utf-8", newline="\n")
    if path := os.getenv("GITHUB_OUTPUT"):
        with open(path, "a", encoding="utf-8") as out:
            for key, value in outputs.items():
                print(f"{key}={value}", file=out)
