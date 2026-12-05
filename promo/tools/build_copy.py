#!/usr/bin/env python3
"""Build FnQL's paste-ready promo copy from readable sources.

    python promo/tools/build_copy.py           # build every channel
    python promo/tools/build_copy.py --check   # build in memory; fail if out/ is stale

Sources live in promo/<channel>/src/ and are written, filled and checked, to
promo/<channel>/out/. Never edit out/ by hand.

Placeholders are {{dotted.keys}} into promo/release.json, for example
{{release.version}}, {{release.packages.windows.sha256}} or {{links.repo}}.
{{whats_new}} expands to the release's what's-new list in the source's own
syntax. A value that still says TODO is reported, not refused, so drafts
build before the maintainer fills it.

What each kind of source becomes:

  name.src.html     ModDB rich text. Flattened to ONE line: ModDB's editor
                    turns each line break between tags into an empty
                    paragraph and splits lists apart. The build refuses tags
                    outside the set ModDB renders, unbalanced tags, empty
                    paragraphs, and a "#" before a letter in visible text
                    (ModDB links #word to a tag page). Comments are dropped;
                    "<!-- image: path | caption -->" comments are listed in
                    name.images.txt so the poster knows which gallery image
                    to embed where.
  *summary*.txt     A plain-text summary field: one paragraph, at most 250
                    characters, which is where ModDB cuts listings off.
  *.txt             Plain text, filled.
  name.md           Markdown. In reddit/ the first line is the title, then a
                    line "---", then the body; a name-richtext.html page is
                    also written with buttons that copy the title as text and
                    the body as formatted HTML for Reddit's Rich Text editor.
  *.discord.md      A Discord message: at most 2,000 characters (4,000 when
                    the name contains "nitro").
  *.thread.txt      A social thread: posts separated by a line "---". Lines
                    starting with "@" (such as "@image" or "@alt") are notes
                    for the poster and do not count. Each post must fit 280
                    characters with links counted as 23, as X counts them, and
                    300 characters with links in full, as Bluesky counts them.
  *.bbcode          Steam BBCode: tags must balance and the text may hold no
                    emoji, which Steam's forums may not display.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

PROMO = Path(__file__).resolve().parents[1]
RELEASE_JSON = PROMO / "release.json"
CHANNELS = ("moddb", "steam", "reddit", "social", "press")

MODDB_TAGS = {"h2", "h3", "p", "ul", "ol", "li", "strong", "em", "a", "br", "iframe"}
BLOCK_TAGS = {"h2", "h3", "p", "ul", "ol", "li", "iframe"}
VOID_TAGS = {"br"}
SUMMARY_LIMIT = 250
URL_RE = re.compile(r"https?://\S+")
PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Za-z0-9_.]+)\s*\}\}")
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")
BBCODE_PAIRED = {
    "b", "i", "u", "strike", "spoiler", "noparse", "url", "h1", "h2", "h3",
    "quote", "code", "list", "olist", "table", "tr", "th", "td", "img",
}


class BuildError(Exception):
    pass


# --------------------------------------------------------------------------
# Placeholders


def lookup(data: dict, dotted: str):
    node = data
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            raise KeyError(dotted)
        node = node[part]
    if isinstance(node, (dict, list)):
        raise KeyError(dotted)
    return str(node)


def render_whats_new(items: list[str], kind: str) -> str:
    def code(text: str, fmt: str) -> str:
        if fmt == "html":
            return re.sub(r"`([^`]+)`", r"<strong>\1</strong>", html.escape(text, quote=False))
        if fmt == "bbcode":
            return re.sub(r"`([^`]+)`", r"[b]\1[/b]", text)
        if fmt == "text":
            return text.replace("`", "")
        return text

    if kind == "html":
        return "<ul>" + "".join(f"<li>{code(i, 'html')}</li>" for i in items) + "</ul>"
    if kind == "bbcode":
        return "[list]\n" + "\n".join(f"[*]{code(i, 'bbcode')}" for i in items) + "\n[/list]"
    if kind == "text":
        return "\n".join(f"- {code(i, 'text')}" for i in items)
    return "\n".join(f"- {i}" for i in items)


def fill(text: str, data: dict, kind: str, source: Path, todos: list[str]) -> str:
    def sub(match: re.Match) -> str:
        key = match.group(1)
        if key == "whats_new":
            return render_whats_new(data.get("whats_new", []), kind)
        try:
            value = lookup(data, key)
        except KeyError:
            raise BuildError(f"{rel(source)}: unknown placeholder {{{{{key}}}}}") from None
        if "TODO" in value:
            todos.append(f"{rel(source)}: {{{{{key}}}}} is still '{value}'")
        if kind == "html":
            value = html.escape(value, quote=True)
        return value

    return PLACEHOLDER_RE.sub(sub, text)


# --------------------------------------------------------------------------
# ModDB HTML


class _Flattener(HTMLParser):
    """Re-emits HTML with whitespace collapsed, tracking what ModDB needs."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.out: list[str] = []
        self.stack: list[str] = []
        self.errors: list[str] = []
        self.images: list[tuple[str, str]] = []
        self.last_heading = "(top)"
        self._heading_text: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        if tag not in MODDB_TAGS:
            self.errors.append(f"tag <{tag}> is not one ModDB renders")
        attr_text = "".join(
            f' {k}="{html.escape(v or "", quote=True)}"' for k, v in attrs
        )
        self.out.append(f"<{tag}{attr_text}>")
        if tag in VOID_TAGS:
            return
        self.stack.append(tag)
        if tag in ("h2", "h3"):
            self._heading_text = []

    def handle_startendtag(self, tag, attrs):
        if tag not in VOID_TAGS:
            self.errors.append(f"<{tag}/> must not be self-closing")
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"</{tag}> does not close <{self.stack[-1] if self.stack else 'nothing'}>")
        else:
            self.stack.pop()
        if tag in ("h2", "h3") and self._heading_text is not None:
            self.last_heading = re.sub(r"\s+", " ", "".join(self._heading_text)).strip()
            self._heading_text = None
        self.out.append(f"</{tag}>")

    def handle_data(self, data):
        text = re.sub(r"\s+", " ", data)
        if self._heading_text is not None:
            self._heading_text.append(text)
        self.out.append(text)

    def handle_entityref(self, name):
        self.handle_data(f"&{name};")

    def handle_charref(self, name):
        self.handle_data(f"&#{name};")

    def handle_comment(self, data):
        match = re.match(r"\s*image:\s*(.+?)\s*(?:\|\s*(.*?))?\s*$", data, re.S)
        if match:
            self.images.append((self.last_heading, f"{match.group(1)}" + (f" | {match.group(2)}" if match.group(2) else "")))


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in BLOCK_TAGS or tag == "br":
            self.parts.append(" ")

    def handle_data(self, data):
        self.parts.append(data)

    @classmethod
    def of(cls, markup: str) -> str:
        parser = cls()
        parser.feed(markup)
        parser.close()
        return re.sub(r"\s+", " ", "".join(parser.parts)).strip()


def flatten_moddb(markup: str, source: Path) -> tuple[str, list[tuple[str, str]]]:
    parser = _Flattener()
    parser.feed(markup)
    parser.close()
    if parser.stack:
        parser.errors.append(f"unclosed <{'>, <'.join(parser.stack)}>")
    flat = "".join(parser.out)
    block = "|".join(sorted(BLOCK_TAGS))
    flat = re.sub(rf"\s*(</?(?:{block})\b[^>]*>)\s*", r"\1", flat).strip()
    if re.search(r"<p>\s*(?:<br>)?\s*</p>", flat):
        parser.errors.append("empty paragraph")
    visible_source = _Text.of(re.sub(r"<!--.*?-->", "", markup, flags=re.S))
    visible_out = _Text.of(flat)
    if visible_source != visible_out:
        parser.errors.append("flattening changed the visible text")
    for match in re.finditer(r"#[A-Za-z]", visible_out):
        start = max(0, match.start() - 30)
        parser.errors.append(f"'#word' becomes a ModDB tag link: ...{visible_out[start:match.end() + 20]}...")
    if parser.errors:
        raise BuildError(f"{rel(source)}: " + "; ".join(dict.fromkeys(parser.errors)))
    return flat, parser.images


# --------------------------------------------------------------------------
# Other checks


def check_summary(text: str, source: Path) -> None:
    body = text.strip()
    if "\n" in body:
        raise BuildError(f"{rel(source)}: a summary must be one paragraph on one line")
    if len(body) > SUMMARY_LIMIT:
        raise BuildError(f"{rel(source)}: summary is {len(body)} characters; ModDB cuts at {SUMMARY_LIMIT}")


def x_length(text: str) -> int:
    return len(URL_RE.sub("x" * 23, text))


def build_thread(text: str, source: Path) -> str:
    posts = [p.strip("\n") for p in re.split(r"(?m)^---\s*$", text) if p.strip()]
    out = []
    for n, post in enumerate(posts, 1):
        lines = post.splitlines()
        notes = [line[1:].strip() for line in lines if line.startswith("@")]
        body = "\n".join(line for line in lines if not line.startswith("@")).strip()
        if x_length(body) > 280:
            raise BuildError(f"{rel(source)}: post {n} is {x_length(body)} characters as X counts them (limit 280)")
        if len(body) > 300:
            raise BuildError(f"{rel(source)}: post {n} is {len(body)} characters as Bluesky counts them (limit 300)")
        header = f"===== {n}/{len(posts)} · {x_length(body)} chars"
        out.append("\n".join([header, *(f"[{note}]" for note in notes), "", body]))
    return "\n\n".join(out) + "\n"


def check_discord(text: str, source: Path) -> None:
    limit = 4000 if "nitro" in source.name else 2000
    if len(text.strip()) > limit:
        raise BuildError(f"{rel(source)}: {len(text.strip())} characters; Discord allows {limit}")


def check_bbcode(text: str, source: Path) -> None:
    stack: list[str] = []
    for match in re.finditer(r"\[(/?)([a-z0-9*]+)(?:=[^\]]*)?\]", text):
        closing, tag = match.group(1), match.group(2)
        if tag == "*" or tag not in BBCODE_PAIRED and tag != "hr":
            continue
        if tag == "hr":
            continue
        if not closing:
            stack.append(tag)
        elif not stack or stack.pop() != tag:
            raise BuildError(f"{rel(source)}: [/{tag}] does not close the open tag")
    if stack:
        raise BuildError(f"{rel(source)}: unclosed [{'], ['.join(stack)}]")
    if EMOJI_RE.search(text):
        raise BuildError(f"{rel(source)}: emoji may not display on Steam's forums")


def split_reddit(text: str, source: Path) -> tuple[str, str]:
    title, sep, body = text.partition("\n---\n")
    if not sep:
        raise BuildError(f"{rel(source)}: a Reddit post needs its title, a line '---', then the body")
    title = title.strip()
    if len(title) > 300:
        raise BuildError(f"{rel(source)}: title is {len(title)} characters; Reddit allows 300")
    return title, body.strip()


RICHTEXT_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title_attr}</title>
<style>
body {{ font: 15px/1.55 system-ui, sans-serif; max-width: 760px; margin: 32px auto; padding: 0 20px; color: #1a1a1b; }}
.bar {{ position: sticky; top: 0; background: #fff; padding: 10px 0; border-bottom: 1px solid #ddd; display: flex; gap: 8px; align-items: center; }}
button {{ font: inherit; padding: 6px 14px; border-radius: 16px; border: 1px solid #d0141b; background: #d0141b; color: #fff; cursor: pointer; }}
button.alt {{ background: #fff; color: #d0141b; }}
#status {{ color: #555; font-size: 13px; }}
h1.title {{ font-size: 20px; }}
code {{ background: #f2f2f2; padding: 0 3px; border-radius: 3px; }}
blockquote {{ border-left: 3px solid #ccc; margin-left: 0; padding-left: 12px; color: #444; }}
</style>
</head>
<body>
<div class="bar">
<button class="alt" data-copy="title">Copy title</button>
<button data-copy="body">Copy body (rich text)</button>
<span id="status">Paste the body into Reddit's Rich Text editor, not Markdown mode.</span>
</div>
<h1 class="title" id="title">{title}</h1>
<div id="body">
{body}
</div>
<script>
for (const button of document.querySelectorAll("button[data-copy]")) {{
  button.addEventListener("click", async () => {{
    const status = document.getElementById("status");
    const node = document.getElementById(button.dataset.copy);
    try {{
      if (button.dataset.copy === "title") {{
        await navigator.clipboard.writeText(node.textContent);
      }} else {{
        await navigator.clipboard.write([new ClipboardItem({{
          "text/html": new Blob([node.innerHTML], {{ type: "text/html" }}),
          "text/plain": new Blob([node.innerText], {{ type: "text/plain" }}),
        }})]);
      }}
      status.textContent = "Copied the " + button.dataset.copy + ".";
    }} catch (err) {{
      const range = document.createRange();
      range.selectNodeContents(node);
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      status.textContent = "Selected the " + button.dataset.copy + ": press Ctrl+C.";
    }}
  }});
}}
</script>
</body>
</html>
"""


def richtext_page(title: str, body_md: str) -> str:
    try:
        import markdown
    except ImportError as err:
        raise BuildError("the Reddit rich-text pages need Python-Markdown: pip install markdown") from err
    body = markdown.markdown(body_md, extensions=["extra", "sane_lists"])
    return RICHTEXT_PAGE.format(
        title_attr=html.escape(title), title=html.escape(title), body=body
    )


# --------------------------------------------------------------------------
# Driver


def rel(path: Path) -> str:
    try:
        return path.relative_to(PROMO.parent).as_posix()
    except ValueError:
        return str(path)


def kind_of(source: Path) -> str:
    name = source.name
    if name.endswith(".src.html"):
        return "html"
    if name.endswith(".bbcode"):
        return "bbcode"
    if name.endswith(".txt"):
        return "text"
    return "md"


def build_source(source: Path, data: dict, todos: list[str]) -> dict[Path, str]:
    out_dir = source.parent.parent / "out"
    text = fill(source.read_text(encoding="utf-8"), data, kind_of(source), source, todos)
    name = source.name
    outputs: dict[Path, str] = {}
    if name.endswith(".src.html"):
        stem = name[: -len(".src.html")]
        flat, images = flatten_moddb(text, source)
        outputs[out_dir / f"{stem}.html"] = flat + "\n"
        if images:
            lines = [f"Gallery images to embed in {stem}.html, after the named heading:", ""]
            lines += [f"- after \"{heading}\": {spec}" for heading, spec in images]
            outputs[out_dir / f"{stem}.images.txt"] = "\n".join(lines) + "\n"
    elif name.endswith(".thread.txt"):
        outputs[out_dir / name] = build_thread(text, source)
    elif name.endswith(".txt"):
        if "summary" in name:
            check_summary(text, source)
            text = text.strip() + "\n"
        outputs[out_dir / name] = text
    elif name.endswith(".bbcode"):
        check_bbcode(text, source)
        outputs[out_dir / name] = text
    elif name.endswith(".discord.md"):
        check_discord(text, source)
        outputs[out_dir / name] = text
    elif name.endswith(".md"):
        outputs[out_dir / name] = text
        if source.parent.parent.name == "reddit":
            title, body = split_reddit(text, source)
            outputs[out_dir / f"{name[:-3]}-richtext.html"] = richtext_page(title, body)
    else:
        raise BuildError(f"{rel(source)}: unknown source kind")
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="fail if any out/ file is stale; write nothing")
    args = parser.parse_args()

    data = json.loads(RELEASE_JSON.read_text(encoding="utf-8"))
    todos: list[str] = []
    errors: list[str] = []
    planned: dict[Path, str] = {}
    for channel in CHANNELS:
        src_dir = PROMO / channel / "src"
        if not src_dir.is_dir():
            continue
        for source in sorted(p for p in src_dir.iterdir() if p.is_file()):
            try:
                planned.update(build_source(source, data, todos))
            except BuildError as err:
                errors.append(str(err))

    stale = []
    for path, content in planned.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != content:
            stale.append(path)
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8", newline="\n")
    orphans = [
        p for channel in CHANNELS for p in sorted((PROMO / channel / "out").glob("*"))
        if p.is_file() and p not in planned
    ]

    for todo in todos:
        print(f"todo: {todo}")
    for orphan in orphans:
        print(f"orphan: {rel(orphan)} has no source (delete it if it is obsolete)")
    for err in errors:
        print(f"error: {err}", file=sys.stderr)
    verb = "stale" if args.check else "written"
    print(f"{len(planned)} outputs, {len(stale)} {verb}, {len(errors)} errors")
    if args.check:
        for path in stale:
            print(f"stale: {rel(path)}")
        return 1 if errors or stale else 0
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
