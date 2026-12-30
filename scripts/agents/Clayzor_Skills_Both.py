"""Synchronize both Clayzor worktrees and the registered Codex/Kimi SessionStart.

Run with python -I and the exact published integration commit. Without --apply
only fetch and inspect. With --modules also align clean modules to their gitlinks.
No automatic commits, push, force, stash, deletion or switch of working branches.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

CODEX = Path(r"C:\CLAYZOR-CODEX\Clayzor")
KIMI = Path(r"C:\CLAYZOR-KIMI\Clayzor")
BOTH = "scripts/agents/ClayzorUpdateBoth.py"
UPDATER = "6e5f62fb3856c39db02050f7c54bb36633dd03aeac418c5d2e2f9cd1a560628f"
HOOK = "scripts/agents/ClayzorSession135.py"
AUTO = "scripts/agents/ClayzorAuto.py"
PINS = {BOTH: UPDATER, HOOK: "3a1c817f54ebe88f874365ed8647f7e40ef9f78e31a1924cf6d78b181fb915df",
        AUTO: "a28d314004844b5dc96b02102317eb9f6edc66b4475cd503a303508a20de5e90"}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def git(root, *args, allow=()):
    cmd = ["git", "--no-optional-locks", "-C", str(root), "-c", "submodule.recurse=false",
           "-c", "merge.autoStash=false", *args]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       stdin=subprocess.DEVNULL, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"),
                       timeout=180)
    if p.returncode in allow:
        return None
    need(p.returncode == 0, f"{root} / git {args[0]} / exit {p.returncode}")
    return p.stdout.decode("utf-8").strip()


def same_repo(url, name):
    url = url.lower().rstrip("/").removesuffix(".git")
    return url in {prefix + "postnn/" + name.lower() for prefix in
                   ("https://github.com/", "git@github.com:", "ssh://git@github.com/")}


def check_root(root, name):
    need(root.is_dir() and root.resolve() == root, f"Check directory {root}")
    need(root.samefile(git(root, "rev-parse", "--show-toplevel")), f"Not Git root {root}")
    need(same_repo(git(root, "remote", "get-url", "origin"), name), f"Check origin {root}")
    gd = Path(git(root, "rev-parse", "--absolute-git-dir"))
    for item in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG",
                 "rebase-apply", "rebase-merge", "sequencer", "index.lock"):
        need(not (gd/item).exists(), f"{root} / {item}")
    return gd.resolve()


def ancestor(root, first, last):
    return git(root, "merge-base", "--is-ancestor", first, last, allow=(1,)) is not None


def current(root):
    return (git(root, "branch", "--show-current"), git(root, "rev-parse", "HEAD"))


def fast_forward(root, before, target):
    need(current(root) == before, f"HEAD changed in {root}")
    if before[1] != target:
        need(ancestor(root, before[1], target), f"Not a fast-forward in {root}")
        git(root, "merge", "--ff-only", "--no-autostash", "--no-overwrite-ignore", target)
    need(current(root) == (before[0], target), f"Check revision {root}")


def prepare(root, branch, revision):
    gd = check_root(root, "Clayzor")
    before = current(root)
    need(before[0] == branch, f"Expected {branch} in {root}")
    git(root, "fetch", "--no-recurse-submodules", "--no-tags", "origin", branch)
    need(ancestor(root, revision, "FETCH_HEAD"), f"Release not on origin/{branch}")
    target = before[1] if ancestor(root, revision, before[1]) else revision
    need(ancestor(root, before[1], target), f"Local commits diverged in {root}")
    # Dirty submodule worktrees are handled independently. Do not mask staged gitlinks.
    need(not git(root, "diff", "--cached", "--name-only", "--ignore-submodules=none"),
         f"Staged changes in {root}")
    need(not git(root, "diff", "--name-only", "--ignore-submodules=all"),
         f"Tracked edits in {root}. Preserve them and retry.")
    for path, expected in PINS.items():
        data = subprocess.check_output(["git", "-C", str(root), "cat-file", "blob",
                                        target + ":" + path], timeout=30)
        need(digest(data) == expected, f"Different updater version in {root}/{path}")
    print(branch, before[1][:10], "->", target[:10], flush=True)
    return gd, before, target


def check_release(root):
    for path, expected in PINS.items():
        f = root/path
        need(f.is_file() and f.resolve() == f and digest(f.read_bytes()) == expected,
             f"Check {f}")


def align_module(root, branch, rel, target):
    need(re.fullmatch(r"(?:src|tests|tools)/[A-Za-z0-9._-]+", rel) and
         Path(rel).name not in {".", ".."}, "Unexpected module path")
    path = root/rel
    need(path.resolve() == path, f"Linked directory {path}")
    name = path.name
    key = "submodule." + rel + ".url"
    url = git(root, "config", "-f", ".gitmodules", "--get", key)
    local = git(root, "config", "--get", key, allow=(1,))
    need(same_repo(url, name) and (local is None or same_repo(local, name)), f"Check URL {path}")
    if not path.exists() or (path.is_dir() and not any(path.iterdir())):
        git(root, "submodule", "update", "--init", "--checkout", "--", rel)
    need((path/".git").exists(), f"Existing non-module folder preserved: {rel}")
    check_root(path, name)
    before = current(path)
    need(not git(path, "status", "--porcelain", "--untracked-files=normal"),
         f"Local changes preserved: {rel}")
    if before[1] != target:
        need(before[0] in ("", branch), f"Other branch preserved: {rel}")
        if git(path, "cat-file", "-e", target + "^{commit}", allow=(1, 128)) is None:
            git(path, "fetch", "--no-recurse-submodules", "--no-tags", "origin", target)
        fast_forward(path, before, target)
    need(current(path)[1] == target, rel)
    if local is None:
        git(root, "submodule", "init", "--", rel)
    need(git(root, "submodule", "status", "--", rel).startswith(target), f"Check gitlink {rel}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True, help="Full SHA of the integration")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--modules", action="store_true", help="Align clean modules after updating hooks")
    parser.add_argument("--codex-root", type=Path, default=CODEX)
    parser.add_argument("--kimi-root", type=Path, default=KIMI)
    opts = parser.parse_args()
    need(sys.flags.isolated and sys.version_info >= (3, 9), "Use python -I (3.9+)")
    need(re.fullmatch("[0-9a-f]{40}", opts.revision), "Expected a full integration SHA")
    need(not any(os.environ.get(k) for k in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE")),
         "Remove Git redirections before launch")
    roots = [(opts.codex_root, "main"), (opts.kimi_root, "kimi")]
    plans = [prepare(root, branch, opts.revision) for root, branch in roots]
    need(plans[0][0] != plans[1][0], "Working directories must differ")
    if not opts.apply:
        print("CHECK OK / no checkout or profile changes")
        return 0
    for (root, branch), (_, before, target) in zip(roots, plans):
        fast_forward(root, before, target)
        check_release(root)
    cmd = [sys.executable, "-I", "-B", str(opts.codex_root/BOTH),
           "--codex-root", str(opts.codex_root), "--kimi-root", str(opts.kimi_root)]
    for extra in ([], ["--apply"]):
        subprocess.run(cmd + extra, cwd=opts.codex_root, check=True, timeout=240)
    if not opts.modules:
        return 0
    warnings = []
    for (root, branch), (_, _, target) in zip(roots, plans):
        need(current(root) == (branch, target), f"HEAD changed in {root}")
        items = [row.split("\t", 1) for row in git(root, "ls-tree", "-r", target).splitlines()
                 if row.startswith("160000 commit ")]
        count = 0
        for info, rel in items:
            try:
                align_module(root, branch, rel, info.split()[2])
                count += 1
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                warnings.append((branch, rel, str(error)))
        print(branch, f"{count}/{len(items)} modules OK", flush=True)
    if warnings:
        for branch, rel, reason in warnings:
            print("REVIEW", branch, rel, reason, flush=True)
        print("SKILLS OK / MODULES REQUIRE REVIEW")
        return 2
    print("SKILLS AND MODULES OK")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print("STOP", error, file=sys.stderr)
        sys.exit(1)
