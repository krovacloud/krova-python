"""``shell.files.sync``: the rules (which files count, what ``delete`` may remove, which targets are
refused) and the whole thing against a server that runs the commands with the local ``/bin/sh``, so
``sha256sum``, ``xargs``, ``find`` and ``cat`` are real. ``test_sync_sshd.py`` repeats the main path
against a real ``sshd``."""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest
from conftest import skip_on_macos_bsd_chmod
from exec_server import ExecServer
from sshd_helper import tools_missing

from krova import RunResult, SshError, SyncError
from krova.sync import (
    SyncResult,
    assert_delete_target,
    assert_pull_path,
    assert_remote_root,
    compile_excludes,
    list_local_files,
    sync_directory,
)

# ---------------------------------------------------------------- the rules, no server


@pytest.mark.parametrize(
    "target",
    [
        "/",
        "//",
        "/./",
        ".",
        "..",
        "../x",
        "",
        "  ",
        "~",
        "~/proj",
        "$HOME",
        "$HOME/proj",
        "${HOME}",
        "/root",
        "/root/",
        "/home/ubuntu",
        "/home/ubuntu/",
        "/etc",
        "/usr",
        "/tmp",
        "/var",
        "/srv/..",
    ],
)
def test_delete_refuses_the_root_a_home_directory_and_system_folders(target):
    with pytest.raises(SyncError, match="Refusing to delete"):
        assert_delete_target(target)


@pytest.mark.parametrize("target", ["/srv/app", "app", "/home/ubuntu/app", "/opt", "krova-job"])
def test_delete_allows_a_project_folder(target):
    assert_delete_target(target)


@pytest.mark.parametrize(
    "path",
    [
        "",
        " ",
        "../secret",
        "a/../../b",
        "..",
        "/etc/passwd",
        ".",
        "./",
        "a\nb",
        "a\x00b",
        "a\x1bb",
        ".git",
        ".git/config",
        "src/.git/hooks/pre-commit",
        "x/../.git",
        # The same folders under another spelling on a file system that folds it.
        ".GIT/config",
        ".Git",
        "a/.ENVRC",
        ".VSCode/tasks.json",
        ".git./config",
        ".git /config",
        "GIT~1/config",
        ".g" + chr(0x200B) + "it/config",  # a zero-width space inside the name
        ".gi" + chr(0x202E) + "t/config",  # a right-to-left override inside the name
        chr(0xFEFF) + ".envrc",  # a byte order mark in front
        "Node_Modules/x",
        "node_modules/pkg/postinstall.js",
        ".husky/pre-commit",
        "app/.vscode/tasks.json",
        ".envrc",
        "sub/.envrc",
        "a\\b",
        "..\\secret",
        "out\\..\\..\\x",
    ],
)
def test_a_pull_path_must_stay_inside_the_remote_folder_and_never_enter_a_tool_folder(path):
    with pytest.raises(SyncError):
        assert_pull_path(path)


def test_a_pull_path_is_cleaned_up():
    assert assert_pull_path("out/") == "out"
    assert assert_pull_path("./out//sub") == "out/sub"
    assert assert_pull_path("cov/lcov.info") == "cov/lcov.info"
    assert assert_pull_path("-r") == "-r"


def test_the_pull_error_names_the_path_and_the_reason():
    with pytest.raises(SyncError, match=r"outside the remote folder.*\.\./secret"):
        assert_pull_path("../secret")
    with pytest.raises(SyncError, match=r"relative to the remote folder.*/etc/passwd"):
        assert_pull_path("/etc/passwd")
    with pytest.raises(SyncError, match=r"cannot go into \.git"):
        assert_pull_path("a/.git/b")
    with pytest.raises(SyncError, match=r"cannot go into \.husky"):
        assert_pull_path(".husky/pre-commit")
    with pytest.raises(SyncError, match="backslash"):
        assert_pull_path("a\\b")


@pytest.mark.parametrize("path", ["", "  ", "~", "~/proj", "~root/x", "a\x00b", "C:\\proj", "a\\b"])
def test_a_remote_root_must_be_a_real_folder_name(path):
    with pytest.raises(SyncError):
        assert_remote_root(path)


def test_a_remote_root_is_cleaned_up():
    assert assert_remote_root("app/") == "app"
    assert assert_remote_root("/srv//app/./x/..") == "/srv/app"
    assert assert_remote_root("/") == "/"


def test_exclude_without_a_slash_matches_that_name_at_any_depth():
    excluded = compile_excludes(["*.log", "tmp"])

    assert excluded("a.log") and excluded("deep/er/b.log")
    assert excluded("tmp/x.txt") and excluded("src/tmp/x.txt")
    assert not excluded("a.txt") and not excluded("logs/a.txt")


def test_exclude_with_a_slash_is_anchored_to_the_sync_root():
    excluded = compile_excludes(["build/out", "/dist", "docs/**/*.md"])

    assert excluded("build/out/x.js") and not excluded("src/build/out/x.js")
    assert excluded("dist/a.js") and not excluded("src/dist/a.js")
    assert excluded("docs/a/b/c.md") and excluded("docs/c.md") and not excluded("docs/c.txt")


def test_exclude_with_a_trailing_slash_matches_directories_only():
    excluded = compile_excludes(["tmp/"])

    assert excluded("tmp/x.txt") and excluded("a/tmp/x.txt")
    assert not excluded("tmp")  # a file named tmp
    assert not excluded("a/tmp")


def test_a_star_stops_at_a_slash_and_a_question_mark_is_one_character():
    excluded = compile_excludes(["a/*.txt", "?.md"])

    assert excluded("a/b.txt") and not excluded("a/b/c.txt")
    assert excluded("x.md") and not excluded("xy.md")


@pytest.mark.parametrize("pattern", ["", "  ", "!keep", "a\x00b", "/", "//"])
def test_a_bad_exclude_pattern_is_refused(pattern):
    with pytest.raises(ValueError):
        compile_excludes([pattern])


def test_a_pattern_with_regex_characters_is_taken_literally():
    excluded = compile_excludes(["a+b(1).txt"])

    assert excluded("a+b(1).txt") and not excluded("aab1.txt")


def test_the_number_and_the_length_of_the_patterns_are_capped():
    with pytest.raises(ValueError, match="At most 64"):
        compile_excludes([f"p{i}" for i in range(65)])
    compile_excludes([f"p{i}" for i in range(64)])
    with pytest.raises(ValueError, match="at most 256"):
        compile_excludes(["a" * 257])
    compile_excludes(["a" * 256])


def test_a_pattern_with_many_stars_cannot_make_the_match_take_forever():
    # As a regular expression, `[^/]*a[^/]*a...b` against a run of a's takes time that grows
    # with a power of its length. The matcher used for patterns like this is bounded.
    excluded = compile_excludes(["*a" * 30 + "b"])

    started = time.monotonic()
    assert not excluded("a" * 3000)
    assert excluded("a" * 40 + "b")
    assert time.monotonic() - started < 10


@pytest.mark.parametrize(
    ("pattern", "path", "expected"),
    [
        ("*a*a*a", "banana", True),
        ("*a*a*a", "bnn", False),
        ("*.*.*", "a.b.c", True),
        ("*.*.*", "a.b", False),
        ("**/*/**/x", "a/b/c/x", True),
        ("/a/**/**/b", "a/q/r/b", True),
        ("/a/**/**/b", "a/q/r/c", False),
        ("a?b?c?d", "a1b2c3d", True),
        ("a?b?c?d", "a1b2c/d", False),
        ("/*/*/*/f", "x/y/z/f", True),
        ("/*/*/*/f", "x/y/f", False),
    ],
)
def test_the_bounded_matcher_agrees_with_the_documented_rules(pattern, path, expected):
    assert compile_excludes([pattern])(path) is expected


# ---------------------------------------------------------------- against /bin/sh

needs_tools = pytest.mark.skipif(
    bool(tools_missing()), reason=f"needs {', '.join(tools_missing())} on this machine"
)
needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")


@pytest.fixture
def server(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    server = ExecServer(home)
    try:
        yield server
    finally:
        server.close()


@pytest.fixture
def shell(server):
    with server.connect() as shell:
        yield shell


def put(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)


@pytest.fixture
def project(tmp_path):
    def make(files: dict[str, str]) -> Path:
        folder = tmp_path / f"proj{len(list(tmp_path.glob('proj*')))}"
        folder.mkdir()
        put(folder, files)
        return folder

    return make


@pytest.fixture
def remote(server):
    counter = iter(range(1000))

    def make(name: str = "app") -> str:
        return str(server.home / f"case-{next(counter)}" / name)

    return make


def git(folder: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=folder, check=True, capture_output=True)


@needs_tools
@skip_on_macos_bsd_chmod
def test_the_first_push_sends_every_file_and_the_second_sends_none(shell, project, remote):
    folder = project({"a.txt": "A", "src/b.txt": "B", "src/deep/c.txt": "C"})
    dest = remote()

    first = shell.files.sync(folder, dest)

    assert isinstance(first, SyncResult)
    assert first.direction == "push"
    assert first.transferred == ["a.txt", "src/b.txt", "src/deep/c.txt"]
    assert first.unchanged == 0
    assert (Path(dest) / "src/deep/c.txt").read_text() == "C"

    second = shell.files.sync(folder, dest)

    assert second.transferred == [] and second.unchanged == 3


@needs_tools
@skip_on_macos_bsd_chmod
def test_only_the_file_whose_content_changed_is_sent_again(shell, project, remote):
    folder = project({"a.txt": "A", "b.txt": "B"})
    dest = remote()
    shell.files.sync(folder, dest)
    put(folder, {"b.txt": "B2", "new.txt": "N"})

    result = shell.files.sync(folder, dest)

    assert result.transferred == ["b.txt", "new.txt"] and result.unchanged == 1
    assert (Path(dest) / "b.txt").read_text() == "B2"


@needs_tools
@skip_on_macos_bsd_chmod
def test_a_file_touched_without_changing_its_content_is_not_sent(shell, project, remote):
    folder = project({"a.txt": "A"})
    dest = remote()
    shell.files.sync(folder, dest)
    os.utime(folder / "a.txt", (2_000_000_000, 2_000_000_000))

    assert shell.files.sync(folder, dest).transferred == []


@needs_tools
@skip_on_macos_bsd_chmod
def test_a_sent_file_keeps_its_execute_bit_and_leaves_no_temp_file(shell, project, remote):
    folder = project({"run.sh": "#!/bin/sh\necho hi\n", "-dash.txt": "d"})
    (folder / "run.sh").chmod(0o755)
    dest = remote("my app")

    shell.files.sync(folder, dest)

    assert (Path(dest) / "run.sh").stat().st_mode & 0o777 == 0o755
    assert (Path(dest) / "-dash.txt").read_text() == "d"
    assert not list(Path(dest).glob("*.krova-sync.tmp"))


NASTY_NAMES = [
    "it's here.txt",
    'say "hi".txt',
    "$(touch pwned).txt",
    "`touch pwned`.txt",
    "a; touch pwned; b.txt",
    "a && touch pwned.txt",
    "star*.txt",
    "new\nline.txt",
    "odd dir/in side.txt",
]


@needs_tools
@skip_on_macos_bsd_chmod
def test_file_names_are_data_never_commands(shell, project, remote, server):
    folder = project({name: name for name in NASTY_NAMES})
    dest = Path(remote("my app"))

    result = shell.files.sync(folder, str(dest))

    assert sorted(result.transferred) == sorted(NASTY_NAMES)
    for name in NASTY_NAMES:
        assert (dest / name).read_text() == name
    assert not list(server.home.rglob("pwned"))
    assert not (dest / "pwned").exists()
    again = shell.files.sync(folder, str(dest))
    assert again.transferred == [] and again.unchanged == len(NASTY_NAMES)


@needs_tools
@skip_on_macos_bsd_chmod
def test_a_local_file_name_with_a_backslash_is_never_sent_and_is_reported_as_skipped(
    shell, project, remote
):
    folder = project({"ok.txt": "A", "back\\slash.txt": "B", "dir\\..\\x.txt": "C"})
    dest = Path(remote())

    result = shell.files.sync(folder, str(dest))

    assert result.transferred == ["ok.txt"]
    assert result.skipped == ["back\\slash.txt", "dir\\..\\x.txt"]
    assert sorted(p.name for p in dest.iterdir()) == ["ok.txt"]


@needs_tools
def test_a_remote_path_with_a_backslash_is_refused(shell, project, server):
    folder = project({"a.txt": "A"})
    seen = len(server.interface.commands)

    with pytest.raises(SyncError, match="backslash"):
        shell.files.sync(folder, "C:\\Users\\me\\app")

    assert len(server.interface.commands) == seen


@needs_tools
@skip_on_macos_bsd_chmod
def test_a_remote_path_is_data_never_a_command(shell, project, server):
    folder = project({"a.txt": "A"})
    hostile = str(server.home / "x'; touch pwned; echo '")

    shell.files.sync(folder, hostile)

    assert (Path(hostile) / "a.txt").read_text() == "A"
    assert not list(server.home.rglob("pwned"))


@needs_tools
@needs_git
@skip_on_macos_bsd_chmod
def test_a_git_repo_sends_tracked_and_untracked_but_not_ignored_files(shell, project, remote):
    folder = project(
        {"src/a.ts": "a", ".gitignore": "dist/\n", "dist/out.js": "x", "node_modules/p/i.js": "x"}
    )
    git(folder, "init", "-q")
    dest = Path(remote())

    result = shell.files.sync(folder, str(dest))

    assert result.source == "git"
    assert result.transferred == [".gitignore", "src/a.ts"]
    assert not (dest / "dist").exists()
    assert not (dest / "node_modules").exists()
    assert not (dest / ".git").exists()


@needs_tools
@skip_on_macos_bsd_chmod
def test_outside_a_git_repo_a_walk_builds_the_list_and_skips_dot_git_and_node_modules(
    shell, project, remote
):
    folder = project(
        {"a.txt": "A", "node_modules/p/i.js": "x", "sub/node_modules/q.js": "x", ".git/HEAD": "h"}
    )
    dest = Path(remote())

    result = shell.files.sync(folder, str(dest))

    assert result.source == "walk"
    assert result.transferred == ["a.txt"]
    assert not (dest / ".git").exists()


@needs_tools
@skip_on_macos_bsd_chmod
def test_exclude_patterns_keep_files_off_the_cube(shell, project, remote):
    folder = project({"a.ts": "a", "x.log": "l", "tmp/t.txt": "t", "src/tmp/u.txt": "u"})

    result = shell.files.sync(folder, remote(), exclude=["*.log", "tmp/"])

    assert result.transferred == ["a.ts"]


@needs_tools
@skip_on_macos_bsd_chmod
def test_a_symlink_is_skipped_and_reported_not_followed(shell, project, remote):
    folder = project({"real.txt": "r"})
    (folder / "link.txt").symlink_to(folder / "real.txt")
    dest = Path(remote())

    result = shell.files.sync(folder, str(dest))

    assert result.transferred == ["real.txt"]
    assert result.skipped == ["link.txt"]
    assert not (dest / "link.txt").exists()


@needs_tools
@skip_on_macos_bsd_chmod
def test_without_delete_extra_files_on_the_cube_stay(shell, project, remote):
    folder = project({"a.txt": "A"})
    dest = Path(remote())
    put(dest, {"extra.txt": "E"})

    result = shell.files.sync(folder, str(dest))

    assert result.deleted == [] and (dest / "extra.txt").exists()


@needs_tools
@needs_git
@skip_on_macos_bsd_chmod
def test_delete_removes_extras_but_keeps_node_modules_dot_git_excluded_and_ignored(
    shell, project, remote
):
    folder = project({"a.txt": "A", ".gitignore": "built/\n"})
    git(folder, "init", "-q")
    dest = Path(remote())
    put(
        dest,
        {
            "extra.txt": "E",
            "old/dir/gone.txt": "G",
            "node_modules/p/i.js": "N",
            "sub/node_modules/p/i.js": "N",
            ".git/HEAD": "H",
            "built/out.js": "B",
            "keep.log": "K",
        },
    )

    result = shell.files.sync(folder, str(dest), delete=True, exclude=["*.log"])

    assert result.deleted == ["extra.txt", "old/dir/gone.txt"]
    assert not (dest / "extra.txt").exists() and not (dest / "old/dir/gone.txt").exists()
    assert (dest / "node_modules/p/i.js").exists()
    assert (dest / "sub/node_modules/p/i.js").exists()
    assert (dest / ".git/HEAD").exists()
    assert (dest / "built/out.js").exists(), "ignored locally, so left alone"
    assert (dest / "keep.log").exists(), "excluded, so left alone"
    assert (dest / "a.txt").read_text() == "A"


@needs_tools
@skip_on_macos_bsd_chmod
def test_a_file_removed_locally_is_removed_on_the_cube_on_the_next_delete_run(
    shell, project, remote
):
    folder = project({"a.txt": "A", "b.txt": "B"})
    dest = Path(remote())
    shell.files.sync(folder, str(dest), delete=True)
    (folder / "b.txt").unlink()

    result = shell.files.sync(folder, str(dest), delete=True)

    assert result.deleted == ["b.txt"] and not (dest / "b.txt").exists()


@needs_tools
@pytest.mark.parametrize("target", ["/", ".", "/root", "/home/ubuntu", "$HOME", "/etc"])
def test_delete_refuses_a_dangerous_target_before_any_command_reaches_the_cube(
    shell, project, server, target
):
    folder = project({"a.txt": "A"})
    seen = len(server.interface.commands)

    with pytest.raises(SyncError, match="delete"):
        shell.files.sync(folder, target, delete=True)

    assert len(server.interface.commands) == seen


@needs_tools
@skip_on_macos_bsd_chmod
def test_delete_refuses_when_no_local_file_would_be_sent_and_removes_nothing(
    shell, project, remote
):
    full = project({"a.txt": "A", "b.txt": "B"})
    dest = Path(remote())
    shell.files.sync(full, str(dest))
    empty = project({})

    with pytest.raises(SyncError, match="no local files would be sent"):
        shell.files.sync(empty, str(dest), delete=True)
    # A folder whose files are all excluded looks the same.
    with pytest.raises(SyncError, match="no local files would be sent"):
        shell.files.sync(full, str(dest), delete=True, exclude=["*.txt"])

    assert (dest / "a.txt").exists() and (dest / "b.txt").exists()


@needs_tools
@skip_on_macos_bsd_chmod
def test_lifting_the_count_limit_does_not_lift_the_empty_list_refusal(shell, project, remote):
    dest = Path(remote())
    shell.files.sync(project({"a.txt": "A"}), str(dest))

    with pytest.raises(SyncError, match="no local files would be sent"):
        shell.files.sync(project({}), str(dest), delete=True, max_delete=math.inf)

    assert (dest / "a.txt").exists()


@needs_tools
def test_delete_refuses_to_remove_more_than_max_delete_files_and_sends_nothing(
    shell, project, remote
):
    dest = Path(remote())
    put(dest, {f"old/{i}.txt": "x" for i in range(8)})
    folder = project({"keep.txt": "K"})

    with pytest.raises(SyncError, match=r"Refusing to delete 8 files.*max_delete \(5\)"):
        shell.files.sync(folder, str(dest), delete=True, max_delete=5)

    assert len(list((dest / "old").iterdir())) == 8
    assert not (dest / "keep.txt").exists(), "a refused delete changes nothing on the Cube"


@needs_tools
@skip_on_macos_bsd_chmod
def test_max_delete_can_be_raised_or_turned_off_with_math_inf(shell, project, remote):
    dest = Path(remote())
    put(dest, {f"old/{i}.txt": "x" for i in range(8)})
    folder = project({"keep.txt": "K"})

    assert len(shell.files.sync(folder, str(dest), delete=True, max_delete=8).deleted) == 8
    put(dest, {f"old/{i}.txt": "x" for i in range(8)})
    unlimited = shell.files.sync(folder, str(dest), delete=True, max_delete=math.inf)

    assert len(unlimited.deleted) == 8


@needs_tools
@pytest.mark.parametrize("bad", [-1, 1.5, True, "5"])
def test_max_delete_must_be_a_whole_number(shell, project, remote, bad):
    with pytest.raises(ValueError, match="max_delete"):
        shell.files.sync(project({"a.txt": "A"}), remote(), delete=True, max_delete=bad)


@needs_tools
def test_a_tilde_path_is_refused_instead_of_becoming_a_folder_named_tilde(shell, project, server):
    folder = project({"a.txt": "A"})

    with pytest.raises(SyncError, match="~"):
        shell.files.sync(folder, "~/proj")

    assert not (server.home / "~").exists()


@needs_tools
def test_pull_copies_the_named_files_and_folders_back(shell, project, remote):
    folder = project({"keep.txt": "K"})
    dest = Path(remote())
    put(
        dest,
        {
            "out/results.xml": "<r/>",
            "out/sub/more.txt": "M",
            "cov/lcov.info": "L",
            "other.txt": "O",
        },
    )

    result = shell.files.sync(folder, str(dest), pull=["out", "cov/lcov.info"])

    assert result.direction == "pull"
    assert result.transferred == ["cov/lcov.info", "out/results.xml", "out/sub/more.txt"]
    assert result.deleted == [] and result.skipped == [] and result.source is None
    assert (folder / "out/results.xml").read_text() == "<r/>"
    assert (folder / "out/sub/more.txt").read_text() == "M"
    assert (folder / "cov/lcov.info").read_text() == "L"
    assert not (folder / "other.txt").exists(), "only the named paths come back"
    assert (folder / "keep.txt").read_text() == "K"


@needs_tools
def test_a_pull_of_a_missing_path_is_an_error_that_names_it(shell, project, remote):
    folder = project({"a.txt": "A"})
    dest = Path(remote())
    dest.mkdir(parents=True)

    with pytest.raises(SyncError, match=r"nope/results\.xml"):
        shell.files.sync(folder, str(dest), pull=["nope/results.xml"])


@needs_tools
@pytest.mark.parametrize("bad", ["../secret", "/etc/passwd", ".git", "out/.git/config", "."])
def test_a_bad_pull_path_is_refused_before_any_command_reaches_the_cube(
    shell, project, remote, server, bad
):
    folder = project({"a.txt": "A"})
    seen = len(server.interface.commands)

    with pytest.raises(SyncError):
        shell.files.sync(folder, remote(), pull=[bad])

    assert len(server.interface.commands) == seen


@needs_tools
def test_pull_and_delete_cannot_be_combined(shell, project, remote, server):
    folder = project({"a.txt": "A"})
    seen = len(server.interface.commands)

    with pytest.raises(SyncError, match="cannot be combined"):
        shell.files.sync(folder, remote(), pull=["out"], delete=True)

    assert len(server.interface.commands) == seen


@needs_tools
@pytest.mark.parametrize(
    "hostile",
    [
        ".git/hooks/pre-commit",
        ".git/config",
        "node_modules/p/postinstall.js",
        ".husky/pre-commit",
        ".vscode/tasks.json",
        ".envrc",
        "deep/.git/HEAD",
        ".Git/config",
        ".VSCODE/tasks.json",
        "Node_Modules/p/x.js",
        ".ENVRC",
    ],
)
def test_a_pull_leaves_behind_a_tool_folder_nested_in_a_pulled_folder(
    shell, project, remote, hostile
):
    folder = project({"a.txt": "A"})
    dest = Path(remote())
    put(dest, {"out/result.xml": "<r/>", f"out/{hostile}": "evil"})

    result = shell.files.sync(folder, str(dest), pull=["out"])

    assert result.transferred == ["out/result.xml"]
    assert not (folder / "out" / hostile).exists()


@needs_tools
def test_a_pull_will_not_write_through_a_local_folder_link(shell, project, remote, tmp_path):
    folder = project({"a.txt": "A"})
    outside = tmp_path / "outside"
    outside.mkdir()
    (folder / "out").symlink_to(outside)
    dest = Path(remote())
    put(dest, {"out/result.xml": "<r/>"})

    with pytest.raises(SyncError, match=r"is a link in the local folder"):
        shell.files.sync(folder, str(dest), pull=["out"])

    assert list(outside.iterdir()) == []


@needs_tools
def test_a_pull_will_not_write_through_a_local_file_link_and_leaves_its_target_alone(
    shell, project, remote, tmp_path
):
    folder = project({"a.txt": "A"})
    victim = tmp_path / "victim.txt"
    victim.write_text("precious")
    (folder / "out").mkdir()
    (folder / "out" / "result.xml").symlink_to(victim)
    dest = Path(remote())
    put(dest, {"out/result.xml": "<r/>"})

    with pytest.raises(SyncError, match=r"link"):
        shell.files.sync(folder, str(dest), pull=["out"])

    assert victim.read_text() == "precious"


@needs_tools
def test_a_pull_refuses_a_local_folder_where_a_file_is_to_land(shell, project, remote):
    folder = project({"a.txt": "A"})
    (folder / "out").mkdir()
    (folder / "out" / "result.xml").mkdir()
    dest = Path(remote())
    put(dest, {"out/result.xml": "<r/>"})

    with pytest.raises(SyncError, match="in the way"):
        shell.files.sync(folder, str(dest), pull=["out"])


@needs_tools
def test_a_pulled_file_gets_default_permissions_whatever_the_cube_set(shell, project, remote):
    folder = project({"a.txt": "A"})
    dest = Path(remote())
    put(dest, {"out/tool": "x"})
    (dest / "out/tool").chmod(0o4755)

    shell.files.sync(folder, str(dest), pull=["out"])

    assert (folder / "out/tool").stat().st_mode & 0o7111 == 0


@needs_tools
def test_a_pull_does_not_bring_back_links_from_the_cube(shell, project, remote):
    folder = project({"a.txt": "A"})
    dest = Path(remote())
    put(dest, {"out/real.txt": "r"})
    (dest / "out/link").symlink_to("/etc/hostname")

    result = shell.files.sync(folder, str(dest), pull=["out"])

    assert result.transferred == ["out/real.txt"]
    assert not (folder / "out/link").exists() and not (folder / "out/link").is_symlink()


@needs_tools
def test_a_pull_replaces_a_local_file_only_when_the_new_one_is_complete(shell, project, remote):
    folder = project({"out/result.xml": "old"})
    dest = Path(remote())
    put(dest, {"out/result.xml": "new"})

    shell.files.sync(folder, str(dest), pull=["out"])

    assert (folder / "out/result.xml").read_text() == "new"
    assert sorted(p.name for p in (folder / "out").iterdir()) == ["result.xml"]


class LyingTransport:
    """A Cube whose ``find`` lists files nobody asked for. ``pull`` must never be reached."""

    def __init__(self, listing: list[str]) -> None:
        self.listing = listing
        self.pulled: list[list[str]] = []
        self.commands: list[str] = []

    def exec(self, command, *, cwd=None, stdin=None):
        self.commands.append(command)
        return RunResult(stdout="".join(f"{p}\0" for p in self.listing), stderr="", exit_code=0)

    def push(self, remote_root, local_root, files):
        raise AssertionError("a pull sends nothing")

    def pull(self, remote_root, local_root, files):
        self.pulled.append(list(files))


def test_a_pull_refuses_files_the_cube_lists_that_are_not_under_a_requested_path(tmp_path):
    cube = LyingTransport(
        [
            "./out/result.xml",
            "./package.json",
            "./.pre-commit-config.yaml",
            "./.github/workflows/ci.yml",
        ]
    )

    with pytest.raises(SyncError, match=r"package\.json") as caught:
        sync_directory(cube, tmp_path, "app", pull=["out"])

    assert "not under any path you asked for" in str(caught.value)
    assert cube.pulled == [], "nothing is copied when the Cube lies about the list"
    assert not (tmp_path / "out").exists() and not (tmp_path / "package.json").exists()


@pytest.mark.parametrize(
    "lie",
    [
        "./out-evil/x",  # a sibling that only shares the prefix
        "./outer.txt",
        "./../etc/passwd",
        "/etc/passwd",
        "./out/../package.json",
        "./out/./x",
        "./out//x",
    ],
)
def test_a_listed_entry_is_an_error_unless_it_is_a_requested_path_or_cleanly_under_one(
    tmp_path, lie
):
    cube = LyingTransport(["./out/ok.txt", lie])

    with pytest.raises(SyncError, match="app|Cube listed"):
        sync_directory(cube, tmp_path, "app", pull=["out"])

    assert cube.pulled == []


def test_a_listing_that_names_exactly_the_requested_files_and_folders_is_accepted(tmp_path):
    cube = LyingTransport(["./out/a.txt", "./out/sub/b.txt", "./cov/lcov.info", "./single.txt"])

    result = sync_directory(cube, tmp_path, "app", pull=["out", "cov/lcov.info", "single.txt"])

    assert result.transferred == ["cov/lcov.info", "out/a.txt", "out/sub/b.txt", "single.txt"]
    assert cube.pulled == [result.transferred]


def test_a_forbidden_or_backslash_entry_under_a_requested_path_is_dropped_not_an_error(tmp_path):
    cube = LyingTransport(["./out/a.txt", "./out/.git/config", "./out/b\\c.txt", "./out/x:y.txt"])

    result = sync_directory(cube, tmp_path, "app", pull=["out"])

    assert result.transferred == ["out/a.txt"]


@pytest.mark.parametrize(
    "path",
    [
        ".git::$INDEX_ALLOCATION",
        ".git::$INDEX_ALLOCATION/config",
        "a/.git:stream",
        "out/report:1.xml",
        "C:",
        "GIT~2/config",
        "git~1",
        "NODE_M~1/pkg/x.js",
        "HUSKY~1/pre-commit",
        "VSCODE~1/tasks.json",
        "ENVRC~1",
        "node_m~12/x",
        "a/GIT~10/x",
    ],
)
def test_a_pull_path_with_a_colon_or_a_short_name_of_a_blocked_folder_is_refused(path):
    with pytest.raises(SyncError):
        assert_pull_path(path)


@pytest.mark.parametrize("path", ["gitignore", "out/git", "notes~1.txt", "my~backup/x", "results"])
def test_ordinary_names_are_not_mistaken_for_a_blocked_short_name(path):
    assert assert_pull_path(path) == path


def test_a_pattern_with_more_than_eight_double_stars_is_refused():
    compile_excludes(["**/" * 8 + "x"])
    with pytest.raises(ValueError, match="at most 8"):
        compile_excludes(["**/" * 9 + "x"])
    with pytest.raises(ValueError, match="at most 8"):
        compile_excludes(["a**b" * 9])


def test_the_patterns_together_are_capped_in_total_length():
    compile_excludes(["a" * 100] * 40)  # 4000 characters
    with pytest.raises(ValueError, match="4096 characters in all"):
        compile_excludes(["a" * 100] * 42)


@needs_tools
def test_the_pulled_file_is_opened_without_following_a_link(shell, project, remote, monkeypatch):
    seen: list[int] = []
    real_open = os.open

    def spy(path, flags, *args, **kwargs):
        if "krova-pull" in os.fspath(path):
            seen.append(flags)
        return real_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(os, "open", spy)
    folder = project({"a.txt": "A"})
    dest = Path(remote())
    put(dest, {"out/r.txt": "r"})

    shell.files.sync(folder, str(dest), pull=["out"])

    assert seen, "the pull wrote through os.open"
    assert all(flags & os.O_NOFOLLOW and flags & os.O_EXCL for flags in seen)


def test_a_link_that_appears_at_the_destination_while_the_file_is_being_written_is_not_followed(
    tmp_path,
):
    from krova.sync import _write_atomically

    victim = tmp_path / "victim.txt"
    victim.write_text("precious")
    path = tmp_path / "out.txt"

    def chunks():
        yield b"new"
        path.symlink_to(victim)  # another process swaps in a link mid-write
        yield b" data"

    with pytest.raises(SyncError, match="link"):
        _write_atomically(str(path), chunks())

    assert victim.read_text() == "precious"
    assert path.is_symlink()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["out.txt", "victim.txt"]


class _FailingProcess:
    """A ``cat`` on the Cube that prints half a file and then fails."""

    def __init__(self):
        from krova.shell import ExitStatus

        self.stdout = type("S", (), {"iter_bytes": lambda s: iter([b"half a fi"])})()
        self.stderr = type("S", (), {"iter_bytes": lambda s: iter([b"cat: disk error"])})()
        self._status = ExitStatus(exit_code=1, signal=None)

    def wait(self):
        return self._status

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return None


def test_a_failed_pull_leaves_the_existing_local_file_and_no_temp_file_behind(tmp_path):
    from krova.sync import ShellSyncTransport

    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "result.xml").write_text("precious")
    shell = type("Sh", (), {"spawn": lambda self, cmd, cwd=None: _FailingProcess()})()

    with pytest.raises(SyncError, match=r"Could not copy out/result\.xml back: cat: disk error"):
        ShellSyncTransport(shell).pull("/remote", str(tmp_path), ["out/result.xml"])

    assert (tmp_path / "out" / "result.xml").read_text() == "precious"
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == ["result.xml"]


@needs_git
def test_git_never_runs_a_program_named_in_the_folders_own_config(tmp_path):
    folder = tmp_path / "repo"
    folder.mkdir()
    (folder / "a.txt").write_text("a")
    git(folder, "init", "-q")
    git(folder, "add", "a.txt")
    marker = tmp_path / "hook-ran"
    hook = tmp_path / "hook.sh"
    hook.write_text(f'#!/bin/sh\ntouch "{marker}"\nprintf "\\0"\n')
    hook.chmod(0o755)
    git(folder, "config", "core.fsmonitor", str(hook))

    # Without the guard git would run the hook here: a repo you cloned can set it.
    local = list_local_files(folder, compile_excludes([]))

    assert local.files == ["a.txt"] and local.source == "git"
    assert not marker.exists()


@needs_tools
def test_a_local_folder_that_does_not_exist_is_a_clear_error(shell, tmp_path, remote):
    with pytest.raises(SyncError, match="does not exist"):
        shell.files.sync(tmp_path / "no-such-dir", remote())


@needs_tools
def test_a_local_path_that_is_a_file_is_refused(shell, project, remote):
    folder = project({"a.txt": "A"})

    with pytest.raises(SyncError, match="not a directory"):
        shell.files.sync(folder / "a.txt", remote())


@needs_tools
def test_an_empty_folder_succeeds_and_sends_nothing(shell, project, remote):
    result = shell.files.sync(project({}), remote())

    assert result.transferred == [] and result.unchanged == 0


@needs_tools
def test_a_failing_command_on_the_cube_is_a_sync_error_with_the_reason(shell, project, server):
    folder = project({"a.txt": "A"})
    blocker = server.home / "blocker"
    blocker.write_text("a file where the folder should go")

    with pytest.raises(SyncError, match=r"create .*blocker"):
        shell.files.sync(folder, str(blocker))


def test_a_sync_error_is_an_ssh_error():
    assert issubclass(SyncError, SshError)


# The spelling of the remote folder is only a preflight: ``cd`` follows a link, so the delete is
# checked again where it really lands (pushDirectory in the Node SDK).


@needs_tools
def test_delete_refuses_a_folder_that_is_a_link_to_the_login_directory(shell, project, server):
    (server.home / "keep.txt").write_text("K")
    (server.home / "app").symlink_to(server.home)
    folder = project({"a.txt": "A"})

    with pytest.raises(SyncError, match="login directory"):
        shell.files.sync(folder, str(server.home / "app"), delete=True)

    assert (server.home / "keep.txt").exists()
    assert not (server.home / "a.txt").exists(), "a refused delete changes nothing on the Cube"


@needs_tools
def test_delete_refuses_a_folder_that_is_a_link_to_a_system_folder(shell, project, server):
    # /usr is not writable by the test user and the refusal comes before anything is listed.
    (server.home / "sys").symlink_to("/usr")
    folder = project({"a.txt": "A"})

    with pytest.raises(SyncError, match="system folder"):
        shell.files.sync(folder, str(server.home / "sys"), delete=True)


@pytest.mark.parametrize(
    "target",
    [
        "/usr/bin",
        "/usr/sbin",
        "/usr/lib",
        "/usr/lib64",
        "/usr/lib32",
        "/usr/libx32",
        "/usr/libexec",
        "/usr/lib/systemd",
        "/usr/bin/x",
        "//usr//bin/",
        "/srv/../usr/lib",
        "/usr/local",
        "/usr/local/bin",
        "/usr/local/lib",
        "/usr/share",
        "/usr/include",
        "/usr/src",
        "/usr/games",
        "/var/lib",
        "/var/log",
        "/var/cache",
        "/var/spool",
        "/var/run",
        "/var/lock",
        "/run/lock",
        "/boot/efi",
        "/proc/1",
        "/sys/kernel",
        "/lib32",
        "/libx32",
        "/mnt",
        "/media",
        "/snap",
        "/lost+found",
    ],
)
def test_the_system_folders_under_usr_and_var_are_refused(target):
    with pytest.raises(SyncError, match="system folder"):
        assert_delete_target(target)


@pytest.mark.parametrize(
    "target",
    [
        "/opt",
        "/srv",
        "/usr/src/app",
        "/usr/share/nginx/html",
        "/usr/local/app",
        "/var/www/app",
        "/var/lib/myapp",
        "/opt/app",
        "/srv/app",
        "/mnt/data/app",
        "usr/bin",
        "lib",
    ],
)
def test_a_project_folder_beside_the_system_folders_is_allowed(target):
    assert_delete_target(target)


# On Ubuntu and Debian /bin, /sbin, /lib and /lib64 are links into /usr, so ``pwd -P`` answers
# with the /usr path. max_delete=0 keeps the test harmless if the guard ever lets one through.
@needs_tools
@pytest.mark.parametrize("target", ["/bin", "/sbin", "/lib", "/lib64"])
def test_delete_refuses_a_folder_that_is_a_link_into_usr(shell, project, server, target):
    if not Path(target).is_dir():
        pytest.skip(f"no {target} on this machine")
    link = server.home / f"link{target[1:]}"
    link.symlink_to(target)

    with pytest.raises(SyncError, match="system folder"):
        shell.files.sync(project({"a.txt": "A"}), str(link), delete=True, max_delete=0)
