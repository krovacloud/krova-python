"""``docker_host``: the ``ssh://`` URL and the ssh config entry Docker needs to reach a Cube's own
engine. Nothing is written to disk, and everything that lands in the config text is checked first,
so a hostile value from the API cannot add a line such as ``ProxyCommand``."""

from __future__ import annotations

import dataclasses

import pytest

from krova import (
    DockerHost,
    HostKey,
    SshError,
    SshInfo,
    build_docker_host,
    default_docker_alias,
    docker_host,
)

BLOB = "AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl"
RSA_BLOB = "AAAAB3NzaC1yc2EAAAADAQABAAABgQC7"


def info(**changes) -> SshInfo:
    base = SshInfo(
        host="203.0.113.7",
        port=2201,
        user="ubuntu",
        host_keys=[HostKey("ssh-ed25519", BLOB), HostKey("ssh-rsa", RSA_BLOB)],
    )
    return dataclasses.replace(base, **changes)


KNOWN = "/home/me/.config/krova/docker/known_hosts"


def test_the_returned_values():
    host = build_docker_host(info(), "cube-abc123", known_hosts_file=KNOWN)

    assert isinstance(host, DockerHost)
    assert host.alias == "krova-cube-abc123"
    assert host.url == "ssh://krova-cube-abc123"
    assert host.env == "DOCKER_HOST=ssh://krova-cube-abc123"
    assert host.ssh_config == (
        "Host krova-cube-abc123\n"
        "  HostName 203.0.113.7\n"
        "  Port 2201\n"
        "  User ubuntu\n"
        f'  UserKnownHostsFile "{KNOWN}"\n'
        "  StrictHostKeyChecking yes\n"
        "  ForwardAgent no\n"
    )
    assert host.known_hosts == (
        f"[203.0.113.7]:2201 ssh-ed25519 {BLOB}\n[203.0.113.7]:2201 ssh-rsa {RSA_BLOB}\n"
    )


def test_an_identity_file_adds_the_key_lines_and_stops_ssh_trying_other_keys():
    host = build_docker_host(
        info(), "c1", known_hosts_file=KNOWN, identity_file="/home/me/.ssh/krova key"
    )

    assert '  IdentityFile "/home/me/.ssh/krova key"\n  IdentitiesOnly yes\n' in host.ssh_config


def test_port_22_is_written_without_brackets():
    host = build_docker_host(info(port=22), "c1", known_hosts_file=KNOWN)

    assert host.known_hosts.startswith(f"203.0.113.7 ssh-ed25519 {BLOB}\n")
    assert "  Port 22\n" in host.ssh_config


def test_an_ipv6_address_and_a_dns_name_are_accepted():
    assert "HostName 2001:db8::1" in build_docker_host(
        info(host="2001:db8::1"), "c1", known_hosts_file=KNOWN
    ).ssh_config
    assert "HostName cube-1.krova.example" in build_docker_host(
        info(host="cube-1.krova.example"), "c1", known_hosts_file=KNOWN
    ).ssh_config


def test_the_alias_defaults_to_krova_and_the_cube_id_lowercased_and_slugged():
    assert default_docker_alias("Cube_ABC.123") == "krova-cube-abc-123"
    assert default_docker_alias("x" * 100) == "krova-" + "x" * 57


def test_a_custom_alias_is_used():
    host = build_docker_host(info(), "c1", known_hosts_file=KNOWN, alias="krova-build")

    assert host.url == "ssh://krova-build" and host.ssh_config.startswith("Host krova-build\n")


@pytest.mark.parametrize(
    "alias",
    [
        "build",  # an alias that does not start with krova- could shadow a real ssh host
        "prod",
        "github.com",
        "krova",
        "krova-",
        "Krova-x",
        "krova-X",
        "krova-a b",
        "krova-a\n",
        "krova-a\nProxyCommand evil",
        "krova-a*",
        "krova-a?b",
        "-krova-a",
        "krova-" + "a" * 58,
        "",
    ],
)
def test_a_custom_alias_must_start_with_krova_dash_and_be_plain(alias):
    with pytest.raises(ValueError, match="alias"):
        build_docker_host(info(), "c1", known_hosts_file=KNOWN, alias=alias)


@pytest.mark.parametrize(
    "path",
    [
        "",
        'a"b',
        "a\\b",
        "a%h",
        "a\nProxyCommand evil",
        "a\rb",
        "a\x00b",
        "a\x7fb",
        "x" * 4097,
    ],
)
def test_a_path_that_could_break_out_of_its_quotes_is_refused(path):
    with pytest.raises(ValueError, match="known_hosts_file"):
        build_docker_host(info(), "c1", known_hosts_file=path)
    with pytest.raises(ValueError, match="identity_file"):
        build_docker_host(info(), "c1", known_hosts_file=KNOWN, identity_file=path)


@pytest.mark.parametrize(
    "host",
    [
        "evil.example\n  ProxyCommand touch /tmp/pwned",
        "a b",
        "evil.example;id",
        "-oProxyCommand=evil",
        "fe80::1%eth0",
        "a%h",
        "",
        "host\n",
    ],
)
def test_a_hostile_host_from_the_api_is_refused(host):
    with pytest.raises(SshError) as caught:
        build_docker_host(info(host=host), "c1", known_hosts_file=KNOWN)

    assert "ProxyCommand" not in str(caught.value)


def test_a_cube_with_no_address_yet_is_refused_with_advice():
    with pytest.raises(SshError, match="no SSH address yet"):
        build_docker_host(info(host=None), "c1", known_hosts_file=KNOWN)


@pytest.mark.parametrize("user", ["", "a b", "a\nb", "root;id", "-oProxyCommand=x", "a" * 65])
def test_a_hostile_user_is_refused(user):
    with pytest.raises(SshError, match="user"):
        build_docker_host(info(user=user), "c1", known_hosts_file=KNOWN)


@pytest.mark.parametrize("port", [0, -1, 65536, 22.5, "22", True, None])
def test_a_port_that_is_not_a_port_number_is_refused(port):
    with pytest.raises(SshError, match="port"):
        build_docker_host(info(port=port), "c1", known_hosts_file=KNOWN)


@pytest.mark.parametrize(
    "key",
    [
        HostKey("ssh-ed25519", "AAAA\nProxyCommand evil"),
        HostKey("ssh-ed25519", "AAAA AAAA"),
        HostKey("ssh-ed25519", ""),
        HostKey("ssh-ed25519\n#", BLOB),
        HostKey("Ssh Ed", BLOB),
        HostKey("", BLOB),
    ],
)
def test_a_host_key_that_is_not_in_the_expected_form_is_refused_and_not_echoed(key):
    with pytest.raises(SshError, match="host key") as caught:
        build_docker_host(info(host_keys=[key]), "c1", known_hosts_file=KNOWN)

    assert "ProxyCommand" not in str(caught.value)


def test_a_cube_with_no_host_key_is_refused_because_there_is_nothing_to_pin():
    with pytest.raises(SshError, match="nothing to pin"):
        build_docker_host(info(host_keys=[]), "c1", known_hosts_file=KNOWN)


def test_the_output_never_holds_an_unchecked_line():
    host = build_docker_host(info(), "c1", known_hosts_file=KNOWN, identity_file="/k")

    lines = host.ssh_config.splitlines()
    assert lines[0] == "Host krova-c1"
    assert all(line.startswith("  ") for line in lines[1:])
    assert {line.split()[0] for line in lines[1:]} == {
        "HostName",
        "Port",
        "User",
        "IdentityFile",
        "IdentitiesOnly",
        "UserKnownHostsFile",
        "StrictHostKeyChecking",
        "ForwardAgent",
    }


def test_the_engine_on_a_cube_never_gets_your_ssh_agent():
    host = build_docker_host(info(), "c1", known_hosts_file=KNOWN)

    assert "  ForwardAgent no\n" in host.ssh_config
    assert "ForwardAgent yes" not in host.ssh_config


def test_docker_host_takes_a_cube_and_reads_its_ssh_info():
    class FakeCube:
        id = "cube-77"

        def __init__(self):
            self.asked = 0

        def ssh(self):
            self.asked += 1
            return info()

    cube = FakeCube()

    host = docker_host(cube, known_hosts_file=KNOWN)

    assert cube.asked == 1
    assert host.url == "ssh://krova-cube-77"
    assert host.known_hosts.startswith("[203.0.113.7]:2201 ssh-ed25519 ")
