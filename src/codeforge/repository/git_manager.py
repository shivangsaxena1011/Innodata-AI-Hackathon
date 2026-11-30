"""Git input handling: clone or open a repository, pin the exact commit, and export a
pristine snapshot. The original repository is never modified."""

from __future__ import annotations

import contextlib
import logging
import os
import re
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

from codeforge.schemas.repository import DirtyPolicy
from codeforge.utils import fs
from codeforge.utils.proc import CommandError, run

log = logging.getLogger(__name__)

_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
_URL_RE = re.compile(r"^(https://|git@|ssh://)[\w.@:/\-~]+$")

# Fixed identity/date make the sample repository's commit SHA reproducible on every machine.
_DETERMINISTIC_ENV = {
    "GIT_AUTHOR_NAME": "CodeForge Sample",
    "GIT_AUTHOR_EMAIL": "sample@codeforge.invalid",
    "GIT_COMMITTER_NAME": "CodeForge Sample",
    "GIT_COMMITTER_EMAIL": "sample@codeforge.invalid",
    "GIT_AUTHOR_DATE": "2026-11-01T00:00:00+00:00",
    "GIT_COMMITTER_DATE": "2026-11-01T00:00:00+00:00",
}


class RepositoryError(RuntimeError):
    pass


@dataclass
class RepoCheckout:
    name: str
    url: str
    repo_dir: Path        # git repository (clone or user's local repo; read-only for us)
    sha: str              # full 40-char commit SHA, the immutable identity
    branch: str | None
    snapshot_dir: Path    # exported tree at `sha`, no .git, safe to build from
    dirty_files: list[str]


# Byte-exact exports: no line-ending conversion, symlinks become plain files (never followed).
_EXACT = ["-c", "core.autocrlf=false", "-c", "core.eol=lf", "-c", "core.symlinks=false"]


def _git(args: list[str], cwd: Path, env: dict | None = None, timeout: float = 300,
         exact: bool = False, raw: bool = False) -> str:
    """Run git. `exact` disables line-ending conversion: only for CodeForge's own exports and
    the sample repository, never for status/add on the user's repository (that would make a
    clean Windows checkout with core.autocrlf=true look dirty)."""
    full_env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", **(env or {})}
    result = run(["git", *(_EXACT if exact else []), *args], cwd=cwd, env=full_env,
                 timeout=timeout)
    if not result.ok:
        raise CommandError(result, f"git {args[0]} failed")
    return result.stdout if raw else result.stdout.strip()


def redact_url(url: str) -> str:
    """Remove credentials (user:token@) from a URL before it is stored or shown anywhere."""
    from urllib.parse import urlsplit, urlunsplit

    parts = urlsplit(url)
    if parts.scheme in ("http", "https", "ssh") and "@" in parts.netloc:
        host = parts.netloc.rsplit("@", 1)[1]
        user = parts.username if parts.scheme == "ssh" and not parts.password else None
        netloc = f"{user}@{host}" if user else host
        return urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))
    return url


def repo_name_from(source: str) -> str:
    """A Docker-safe repository name ([a-z0-9] separated by single . _ -)."""
    if not is_remote(source) and Path(source).expanduser().exists():
        name = Path(source).expanduser().resolve().name
    else:
        name = source.replace("\\", "/").rstrip("/").split("/")[-1].split(":")[-1]
    name = name.removesuffix(".git").lower()
    name = re.sub(r"[^a-z0-9._-]+", "-", name)
    name = re.sub(r"[._-]{2,}", "-", name).strip("._-")
    return name or "repository"


def is_remote(source: str) -> bool:
    return bool(_URL_RE.match(source))


def materialize_sample(sample_dir: Path, dest: Path) -> Path:
    """Turn a plain sample directory into a git repository with a deterministic commit."""
    if (dest / ".git").exists():
        return dest
    fs.rmtree(dest)
    shutil.copytree(sample_dir, dest, ignore=shutil.ignore_patterns(*fs.IGNORED_DIRS))
    _git(["init", "-q", "-b", "main"], dest, exact=True)
    _git(["add", "-A"], dest, exact=True)
    _git(["commit", "-q", "-m", "shopcart 1.4.0"], dest, env=_DETERMINISTIC_ENV, exact=True)
    return dest


def _dirty_files(repo_dir: Path) -> list[str]:
    """Paths with uncommitted changes (NUL-separated porcelain output; never stripped, so the
    leading status column of the first entry is preserved)."""
    out = _git(["status", "--porcelain", "-z", "--untracked-files=normal"], repo_dir, raw=True)
    entries = [e for e in out.split("\0") if e]
    paths, skip = [], False
    for entry in entries:
        if skip:  # second path of a rename/copy entry
            skip = False
            continue
        paths.append(entry[3:])
        skip = entry[:1] in ("R", "C")
    return paths


def _clone_dir(workspace: Path, name: str, url: str) -> Path:
    import hashlib

    return workspace / "repos" / f"{name}-{hashlib.sha1(url.encode()).hexdigest()[:8]}"


def _resolve_target(repo_dir: Path, ref: str | None, remote: bool) -> str:
    """For clones, `HEAD`/branches resolve to the freshly fetched remote state."""
    if not remote:
        return ref or "HEAD"
    candidates = [f"origin/{ref}", ref] if ref else ["origin/HEAD", "HEAD"]
    for cand in candidates:
        try:
            _git(["rev-parse", "--verify", "-q", f"{cand}^{{commit}}"], repo_dir)
            return cand
        except CommandError:
            continue
    raise RepositoryError(f"could not resolve {ref or 'HEAD'!r} in {repo_dir.name}")


def checkout(
    source: str,
    workspace: Path,
    ref: str | None = None,
    dirty_policy: DirtyPolicy = DirtyPolicy.REFUSE,
    max_repo_mb: int = 200,
) -> RepoCheckout:
    """Resolve `source` (URL or local path) at `ref` to an exact SHA and export a snapshot."""
    workspace.mkdir(parents=True, exist_ok=True)
    name = repo_name_from(source)
    remote = is_remote(source)
    if remote:
        repo_dir = _clone_dir(workspace, name, source)
        if not (repo_dir / ".git").exists():
            fs.rmtree(repo_dir)
            repo_dir.parent.mkdir(parents=True, exist_ok=True)
            _git(["clone", "-q", source, str(repo_dir)], workspace, timeout=900, exact=True)
        else:
            _git(["fetch", "-q", "--tags", "--force", "origin"], repo_dir, timeout=900)
            # Keep origin/HEAD pointing at the remote's current default branch.
            with contextlib.suppress(CommandError):
                _git(["remote", "set-head", "origin", "-a"], repo_dir, timeout=120)
        url = redact_url(source)
    else:
        repo_dir = Path(source).expanduser().resolve()
        if not (repo_dir / ".git").exists():
            raise RepositoryError(f"{repo_dir} is not a git repository")
        try:
            url = redact_url(_git(["config", "--get", "remote.origin.url"], repo_dir))
        except CommandError:
            url = repo_dir.as_uri()

    dirty = [] if remote else _dirty_files(repo_dir)
    target = _resolve_target(repo_dir, ref, remote)
    if dirty:
        if dirty_policy is DirtyPolicy.REFUSE:
            raise RepositoryError(
                f"repository has {len(dirty)} uncommitted change(s); commit them or choose "
                f"a dirty policy (use_head / commit_snapshot). First: {dirty[:5]}"
            )
        if dirty_policy is DirtyPolicy.COMMIT_SNAPSHOT:
            target = _snapshot_commit(repo_dir)
            log.warning("snapshotted %d dirty files as synthetic commit %s", len(dirty), target)

    sha = _git(["rev-parse", "--verify", f"{target}^{{commit}}"], repo_dir)
    if not _SHA_RE.match(sha):
        raise RepositoryError(f"could not resolve {target!r} to a commit SHA")
    try:
        branch = _git(["rev-parse", "--abbrev-ref", "HEAD"], repo_dir)
        branch = None if branch == "HEAD" else branch
    except CommandError:
        branch = None

    size_kb = int(_git(["count-objects", "-v"], repo_dir).split("size-pack:")[-1].split()[0])
    if size_kb / 1024 > max_repo_mb:
        raise RepositoryError(f"repository pack is {size_kb // 1024} MB (> {max_repo_mb} MB limit)")

    snapshot_dir = workspace / "snapshots" / f"{name}-{sha[:12]}"
    if not snapshot_dir.exists():
        export_tree(repo_dir, sha, snapshot_dir)
    return RepoCheckout(name, url, repo_dir, sha, branch, snapshot_dir, dirty)


def _snapshot_commit(repo_dir: Path) -> str:
    """Create a commit object for the working tree without touching branches or the index."""
    with tempfile.TemporaryDirectory() as tmp:
        env = {"GIT_INDEX_FILE": str(Path(tmp) / "index"), **_DETERMINISTIC_ENV}
        _git(["read-tree", "HEAD"], repo_dir, env=env)
        _git(["add", "-A"], repo_dir, env=env)
        tree = _git(["write-tree"], repo_dir, env=env)
        return _git(["commit-tree", tree, "-p", "HEAD", "-m", "codeforge dirty snapshot"],
                    repo_dir, env=env)


def export_tree(repo_dir: Path, sha: str, dest: Path) -> None:
    """Export the exact tree at `sha` (no .git) without touching the user's index or worktree.

    Uses a throwaway index + `checkout-index` rather than `git archive`, because archive
    applies `.gitattributes` export rules (`export-ignore` would silently drop e.g. tests/).
    Line endings are kept byte-exact and symlinks are written as plain files, never followed.
    The snapshot is built in a sibling temp dir and renamed into place, so an interrupted
    export is never mistaken for a complete one."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".export-") as tmp:
        stage = Path(tmp) / "tree"
        stage.mkdir()
        env = {"GIT_INDEX_FILE": str(Path(tmp) / "index")}
        _git(["read-tree", sha], repo_dir, env=env, exact=True)
        _git(["--work-tree", str(stage), "checkout-index", "-a", "-f"], repo_dir, env=env,
             exact=True, timeout=900)
        fs.rmtree(stage / ".git")
        fs.rmtree(dest)
        stage.rename(dest)
