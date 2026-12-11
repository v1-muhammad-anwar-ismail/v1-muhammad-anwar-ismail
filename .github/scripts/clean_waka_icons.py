"""Replace default emojis inside the WakaTime README block with Lucide web icons."""

from pathlib import Path
import re

START_MARKER = "<!--START_SECTION:waka-->"
END_MARKER = "<!--END_SECTION:waka-->"
ICON_BASE = "https://api.iconify.design/lucide/{name}.svg?color=%238b949e"


def lucide_img(name: str, size: int = 16) -> str:
    """Return an inline monochrome Lucide SVG icon tag compatible with GitHub Markdown."""
    url = ICON_BASE.format(name=name)
    return f'<img src="{url}" width="{size}" height="{size}" align="absmiddle" alt="" />'


HEADING_REPLACEMENTS = (
    ("**\U0001f431 My GitHub Data**", f"{lucide_img('github')} **My GitHub Data**"),
    ("> \U0001f4e6 ", f"> {lucide_img('hard-drive', 15)} "),
    ("> \U0001f3c6 ", f"> {lucide_img('trophy', 15)} "),
    ("> \U0001f4bc ", f"> {lucide_img('briefcase', 15)} "),
    ("> \U0001f6ab ", f"> {lucide_img('circle-slash', 15)} "),
    ("> \U0001f4dc ", f"> {lucide_img('folder-git-2', 15)} "),
    ("> \U0001f511 ", f"> {lucide_img('lock', 15)} "),
    ("**I'm an Early \U0001f424**", f"{lucide_img('sunrise')} **I'm an Early Riser**"),
    ("**I'm a Night \U0001f989**", f"{lucide_img('moon')} **I'm a Night Owl**"),
    ("\U0001f4c5 **I'm Most Productive", f"{lucide_img('calendar')} **I'm Most Productive"),
    ("\U0001f4ca **This Week I Spent My Time On**", f"{lucide_img('bar-chart-2')} **This Week I Spent My Time On**"),
    ("\U0001f916 **AI Coding This Week**", f"{lucide_img('cpu')} **AI Coding This Week**"),
)

CODE_LABEL_REPLACEMENTS = (
    ("\U0001f4ac Programming Languages:", "Programming Languages:"),
    ("\U0001f525 Editors:", "Editors:"),
    ("\U0001f431\u200d\U0001f4bb Projects:", "Projects:"),
    ("\U0001f4bb Operating System:", "Operating System:"),
)

AI_CODE_EMOJIS = (
    "\u23f1 ",
    "\u270d\ufe0f ",
    "\u270d ",
    "\U0001f524 ",
    "\U0001f4b5 ",
    "\U0001f9e0 ",
    "\U0001f50e ",
    "\U0001f916 ",
    "\u2696\ufe0f ",
    "\u2696 ",
    "\U0001f9d1\u200d\U0001f4bb ",
    "\U0001f4dd ",
    "\U0001f4c4 ",
    "\U0001f4da ",
    "\U0001f3af ",
    "\U0001f501 ",
    "\U0001f50d ",
    "\U0001f680 ",
)


def clean_waka_section(section: str) -> str:
    """Transform generated WakaTime/GitHub metrics markdown cleanly and idempotently."""
    section = re.sub(
        r"!\[(Code Time|Profile Views)\]\(http://(img\.shields\.io/[^)?]+)\?style=flat\)",
        r"![\1](https://\2?style=flat-square)",
        section,
    )
    section = re.sub(
        r"(!\[Code Time\]\([^)]+\))\s*\n\s*\n\s*(!\[Profile Views\]\([^)]+\))",
        r"\1 \2",
        section,
    )

    for old, new in HEADING_REPLACEMENTS:
        section = section.replace(old, new)

    # Add monochrome icons to headings generated without emojis when not already present.
    section = re.sub(
        r"(?m)^\*\*I Mostly Code in ",
        f"{lucide_img('code-2')} **I Mostly Code in ",
        section,
    )
    section = re.sub(
        r"(?m)^\*\*Timeline\*\*$",
        f"{lucide_img('trending-up')} **Timeline**",
        section,
    )

    for old, new in CODE_LABEL_REPLACEMENTS:
        section = section.replace(old, new)

    # Preserve exact 25-character label width if any time-of-day line had custom spacing.
    section = re.sub(
        r"(?m)^(?:[\U0001f31e\U0001f306\U0001f303\U0001f319]\s+)?(Morning|Daytime|Evening|Night)(\s+)(\d+\s+commits)",
        lambda m: f"{m.group(1):<25}{m.group(3)}",
        section,
    )

    for emoji in AI_CODE_EMOJIS:
        section = section.replace(emoji, "")

    return section


def main() -> None:
    readme_path = Path("README.md")
    text = readme_path.read_text(encoding="utf-8")
    start_idx = text.find(START_MARKER)
    end_idx = text.find(END_MARKER)
    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        return

    body_start = start_idx + len(START_MARKER)
    updated_body = clean_waka_section(text[body_start:end_idx])
    new_text = text[:body_start] + updated_body + text[end_idx:]
    if new_text != text:
        readme_path.write_text(new_text, encoding="utf-8")


if __name__ == "__main__":
    main()
