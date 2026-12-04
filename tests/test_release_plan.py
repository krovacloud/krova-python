from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
import release_plan as rp

REPO_ROOT = Path(__file__).resolve().parent.parent


def main_push(version="0.2.0", *, tag_exists=False, release_exists=False, tags=()):
    return rp.plan(
        version,
        pushed_tag=None,
        tag_exists=tag_exists,
        release_exists=release_exists,
        tags=tags,
    )


def tag_push(pushed_tag, version="0.2.0", *, release_exists=False):
    return rp.plan(
        version, pushed_tag=pushed_tag, tag_exists=True, release_exists=release_exists
    )


class TestPlanOnPushToMain:
    def test_new_version_is_released_and_the_workflow_creates_the_tag(self):
        result = main_push("0.3.0")
        assert result.release is True
        assert result.create_tag is True
        assert result.tag == "v0.3.0"
        assert result.version == "0.3.0"
        assert result.prerelease is False

    def test_existing_tag_means_nothing_to_do(self):
        result = main_push(tag_exists=True)
        assert result.release is False
        assert "v0.2.0" in result.reason

    def test_existing_release_without_a_tag_means_nothing_to_do(self):
        assert main_push(release_exists=True).release is False

    def test_a_skipped_plan_never_asks_for_a_tag(self):
        assert main_push(tag_exists=True).create_tag is False


class TestNeverReleasesAnOlderVersion:
    """Re-running CI on an old main commit must not publish an old version as the latest."""

    def test_version_below_the_highest_tag_is_not_released(self):
        result = main_push("0.1.5", tags=["v0.1.0", "v0.2.0", "v0.1.2"])
        assert result.release is False
        assert result.create_tag is False
        assert "v0.2.0" in result.reason

    def test_numeric_not_text_order_decides(self):
        assert main_push("0.9.0", tags=["v0.10.0"]).release is False
        assert main_push("0.10.0", tags=["v0.9.0"]).release is True

    def test_version_above_the_highest_tag_is_released(self):
        assert main_push("0.2.1", tags=["v0.2.0", "v0.1.2"]).release is True

    def test_prerelease_of_an_already_released_version_is_not_released(self):
        assert main_push("0.3.0rc1", tags=["v0.3.0"]).release is False

    def test_final_after_its_prerelease_is_released(self):
        assert main_push("0.3.0", tags=["v0.3.0rc1"]).release is True

    def test_prerelease_after_an_earlier_prerelease_of_the_same_version_is_released(self):
        assert main_push("0.3.0rc2", tags=["v0.3.0rc1"]).release is True

    def test_tags_that_are_not_versions_are_ignored(self):
        assert main_push("0.2.1", tags=["v9", "vnext", "v1.0"]).release is True


class TestPlanOnPushedTag:
    def test_matching_tag_without_a_release_is_released_on_the_pushed_tag(self):
        result = tag_push("v0.2.0")
        assert result.release is True
        assert result.create_tag is False
        assert result.tag == "v0.2.0"

    def test_matching_tag_with_a_release_is_a_no_op(self):
        assert tag_push("v0.2.0", release_exists=True).release is False

    def test_tag_that_disagrees_with_pyproject_is_an_error(self):
        with pytest.raises(ValueError, match="does not match"):
            tag_push("v0.2.1", version="0.2.0")


class TestVersionFormat:
    @pytest.mark.parametrize(
        "version", ["0.3.0rc1", "0.3.0a1", "0.3.0b2", "0.3.0.dev1", "1.0.0-beta.1"]
    )
    def test_prerelease_versions_are_flagged(self, version):
        assert main_push(version).prerelease is True

    def test_plain_version_is_not_a_prerelease(self):
        assert main_push("10.20.30").prerelease is False

    @pytest.mark.parametrize(
        "version", ["1.2", "v1.2.3", "1.2.3.post1", "1.2.3-1", "1.2.3-", "", "1.2.3 "]
    )
    def test_unsupported_versions_are_rejected(self, version):
        with pytest.raises(ValueError, match="version"):
            main_push(version)

    def test_the_version_in_this_repo_can_be_released(self):
        version = rp.read_version(REPO_ROOT / "pyproject.toml")
        assert main_push(version).tag == f"v{version}"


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


class TestMain:
    @staticmethod
    def write_pyproject(tmp_path, version):
        path = tmp_path / "pyproject.toml"
        path.write_text(f'[project]\nname = "krova"\nversion = "{version}"\n')
        return path

    @staticmethod
    def fake_run(*, tags=(), releases=()):
        def run(cmd, **kwargs):
            if cmd[:3] == ["git", "ls-remote", "--tags"]:
                return completed(stdout="".join(f"abc\trefs/tags/{t}\n" for t in tags))
            if cmd[:3] == ["gh", "release", "view"]:
                if cmd[3] in releases:
                    return completed()
                return completed(returncode=1, stderr="release not found")
            raise AssertionError(f"unexpected command {cmd}")

        return run

    @staticmethod
    def parse(text):
        return dict(line.split("=", 1) for line in text.splitlines())

    def test_unchanged_version_prints_release_false(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.2.0")
        run = self.fake_run(tags=["v0.2.0"], releases=["v0.2.0"])
        assert rp.main(["--pyproject", str(pyproject)], run=run) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["release"] == "false"
        assert out["tag"] == "v0.2.0"

    def test_bumped_version_prints_the_release_plan(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.3.0")
        run = self.fake_run(tags=["v0.2.0"], releases=["v0.2.0"])
        assert rp.main(["--pyproject", str(pyproject)], run=run) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["release"] == "true"
        assert out["create_tag"] == "true"
        assert out["tag"] == "v0.3.0"
        assert out["version"] == "0.3.0"
        assert out["prerelease"] == "false"

    def test_version_older_than_an_existing_tag_prints_release_false(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.1.5")
        run = self.fake_run(tags=["v0.1.2", "v0.2.0"], releases=["v0.2.0"])
        assert rp.main(["--pyproject", str(pyproject)], run=run) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["release"] == "false"
        assert out["create_tag"] == "false"

    def test_pushed_tag_skips_the_tag_lookup(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.3.0")
        run = self.fake_run()
        argv = ["--pyproject", str(pyproject), "--pushed-tag", "v0.3.0"]
        assert rp.main(argv, run=run) == 0
        out = self.parse(capsys.readouterr().out)
        assert out["release"] == "true"
        assert out["create_tag"] == "false"

    def test_mismatched_pushed_tag_exits_non_zero(self, tmp_path, capsys):
        pyproject = self.write_pyproject(tmp_path, "0.3.0")
        argv = ["--pyproject", str(pyproject), "--pushed-tag", "v0.3.1"]
        assert rp.main(argv, run=self.fake_run()) == 1
        assert "does not match" in capsys.readouterr().err
