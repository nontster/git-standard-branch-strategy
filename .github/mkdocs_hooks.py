"""MkDocs hooks for GitHub-flavored documentation compatibility.

1. Registers a GitHub-compatible heading slugifier that preserves Thai vowels
   and tone marks (\u0E00-\u0E7F) so all Thai heading anchors match GitHub.com.
2. Converts GitHub-style alert blockquotes (> [!NOTE], > [!TIP], > [!IMPORTANT],
   > [!WARNING], > [!CAUTION]) into MkDocs Material admonitions without altering
   the source Markdown files on disk.
3. Normalizes GitHub source line-number links (#L123 / #L123-L145) and helper
   script links (scripts/check-links.py) for clean navigation on GitHub Pages.
"""

from __future__ import annotations

import re

_ALERT_MAP: dict[str, tuple[str, str]] = {
    "NOTE": ("note", "Note"),
    "TIP": ("tip", "Tip"),
    "IMPORTANT": ("info", "Important"),
    "WARNING": ("warning", "Warning"),
    "CAUTION": ("danger", "Caution"),
}

_FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})")
_ALERT_HEADER_RE = re.compile(
    r"^(\s*)>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$"
)
_LINE_ANCHOR_RE = re.compile(
    r"(\]\((?!https?://)[^)\s#]+\.md)#L\d+(?:-L\d+)?(\))"
)
_SCRIPT_LINK_RE = re.compile(r"\]\(scripts/check-links\.py\)")


def _github_slugify(value: str, separator: str = "-") -> str:
    """Match GitHub Flavored Markdown heading IDs including Thai combining marks."""
    h = value.strip().lower()
    h = re.sub(r"[^\w\- \u0E00-\u0E7F]", "", h)
    return h.replace(" ", separator)


def on_config(config):
    mdx_configs = config.setdefault("mdx_configs", {})
    toc_cfg = mdx_configs.setdefault("toc", {})
    toc_cfg["slugify"] = _github_slugify
    return config


def _convert_github_alerts(markdown: str) -> str:
    lines = markdown.splitlines()
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    i = 0

    while i < len(lines):
        line = lines[i]

        fence_match = _FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(2)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            out.append(line)
            i += 1
            continue

        if in_fence:
            out.append(line)
            i += 1
            continue

        header_match = _ALERT_HEADER_RE.match(line)
        if not header_match:
            out.append(line)
            i += 1
            continue

        indent, alert_key = header_match.group(1), header_match.group(2)
        admon_type, admon_title = _ALERT_MAP[alert_key]
        body_prefix_re = re.compile(rf"^{re.escape(indent)}>(?: ?)(.*)$")

        body_lines: list[str] = []
        i += 1
        while i < len(lines):
            body_match = body_prefix_re.match(lines[i])
            if not body_match:
                break
            body_lines.append(body_match.group(1))
            i += 1

        if out and out[-1].strip() != "":
            out.append("")
        out.append(f'{indent}!!! {admon_type} "{admon_title}"')
        for b in body_lines:
            out.append(f"{indent}    {b}" if b else "")

    return "\n".join(out) + ("\n" if markdown.endswith("\n") else "")


def on_page_markdown(markdown: str, page=None, config=None, **kwargs) -> str:
    markdown = _convert_github_alerts(markdown)
    markdown = _LINE_ANCHOR_RE.sub(r"\1\2", markdown)
    if page is not None and page.file.src_uri.startswith("external-assessment/"):
        repo_url = (config.get("repo_url") or "").rstrip("/") if config else ""
        if repo_url:
            markdown = _SCRIPT_LINK_RE.sub(
                f"]({repo_url}/blob/main/external-assessment/scripts/check-links.py)",
                markdown,
            )
    return markdown
