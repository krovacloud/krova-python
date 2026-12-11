from __future__ import annotations

import re
import subprocess
import tomllib
from pathlib import Path

import pytest
import release_plan as rp

REPO_ROOT = Path(__file__).resolve().parent.parent
ZWSP = chr(0x200B)  # zero-width space


def never_released(tag):
    return False


class TestLatestReleaseTag:
    def test_picks_the_highest_version_by_number_not_text(self):
        assert rp.latest_release_tag(["v0.9.0", "v0.10.0", "v0.2.0"]) == "v0.10.0"

    def test_pre_release_tags_are_ignored(self):
        tags = ["v0.6.0", "v0.7.0rc1", "v1.0.0-beta.1", "v0.7.0a1", "v0.7.0.dev1"]
        assert rp.latest_release_tag(tags) == "v0.6.0"

    def test_only_pre_release_tags_means_no_release_yet(self):
        assert rp.latest_release_tag(["v0.7.0rc1"]) is None

    def test_tags_that_are_not_versions_are_ignored(self):
        assert rp.latest_release_tag(["v9", "vnext", "v1.0", "0.9.9", "v1.2.3.post1"]) is None

    def test_no_tags(self):
        assert rp.latest_release_tag([]) is None


class TestAffectsPackage:
    @pytest.mark.parametrize(
        "path",
        [
            "krova/client.py",
            "krova/_generated/models/cube.py",
            "krova/sandbox/krova-spec-v1.json",
            "pyproject.toml",
            "LICENSE",
        ],
    )
    def test_files_that_go_into_the_build(self, path):
        assert rp.affects_package(path) is True

    @pytest.mark.parametrize(
        "path",
        [
            "tests/test_cubes.py",
            "scripts/release_plan.py",
            ".github/workflows/release.yml",
            "docs/guide.md",
            "docs/README.md",
            # The README names the current release, so a release that counted it would make the
            # next README edit release again.
            "README.md",
            "CHANGELOG.md",
            "uv.lock",
            "openapi.json",
            "kroval/x.py",
        ],
    )
    def test_files_that_do_not(self, path):
        assert rp.affects_package(path) is False


class TestChooseVersion:
    def test_first_release_uses_the_pyproject_version(self):
        assert rp.choose_version("0.1.0", None, None)[0] == "0.1.0"
        assert rp.choose_version("0.1.0", None, [])[0] == "0.1.0"

    def test_pyproject_above_the_latest_tag_is_released_exactly(self):
        version, reason = rp.choose_version("0.7.0", "v0.6.0", [])
        assert version == "0.7.0"
        assert "v0.6.0" in reason

    def test_a_major_bump_by_hand_is_released_exactly(self):
        assert rp.choose_version("1.0.0", "v0.6.3", ["pyproject.toml"])[0] == "1.0.0"

    def test_package_change_with_pyproject_equal_to_the_tag_bumps_the_patch(self):
        assert rp.choose_version("0.6.0", "v0.6.0", ["krova/client.py"])[0] == "0.6.1"

    def test_pyproject_below_the_latest_tag_is_a_floor_and_the_tag_decides(self):
        assert rp.choose_version("0.6.0", "v0.7.2", ["krova/client.py"])[0] == "0.7.3"

    def test_the_patch_number_can_pass_nine(self):
        assert rp.choose_version("0.1.0", "v0.1.9", ["pyproject.toml"])[0] == "0.1.10"

    def test_no_package_change_releases_nothing(self):
        version, reason = rp.choose_version("0.6.0", "v0.6.0", ["tests/test_x.py", "docs/a.md"])
        assert version is None
        assert "v0.6.0" in reason

    def test_no_changes_at_all_releases_nothing(self):
        assert rp.choose_version("0.5.0", "v0.6.0", [])[0] is None

    def test_one_package_file_among_others_is_enough(self):
        files = ["tests/a.py", "scripts/b.py", "krova/cubes.py"]
        assert rp.choose_version("0.6.0", "v0.6.0", files)[0] == "0.6.1"

    def test_numeric_not_text_order_decides(self):
        assert rp.choose_version("0.9.0", "v0.10.0", ["pyproject.toml"])[0] == "0.10.1"
        assert rp.choose_version("0.10.0", "v0.9.0", [])[0] == "0.10.0"

    def test_a_pre_release_above_the_latest_final_is_released_exactly(self):
        assert rp.choose_version("0.8.0rc1", "v0.7.3", [])[0] == "0.8.0rc1"

    def test_a_pre_release_of_an_already_released_version_is_not_above_it(self):
        assert rp.choose_version("0.6.0rc1", "v0.6.0", ["pyproject.toml"])[0] == "0.6.1"
        assert rp.choose_version("0.6.0rc1", "v0.6.0", [])[0] is None

    def test_an_unsupported_pyproject_version_is_an_error(self):
        with pytest.raises(ValueError, match="version"):
            rp.choose_version("1.2.3.post1", "v0.6.0", [])


def main_push(
    floor="0.6.0", *, tags=("v0.6.0",), changed=("krova/client.py",), released=never_released
):
    return rp.plan_main_push(floor, tags=tags, changed_files=changed, release_exists=released)


class TestPlanMainPush:
    def test_a_package_change_is_released_and_the_workflow_creates_the_tag(self):
        result = main_push()
        assert result.release is True
        assert result.create_tag is True
        assert result.tag == "v0.6.1"
        assert result.version == "0.6.1"
        assert result.prerelease is False

    def test_a_hand_bump_above_the_latest_tag_is_released_even_with_no_changes(self):
        result = main_push("0.7.0", changed=())
        assert result.release is True
        assert result.tag == "v0.7.0"

    def test_after_the_hand_bump_the_next_merge_releases_the_next_patch(self):
        result = main_push("0.7.0", tags=("v0.6.0", "v0.7.0"))
        assert result.tag == "v0.7.1"

    def test_no_package_change_means_nothing_to_do(self):
        result = main_push(changed=("tests/test_a.py",))
        assert result.release is False
        assert result.create_tag is False
        assert "v0.6.0" in result.reason

    def test_first_release_with_no_tags(self):
        result = main_push("0.1.0", tags=(), changed=None)
        assert result.release is True
        assert result.tag == "v0.1.0"

    def test_a_pre_release_version_is_flagged(self):
        result = main_push("0.8.0rc1", changed=())
        assert result.release is True
        assert result.prerelease is True

    def test_a_pre_release_that_already_has_a_tag_is_not_released_again(self):
        result = main_push("0.8.0rc1", tags=("v0.6.0", "v0.8.0rc1"), changed=("krova/a.py",))
        assert result.release is False
        assert "v0.8.0rc1" in result.reason

    def test_an_existing_release_without_a_tag_means_nothing_to_do(self):
        result = main_push(released=lambda tag: tag == "v0.6.1")
        assert result.release is False
        assert "v0.6.1" in result.reason

    def test_an_unsupported_version_is_an_error(self):
        with pytest.raises(ValueError, match="version"):
            main_push("1.2")

    def test_tags_that_are_not_versions_are_ignored(self):
        assert main_push(tags=("v0.6.0", "vnext", "v9")).tag == "v0.6.1"

    def test_the_base_tags_decide_the_version_and_all_tags_decide_whether_it_is_taken(self):
        result = rp.plan_main_push(
            "0.6.0",
            tags=("v0.6.0", "v99.0.0", "v0.6.1"),
            base_tags=("v0.6.0",),
            changed_files=("krova/a.py",),
            release_exists=never_released,
        )
        assert result.release is False
        assert "v0.6.1" in result.reason


class TestPreReleaseThatCannotBeReleased:
    """A pre-release above the latest final tag is released once. After that every merge is a
    no-op until pyproject.toml is raised, so the plan says so out loud."""

    def test_an_already_tagged_pre_release_warns(self):
        result = main_push("0.8.0rc1", tags=("v0.6.0", "v0.8.0rc1"), changed=("krova/a.py",))
        assert result.release is False
        assert "0.8.0rc1" in result.warning
        assert "pre-release" in result.warning

    def test_an_already_released_pre_release_warns(self):
        result = main_push("0.8.0rc1", changed=(), released=lambda tag: tag == "v0.8.0rc1")
        assert result.release is False
        assert "0.8.0rc1" in result.warning

    def test_a_pre_release_that_is_about_to_be_released_does_not_warn(self):
        assert main_push("0.8.0rc1", changed=()).warning == ""

    def test_a_pre_release_below_the_latest_tag_does_not_block_anything_and_does_not_warn(self):
        result = main_push("0.6.0rc1", changed=("krova/a.py",))
        assert result.release is True
        assert result.warning == ""

    def test_a_plain_no_op_does_not_warn(self):
        assert main_push(changed=("tests/a.py",)).warning == ""

    def test_a_final_version_that_is_already_tagged_does_not_warn(self):
        assert main_push("0.7.0", tags=("v0.6.0", "v0.7.0"), changed=()).warning == ""


def tag_push(tag, *, release_exists=False, on_main=True):
    return rp.plan_pushed_tag(tag, release_exists=release_exists, on_main=on_main)


class TestPlanPushedTag:
    def test_a_tag_without_a_release_is_released_on_the_pushed_tag(self):
        result = tag_push("v0.2.0")
        assert result.release is True
        assert result.create_tag is False
        assert result.tag == "v0.2.0"
        assert result.version == "0.2.0"

    def test_a_tag_with_a_release_is_a_no_op(self):
        assert tag_push("v0.2.0", release_exists=True).release is False

    def test_the_tag_is_the_version_and_need_not_match_pyproject(self):
        assert tag_push("v3.4.5").version == "3.4.5"

    def test_a_pre_release_tag_is_flagged(self):
        assert tag_push("v0.3.0rc1").prerelease is True

    def test_a_tag_on_a_commit_that_is_not_on_main_releases_nothing(self):
        result = tag_push("v99.0.0", on_main=False)
        assert result.release is False
        assert result.create_tag is False
        assert "v99.0.0" in result.reason
        assert "main" in result.reason

    def test_the_main_check_comes_before_the_release_check(self):
        result = tag_push("v0.2.0", release_exists=True, on_main=False)
        assert "main" in result.reason

    @pytest.mark.parametrize("tag", ["0.2.0", "v1.2", "v1.2.3.post1", "vnext", "v"])
    def test_a_tag_that_is_not_a_version_is_an_error(self, tag):
        with pytest.raises(ValueError, match="version"):
            tag_push(tag)


class TestVersionFormat:
    @pytest.mark.parametrize(
        "version", ["0.3.0rc1", "0.3.0a1", "0.3.0b2", "0.3.0.dev1", "1.0.0-beta.1"]
    )
    def test_prerelease_versions_are_flagged(self, version):
        assert main_push(version, tags=(), changed=None).prerelease is True

    def test_plain_version_is_not_a_prerelease(self):
        assert main_push("10.20.30", changed=()).prerelease is False

    @pytest.mark.parametrize(
        "version", ["1.2", "v1.2.3", "1.2.3.post1", "1.2.3-1", "1.2.3-", "", "1.2.3 "]
    )
    def test_unsupported_versions_are_rejected(self, version):
        with pytest.raises(ValueError, match="version"):
            main_push(version)

    def test_the_version_in_this_repo_is_a_valid_floor(self):
        version = rp.read_version(REPO_ROOT / "pyproject.toml")
        assert main_push(version, tags=(), changed=None).tag == f"v{version}"


PYPROJECT = """\
[build-system]
requires = ["hatchling"]

[project]
name = "krova"
version = "0.6.0"
description = "version = 1"

[tool.other]
version = "9.9.9"
"""


class TestSetVersion:
    def test_rewrites_only_the_project_version(self):
        out = rp.set_version(PYPROJECT, "0.6.4")
        data = tomllib.loads(out)
        assert data["project"]["version"] == "0.6.4"
        assert data["tool"]["other"]["version"] == "9.9.9"
        assert data["project"]["description"] == "version = 1"

    def test_changes_nothing_else(self):
        out = rp.set_version(PYPROJECT, "0.6.4")
        assert out == PYPROJECT.replace('version = "0.6.0"', 'version = "0.6.4"')

    def test_keeps_a_pre_release_version(self):
        assert tomllib.loads(rp.set_version(PYPROJECT, "0.8.0rc1"))["project"]["version"] == (
            "0.8.0rc1"
        )

    def test_the_same_version_is_fine(self):
        assert rp.set_version(PYPROJECT, "0.6.0") == PYPROJECT

    def test_a_project_without_a_version_is_an_error(self):
        with pytest.raises(ValueError, match="no version"):
            rp.set_version('[project]\nname = "k"\n[tool.x]\nversion = "1.0.0"\n', "1.0.0")

    @pytest.mark.parametrize("version", ["", "v1.2.3", "1.2", '1.2.3"\nx = "y', "1.2.3.post1"])
    def test_an_unsupported_version_is_an_error_and_never_written(self, version):
        with pytest.raises(ValueError, match="version"):
            rp.set_version(PYPROJECT, version)

    def test_crlf_line_endings_are_kept(self):
        text = PYPROJECT.replace("\n", "\r\n")
        out = rp.set_version(text, "0.6.4")
        assert out == text.replace('version = "0.6.0"', 'version = "0.6.4"')
        assert tomllib.loads(out)["project"]["version"] == "0.6.4"

    def test_a_trailing_comment_on_the_version_line_is_kept(self):
        text = PYPROJECT.replace('version = "0.6.0"', 'version = "0.6.0"  # the floor')
        out = rp.set_version(text, "0.6.4")
        assert 'version = "0.6.4"  # the floor' in out
        assert tomllib.loads(out)["project"]["version"] == "0.6.4"

    def test_a_single_quoted_version_fails_closed(self):
        text = PYPROJECT.replace('version = "0.6.0"', "version = '0.6.0'")
        with pytest.raises(ValueError, match="no version"):
            rp.set_version(text, "0.6.4")

    def test_an_array_line_that_starts_with_a_bracket_is_not_a_table_header(self):
        text = (
            '[project]\nname = "k"\nkeywords = [\n    ["a", "b"],\n    ["c"]\n]\n'
            'version = "0.6.0"\n\n[tool.other]\nversion = "9.9.9"\n'
        )
        out = rp.set_version(text, "0.6.4")
        data = tomllib.loads(out)
        assert data["project"]["version"] == "0.6.4"
        assert data["tool"]["other"]["version"] == "9.9.9"
        assert data["project"]["keywords"] == [["a", "b"], ["c"]]

    def test_a_version_like_line_inside_a_multi_line_string_is_not_touched(self):
        text = (
            '[project]\nname = "k"\ndescription = """\nversion = "1.1.1"\n"""\nversion = "0.6.0"\n'
        )
        data = tomllib.loads(rp.set_version(text, "0.6.4"))
        assert data["project"]["version"] == "0.6.4"
        assert data["project"]["description"] == 'version = "1.1.1"\n'

    def test_an_earlier_table_with_the_same_version_text_is_not_the_one_rewritten(self):
        text = '[tool.other]\nversion = "0.6.0"\n\n[project]\nname = "k"\nversion = "0.6.0"\n'
        out = rp.set_version(text, "0.6.0")
        assert out == text
        out = rp.set_version(text, "0.6.1")
        assert tomllib.loads(out)["tool"]["other"]["version"] == "0.6.0"
        assert tomllib.loads(out)["project"]["version"] == "0.6.1"

    def test_a_dynamic_version_is_an_error(self):
        with pytest.raises(ValueError, match="no version"):
            rp.set_version('[project]\nname = "k"\ndynamic = ["version"]\n', "0.6.1")

    def test_works_on_the_real_pyproject(self):
        text = (REPO_ROOT / "pyproject.toml").read_text()
        data = tomllib.loads(rp.set_version(text, "12.34.56"))
        assert data["project"]["version"] == "12.34.56"
        assert data["project"]["name"] == "krova"
        assert data["build-system"]["build-backend"] == "hatchling.build"


class TestReleaseNotes:
    def test_lists_the_merged_pull_request_titles_as_plain_lines(self):
        notes = rp.release_notes(
            "krovacloud/krova-python",
            "v0.6.1",
            "v0.6.0",
            ["Fix the retry loop (#21)", "Add pause (#22)"],
        )
        assert "- Fix the retry loop (#21)\n- Add pause (#22)\n" in notes
        assert "Changes since v0.6.0:" in notes

    def test_leads_with_the_wheel_url_because_a_source_install_reports_the_floor(self):
        notes = rp.release_notes("krovacloud/krova-python", "v0.7.4", "v0.7.3", ["A (#1)"])
        wheel = (
            "https://github.com/krovacloud/krova-python/releases/download/v0.7.4/"
            "krova-0.7.4-py3-none-any.whl"
        )
        assert notes.startswith(f'Install the wheel: pip install "{wheel}"')
        assert "git+" not in notes
        assert "SHA256SUMS" in notes

    def test_the_wheel_name_uses_the_version_without_the_v(self):
        notes = rp.release_notes("o/r", "v1.0.0rc1", None, [])
        assert "/download/v1.0.0rc1/krova-1.0.0rc1-py3-none-any.whl" in notes

    def test_no_previous_release_has_no_change_list(self):
        notes = rp.release_notes("o/r", "v0.1.0", None, ["A (#1)"])
        assert "Changes" not in notes
        assert "A (#1)" not in notes

    def test_no_commits_has_no_change_list(self):
        assert "Changes" not in rp.release_notes("o/r", "v0.7.0", "v0.6.0", [])

    def test_blank_subjects_are_dropped(self):
        notes = rp.release_notes("o/r", "v0.6.1", "v0.6.0", ["", "  ", "A (#1)"])
        assert notes.count("\n- ") == 1

    @pytest.mark.parametrize(
        "title",
        [
            "Thanks @someone-1 for it (#3)",
            "Odd `tick then @someone-1",
            "Three ``` fence @someone-1 ``` @other",
            "Escaped \\`@someone-1`",
            "Backslash \\@someone-1",
            "Org mention @krovacloud/team",
            "(@someone-1)",
        ],
    )
    def test_no_title_can_leave_a_working_at_mention(self, title):
        notes = rp.release_notes("o/r", "v0.6.1", "v0.6.0", [title])
        listed = notes.split("Changes since v0.6.0:", 1)[1]
        # A mention needs "@" directly followed by a name character.
        assert re.search(r"@[A-Za-z0-9]", listed) is None
        assert f"@{ZWSP}" in listed

    def test_a_zero_width_space_is_the_only_change_to_the_title(self):
        notes = rp.release_notes("o/r", "v0.6.1", "v0.6.0", ["Thanks @someone-1 for it (#3)"])
        assert f"- Thanks @{ZWSP}someone-1 for it (#3)" in notes

    def test_every_at_sign_is_defused_so_there_is_no_context_that_matters(self):
        notes = rp.release_notes("o/r", "v0.6.1", "v0.6.0", ["Mail a@b.example and @c"])
        assert f"- Mail a@{ZWSP}b.example and @{ZWSP}c" in notes

    def test_notes_end_with_one_newline(self):
        assert rp.release_notes("o/r", "v0.6.1", "v0.6.0", ["A"]).endswith("A\n")


def test_read_version_reads_the_project_table(tmp_path):
    path = tmp_path / "pyproject.toml"
    path.write_text('[tool.x]\nversion = "9.9.9"\n\n[project]\nname = "k"\nversion = "1.4.2"\n')
    assert rp.read_version(path) == "1.4.2"


def completed(returncode=0, stdout="", stderr=""):
    return subprocess.CompletedProcess([], returncode, stdout, stderr)


class TestRemoteTags:
    def test_lists_the_v_tags_on_origin(self):
        def run(cmd, **kwargs):
            assert cmd == ["git", "ls-remote", "--tags", "origin", "refs/tags/v*"]
            return completed(stdout="abc\trefs/tags/v0.1.0\ndef\trefs/tags/v0.2.0\n")

        assert rp.remote_tags(run=run) == {"v0.1.0", "v0.2.0"}

    def test_annotated_tags_count_once(self):
        out = "abc\trefs/tags/v0.2.0\ndef\trefs/tags/v0.2.0^{}\n"
        assert rp.remote_tags(run=lambda cmd, **kw: completed(stdout=out)) == {"v0.2.0"}

    def test_empty_output_means_no_tags(self):
        assert rp.remote_tags(run=lambda cmd, **kw: completed()) == set()

    def test_a_ref_that_is_not_a_plain_tag_does_not_count(self):
        out = "abc\trefs/tags/old/refs/tags/v0.2.0\nabc\trefs/heads/v0.3.0\n"
        assert rp.remote_tags(run=lambda cmd, **kw: completed(stdout=out)) == set()

    def test_git_failure_is_an_error_not_an_empty_list(self):
        run = lambda cmd, **kw: completed(returncode=128, stderr="fatal: unable to access")  # noqa: E731
        with pytest.raises(RuntimeError, match="unable to access"):
            rp.remote_tags(run=run)


class TestReleaseExists:
    def test_found(self):
        run = lambda cmd, **kw: completed()  # noqa: E731
        assert rp.release_exists("v0.2.0", run=run) is True

    def test_not_found_is_false(self):
        run = lambda cmd, **kw: completed(returncode=1, stderr="release not found\n")  # noqa: E731
        assert rp.release_exists("v0.2.0", run=run) is False

    def test_any_other_failure_is_an_error_not_a_missing_release(self):
        run = lambda cmd, **kw: completed(returncode=1, stderr="HTTP 401: Bad credentials")  # noqa: E731
        with pytest.raises(RuntimeError, match="Bad credentials"):
            rp.release_exists("v0.2.0", run=run)


class TestMergedTags:
    def test_lists_the_v_tags_reachable_from_the_ref(self):
        def run(cmd, **kwargs):
            assert cmd == ["git", "tag", "--merged", "abc", "--list", "v*"]
            return completed(stdout="v0.6.0\nv0.7.0\n")

        assert rp.merged_tags("abc", run=run) == {"v0.6.0", "v0.7.0"}

    def test_a_failure_is_an_error_not_an_empty_list(self):
        run = lambda cmd, **kw: completed(returncode=128, stderr="fatal: malformed object name")  # noqa: E731
        with pytest.raises(RuntimeError, match="malformed object name"):
            rp.merged_tags("abc", run=run)


class TestIsAncestor:
    def test_yes(self):
        def run(cmd, **kwargs):
            assert cmd == ["git", "merge-base", "--is-ancestor", "abc", "origin/main"]
            return completed()

        assert rp.is_ancestor("abc", "origin/main", run=run) is True

    def test_no(self):
        assert rp.is_ancestor("abc", "origin/main", run=lambda cmd, **kw: completed(1)) is False

    def test_any_other_failure_is_an_error_not_a_no(self):
        run = lambda cmd, **kw: completed(returncode=128, stderr="fatal: Not a valid object name")  # noqa: E731
        with pytest.raises(RuntimeError, match="Not a valid object name"):
            rp.is_ancestor("abc", "origin/main", run=run)


class TestGitHelpers:
    def test_tag_commit_resolves_the_tag_to_a_commit(self):
        def run(cmd, **kwargs):
            assert cmd == ["git", "rev-parse", "--verify", "--quiet", "v0.6.0^{commit}"]
            return completed(stdout="abc123\n")

        assert rp.tag_commit("v0.6.0", run=run) == "abc123"

    def test_a_tag_that_is_not_in_the_checkout_is_an_error(self):
        run = lambda cmd, **kw: completed(returncode=1)  # noqa: E731
        with pytest.raises(RuntimeError, match="v0.6.0.*fetch-depth"):
            rp.tag_commit("v0.6.0", run=run)

    def test_changed_files_diffs_from_the_merge_base_and_splits_on_nul(self):
        def run(cmd, **kwargs):
            assert cmd == ["git", "diff", "--name-only", "--no-renames", "-z", "abc...HEAD"]
            return completed(stdout="krova/a.py\0tests/b.py\0odd name.md\0")

        assert rp.changed_files("abc", "HEAD", run=run) == [
            "krova/a.py",
            "tests/b.py",
            "odd name.md",
        ]

    def test_no_changes_is_an_empty_list(self):
        assert rp.changed_files("abc", "HEAD", run=lambda cmd, **kw: completed()) == []

    def test_a_failed_diff_is_an_error_not_an_empty_list(self):
        run = lambda cmd, **kw: completed(returncode=128, stderr="fatal: bad revision")  # noqa: E731
        with pytest.raises(RuntimeError, match="bad revision"):
            rp.changed_files("abc", "HEAD", run=run)

    def test_merged_subjects_come_from_the_first_parent_history(self):
        def run(cmd, **kwargs):
            assert cmd == ["git", "log", "--first-parent", "--format=%s", "abc..HEAD"]
            return completed(stdout="Add pause (#22)\nFix retry (#21)\n")

        assert rp.merged_subjects("abc", "HEAD", run=run) == ["Add pause (#22)", "Fix retry (#21)"]

    def test_a_failed_log_is_an_error(self):
        run = lambda cmd, **kw: completed(returncode=128, stderr="fatal: nope")  # noqa: E731
        with pytest.raises(RuntimeError, match="nope"):
            rp.merged_subjects("abc", "HEAD", run=run)


class TestMain:
    @staticmethod
    def write_pyproject(tmp_path, version):
        path = tmp_path / "pyproject.toml"
        path.write_text(f'[project]\nname = "krova"\nversion = "{version}"\n')
        return path

    @staticmethod
    def fake_run(*, tags=(), releases=(), changed=(), subjects=(), on_main=True, merged=None):
        def run(cmd, **kwargs):
            if cmd[:3] == ["git", "tag", "--merged"]:
                assert cmd[3:] == ["origin/main", "--list", "v*"]
                names = tags if merged is None else merged
                return completed(stdout="".join(f"{t}\n" for t in names))
            if cmd[:3] == ["git", "merge-base", "--is-ancestor"]:
                assert cmd[3:] == ["tagsha", "origin/main"]
                return completed(returncode=0 if on_main else 1)
            if cmd[:3] == ["git", "ls-remote", "--tags"]:
                return completed(stdout="".join(f"abc\trefs/tags/{t}\n" for t in tags))
            if cmd[:3] == ["gh", "release", "view"]:
                if cmd[3] in releases:
                    return completed()
                return completed(returncode=1, stderr="release not found")
            if cmd[:2] == ["git", "rev-parse"]:
                return completed(stdout="tagsha\n")
            if cmd[:2] == ["git", "diff"]:
                assert cmd[-1] == "tagsha...HEAD"
                return completed(stdout="".join(f"{name}\0" for name in changed))
            if cmd[:2] == ["git", "log"]:
                assert cmd[-1] == "tagsha..HEAD"
                return completed(stdout="".join(f"{s}\n" for s in subjects))
            raise AssertionError(f"unexpected command {cmd}")

        return run

    @staticmethod
    def parse(text):
        return dict(line.split("=", 1) for line in text.splitlines())

    def test_unchanged_package_prints_release_false(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.6.0")
        run = self.fake_run(tags=["v0.6.0"], changed=["tests/test_a.py"])
        assert rp.main(["--pyproject", str(pyproject)], run=run) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["release"] == "false"
        assert out["create_tag"] == "false"

    def test_package_change_prints_the_next_patch(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.6.0")
        run = self.fake_run(tags=["v0.5.0", "v0.6.0"], changed=["krova/cubes.py", "tests/a.py"])
        assert rp.main(["--pyproject", str(pyproject)], run=run) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["release"] == "true"
        assert out["create_tag"] == "true"
        assert out["tag"] == "v0.6.1"
        assert out["version"] == "0.6.1"
        assert out["prerelease"] == "false"

    def test_a_hand_bump_prints_exactly_that_version(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.7.0")
        run = self.fake_run(tags=["v0.6.0"])
        assert rp.main(["--pyproject", str(pyproject)], run=run) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["tag"] == "v0.7.0"
        assert out["release"] == "true"

    def test_a_first_release_needs_no_diff(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.1.0")
        assert rp.main(["--pyproject", str(pyproject)], run=self.fake_run()) == 0
        assert self.parse(capsys.readouterr().out)["tag"] == "v0.1.0"

    def test_the_head_option_is_what_gets_compared(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.6.0")
        run = self.fake_run(tags=["v0.6.0"], changed=["pyproject.toml"])
        assert rp.main(["--pyproject", str(pyproject), "--head", "HEAD"], run=run) == 0

    def test_notes_are_written_for_a_release(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.6.0")
        notes = tmp_path / "out" / "notes.md"
        run = self.fake_run(
            tags=["v0.6.0"], changed=["krova/a.py"], subjects=["Add pause (#22)", "Fix (#21)"]
        )
        argv = ["--pyproject", str(pyproject), "--notes-file", str(notes), "--repo", "o/r"]
        assert rp.main(argv, run=run) == 0
        text = notes.read_text()
        assert "Changes since v0.6.0:" in text
        assert "- Add pause (#22)\n- Fix (#21)\n" in text
        assert "github.com/o/r/releases/download/v0.6.1/krova-0.6.1-py3-none-any.whl" in text

    def test_no_notes_file_is_written_when_nothing_is_released(self, tmp_path):
        pyproject = self.write_pyproject(tmp_path, "0.6.0")
        notes = tmp_path / "notes.md"
        run = self.fake_run(tags=["v0.6.0"], changed=["docs/a.md"])
        argv = ["--pyproject", str(pyproject), "--notes-file", str(notes), "--repo", "o/r"]
        assert rp.main(argv, run=run) == 0
        assert not notes.exists()

    def test_notes_without_a_repo_is_an_error(self, tmp_path, capsys, monkeypatch):
        monkeypatch.delenv("GH_REPO", raising=False)
        pyproject = self.write_pyproject(tmp_path, "0.6.0")
        argv = ["--pyproject", str(pyproject), "--notes-file", str(tmp_path / "n.md")]
        assert rp.main(argv, run=self.fake_run(tags=["v0.6.0"])) == 1
        assert "repo" in capsys.readouterr().err

    def test_the_repo_falls_back_to_gh_repo(self, tmp_path, monkeypatch):
        monkeypatch.setenv("GH_REPO", "from/env")
        pyproject = self.write_pyproject(tmp_path, "0.6.0")
        notes = tmp_path / "notes.md"
        run = self.fake_run(tags=["v0.6.0"], changed=["krova/a.py"])
        assert rp.main(["--pyproject", str(pyproject), "--notes-file", str(notes)], run=run) == 0
        assert "github.com/from/env/releases/download/v0.6.1/" in notes.read_text()

    def test_pushed_tag_skips_the_tag_lookup_and_ignores_pyproject(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.3.0")
        argv = ["--pyproject", str(pyproject), "--pushed-tag", "v0.9.9"]
        assert rp.main(argv, run=self.fake_run()) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["release"] == "true"
        assert out["create_tag"] == "false"
        assert out["version"] == "0.9.9"

    def test_pushed_tag_notes_hold_the_install_line_only(self, tmp_path):
        pyproject = self.write_pyproject(tmp_path, "0.3.0")
        notes = tmp_path / "notes.md"
        argv = [
            "--pyproject",
            str(pyproject),
            "--pushed-tag",
            "v0.9.9",
            "--notes-file",
            str(notes),
            "--repo",
            "o/r",
        ]
        assert rp.main(argv, run=self.fake_run()) == 0
        assert "o/r/releases/download/v0.9.9/krova-0.9.9-py3-none-any.whl" in notes.read_text()
        assert "Changes" not in notes.read_text()

    def test_a_pushed_tag_that_is_not_on_main_releases_nothing_and_writes_no_notes(
        self, tmp_path, capsys
    ):
        pyproject = self.write_pyproject(tmp_path, "0.3.0")
        notes = tmp_path / "notes.md"
        argv = ["--pyproject", str(pyproject), "--pushed-tag", "v99.0.0"]
        argv += ["--notes-file", str(notes), "--repo", "o/r"]
        assert rp.main(argv, run=self.fake_run(on_main=False)) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["release"] == "false"
        assert "not on main" in out["reason"]
        assert not notes.exists()

    def test_the_main_ref_option_is_what_a_pushed_tag_is_checked_against(self, tmp_path):
        pyproject = self.write_pyproject(tmp_path, "0.3.0")
        seen = []

        def run(cmd, **kwargs):
            seen.append(cmd)
            if cmd[:2] == ["git", "rev-parse"]:
                return completed(stdout="tagsha\n")
            if cmd[:2] == ["gh", "release"]:
                return completed(returncode=1, stderr="release not found")
            return completed()

        argv = ["--pyproject", str(pyproject), "--pushed-tag", "v0.9.9", "--main-ref", "trunk"]
        assert rp.main(argv, run=run) == 0
        assert ["git", "merge-base", "--is-ancestor", "tagsha", "trunk"] in seen

    def test_a_stray_tag_that_is_not_in_the_history_is_not_the_base(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.6.0")
        run = self.fake_run(
            tags=["v0.6.0", "v99.0.0"], merged=["v0.6.0"], changed=["krova/a.py"]
        )
        assert rp.main(["--pyproject", str(pyproject)], run=run) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["tag"] == "v0.6.1"

    def test_a_pre_release_that_cannot_be_released_prints_a_warning(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.8.0rc1")
        run = self.fake_run(tags=["v0.7.0", "v0.8.0rc1"], changed=["krova/a.py"])
        assert rp.main(["--pyproject", str(pyproject)], run=run) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["release"] == "false"
        assert "0.8.0rc1" in out["warning"]

    def test_no_warning_is_the_empty_value(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.6.0")
        run = self.fake_run(tags=["v0.6.0"], changed=["krova/a.py"])
        assert rp.main(["--pyproject", str(pyproject)], run=run) == 0
        assert self.parse(capsys.readouterr().out)["warning"] == ""

    def test_pushed_tag_with_a_release_prints_release_false(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.3.0")
        argv = ["--pyproject", str(pyproject), "--pushed-tag", "v0.9.9"]
        assert rp.main(argv, run=self.fake_run(releases=["v0.9.9"])) == 0
        assert self.parse(capsys.readouterr().out)["release"] == "false"

    def test_a_pushed_tag_that_is_not_a_version_exits_non_zero(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.3.0")
        argv = ["--pyproject", str(pyproject), "--pushed-tag", "vnext"]
        assert rp.main(argv, run=self.fake_run()) == 1
        assert "version" in capsys.readouterr().err
