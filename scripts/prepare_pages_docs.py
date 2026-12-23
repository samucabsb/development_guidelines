"""Monta .pages-docs/ a partir da fonte única de verdade do repositório (stdlib-only).

Evita duplicar core/, prompts/, skills/ e benchmarks/ dentro de docs/:
- Copia docs/*.md para a raiz de .pages-docs/.
- Copia core/, prompts/, skills/ e benchmarks/ preservando a estrutura.
- Reescreve links relativos (fora de blocos de código):
  - Links que apontam para um arquivo incluído em .pages-docs/ viram caminhos relativos internos.
  - Links que apontam para fora do site (ex.: templates/, README.md, .github/) viram URLs canônicas do GitHub.
"""

from __future__ import annotations

import pathlib
import posixpath
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / ".pages-docs"
SOURCE_DIRS = ("core", "prompts", "skills", "benchmarks")
REPO_BLOB_BASE = "https://github.com/samucabsb/development_guidelines/blob/main/"

LINK_RE = re.compile(r"(\[[^\]]+\]\()([^)#\s]+)(#[^)\s]*)?(\))")
FENCE_RE = re.compile(r"^```")


def _dest_rel_for(src_rel: str) -> str | None:
    """Retorna o caminho relativo dentro de .pages-docs/ se o arquivo for publicado no site."""
    if src_rel.startswith("docs/"):
        return src_rel.removeprefix("docs/")
    if src_rel.split("/", 1)[0] in SOURCE_DIRS:
        return src_rel
    return None


def _rewrite_link(target: str, anchor: str, src_dir_rel: str, dest_dir_rel: str) -> str:
    if target.startswith(("http://", "https://", "mailto:", "file://", "#")):
        return f"{target}{anchor}"

    # Resolve relativo ao arquivo original no repositório
    joined = posixpath.normpath(posixpath.join(src_dir_rel, target)) if src_dir_rel else posixpath.normpath(target)
    if joined.startswith("../"):
        return f"{target}{anchor}"

    dest_target = _dest_rel_for(joined)
    if dest_target is not None:
        rel_to_dest = posixpath.relpath(dest_target, start=dest_dir_rel or ".")
        return f"{rel_to_dest}{anchor}"

    return f"{REPO_BLOB_BASE}{joined}{anchor}"


def _rewrite_markdown(text: str, src_rel: str, dest_rel: str) -> str:
    src_dir_rel = posixpath.dirname(src_rel)
    dest_dir_rel = posixpath.dirname(dest_rel)
    lines: list[str] = []
    in_fence = False

    for line in text.splitlines(keepends=True):
        if FENCE_RE.match(line.lstrip()):
            in_fence = not in_fence
            lines.append(line)
            continue
        if in_fence:
            lines.append(line)
            continue

        def _repl(match: re.Match[str]) -> str:
            prefix, target, anchor, suffix = match.groups()
            rewritten = _rewrite_link(target, anchor or "", src_dir_rel, dest_dir_rel)
            return f"{prefix}{rewritten}{suffix}"

        lines.append(LINK_RE.sub(_repl, line))

    return "".join(lines)


def build_pages_docs() -> None:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    pairs: list[tuple[pathlib.Path, str]] = []
    docs_dir = ROOT / "docs"
    if docs_dir.is_dir():
        for src in sorted(docs_dir.rglob("*.md")):
            pairs.append((src, src.relative_to(docs_dir).as_posix()))

    for folder in SOURCE_DIRS:
        folder_path = ROOT / folder
        if not folder_path.is_dir():
            continue
        for src in sorted(folder_path.rglob("*.md")):
            pairs.append((src, src.relative_to(ROOT).as_posix()))

    for src, dest_rel in pairs:
        src_rel = src.relative_to(ROOT).as_posix()
        dest = OUT_DIR / dest_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        content = src.read_text(encoding="utf-8")
        dest.write_text(_rewrite_markdown(content, src_rel, dest_rel), encoding="utf-8")

    print(f"OK: {len(pairs)} arquivos Markdown preparados em {OUT_DIR.relative_to(ROOT)}/")


if __name__ == "__main__":
    build_pages_docs()
