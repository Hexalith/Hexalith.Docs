"""Line-preserving Markdown scanning for the offline documentation checks."""
from collections.abc import Iterator
from dataclasses import dataclass
import re

HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?)(?:[ \t]+#+[ \t]*)?)?$")
INLINE_CODE_RE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
HTML_OPEN_RE = re.compile(INLINE_CODE_RE.pattern + r"|<!--|<pre(?=\s|>|$)", re.I)
# A backtick fence cannot contain backticks in its info string (including a
# closing delimiter on the same line). Tilde fences allow backticks.
FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}(?!`)(?=[^`]*$)|~{3,})(.*)$")
PROMPT_PREFIX = "You are running a Hexalith quickstart."
PROMPT_LABEL_RE = re.compile(r"\b(?<!command )(?<!hidden )prompts?\b", re.IGNORECASE)


@dataclass(frozen=True)
class Heading:
    line: int
    level: int
    title: str


@dataclass(frozen=True)
class VisibleLine:
    line: int
    text: str
    sections: tuple[str, ...]
    heading: Heading | None = None


@dataclass(frozen=True)
class FencedBlock:
    line: int
    end_line: int
    raw_info: str
    content: str
    closed: bool
    sections: tuple[str, ...]
    previous_prose: str
    previous_language: str

    @property
    def language(self) -> str:
        return self.raw_info.split()[0].casefold() if self.raw_info else ""

    @property
    def first_nonempty(self) -> str:
        return next((line.strip() for line in self.content.splitlines() if line.strip()), "")


def is_prompt(block: FencedBlock) -> bool:
    """Recognize candidate prompts independently of language and opening validity."""
    if block.language == "prompt" or block.first_nonempty.startswith(PROMPT_PREFIX):
        return True
    in_quickstart = "quickstart" in block.sections
    if in_quickstart and PROMPT_PREFIX in block.content:
        return True
    # Prose about the following prompt can intervene before expected output.
    if block.language == "text" and block.previous_language == "csharp":
        return False
    if block.sections and PROMPT_LABEL_RE.search(block.sections[-1]):
        return True
    if re.search(r"\b(?:paste|copy) (?:this |the |the following )?prompt\b", block.previous_prose, re.I):
        return True
    return in_quickstart and (
        block.first_nonempty.startswith("You are running ")
        or "stop at the first failed step" in block.content.casefold()
        or (block.language != "csharp" and bool(PROMPT_LABEL_RE.search(block.previous_prose)))
    )


def scan_markdown(markdown: str) -> Iterator[VisibleLine | FencedBlock]:
    """Yield visible prose and whole fences with one-based source locations."""
    lines = enumerate(markdown.splitlines(), 1)
    headings: list[Heading] = []
    sections: tuple[str, ...] = ()
    previous_prose = previous_language = ""
    closing = None
    for lineno, line in lines:
        opening = FENCE_OPEN_RE.match(line) if not closing else None
        if opening:
            marker, info = opening.groups()
            end_pattern = re.compile(rf" {{0,3}}{marker[0]}{{{len(marker)},}}[ \t]*")
            content = []
            end = lineno
            closed = False
            for end, body in lines:
                if end_pattern.fullmatch(body):
                    closed = True
                    break
                content.append(body)
            block = FencedBlock(lineno, end, info.strip(), "\n".join(content), closed,
                                sections, previous_prose, previous_language)
            yield block
            previous_language = block.language
            previous_prose = ""
            continue

        visible = ""
        while line:
            marker = re.search(closing, line, re.I) if closing else HTML_OPEN_RE.search(line)
            if not marker:
                if not closing:
                    visible += line
                break
            if closing:
                closing = None
            elif marker[0].startswith("`"):
                visible += line[:marker.end()]
            else:
                visible += line[:marker.start()] + " "
                closing = "-->" if marker[0] == "<!--" else r"</pre\s*>"
            line = line[marker.end():]

        heading = None
        if match := HEADING_RE.match(visible):
            heading = Heading(lineno, len(match[1]), (match[2] or "").strip())
            while headings and headings[-1].level >= heading.level:
                headings.pop()
            headings.append(heading)
            sections = tuple(" ".join(h.title.casefold().split()) for h in headings)
            previous_prose = previous_language = ""
        elif visible.strip():
            previous_prose = " ".join(visible.split())
        yield VisibleLine(lineno, visible, sections, heading)


def visible_lines(markdown: str) -> Iterator[str]:
    """Keep original line numbers while hiding comments, pre blocks and fences."""
    for item in scan_markdown(markdown):
        if isinstance(item, FencedBlock):
            for _ in range(item.line, item.end_line + 1):
                yield ""
        else:
            yield item.text
