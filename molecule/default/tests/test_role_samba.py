"""Testinfra tests for ansible-role-samba."""

import pytest


# Package

def test_samba_is_installed(host):
    """Verify that samba is installed."""
    package = host.package("samba")
    assert package.is_installed


# Users and groups

def test_samba_group_exists(host):
    """Verify that the sambashare group exists."""
    assert host.group("sambashare").exists


def test_samba_user_exists(host):
    """Verify that a user from samba_users is created in its group."""
    user = host.user("molecule-test")
    assert user.exists
    assert "sambashare" in user.groups


def test_samba_user_is_registered(host):
    """Verify that the user is registered in the samba password database."""
    result = host.run("sudo pdbedit -L -u molecule-test")
    assert result.rc == 0
    assert "molecule-test" in result.stdout


# Shares (samba_shares)

def test_share_directory_exists(host):
    """Verify that the shared directory is created with the default ownership.

    The directory (and the parents created with it) is only reachable by
    root and the sambashare group, so it has to be inspected as root.
    """
    with host.sudo():
        directory = host.file("/srv/samba/shared")
        assert directory.exists
        assert directory.is_directory
        assert directory.user == "root"
        assert directory.group == "sambashare"
        assert directory.mode == 0o2770


# Configuration

def test_smb_conf_exists(host):
    """Verify that smb.conf is deployed."""
    config = host.file("/etc/samba/smb.conf")
    assert config.exists
    assert config.is_file
    assert config.user == "root"
    assert config.group == "root"
    assert config.mode == 0o644


def test_smb_conf_global_content(host):
    """Verify the global section of smb.conf."""
    content = host.file("/etc/samba/smb.conf").content_string

    assert "[global]" in content
    assert "workgroup = WORKGROUP" in content
    assert "security = user" in content
    assert "server min protocol = SMB2" in content
    assert "vfs objects = acl_xattr" in content
    assert "dns proxy = no" in content
    assert "deadtime = 15" in content


def test_smb_conf_share_content(host):
    """Verify that the share is declared in smb.conf."""
    content = host.file("/etc/samba/smb.conf").content_string

    assert "[shared]" in content
    assert "path = /srv/samba/shared" in content
    assert "writable = yes" in content
    assert "guest ok = no" in content
    assert "valid users = @sambashare" in content
    assert "force group = sambashare" in content
    assert "create mask = 0660" in content
    assert "hide dot files = yes" in content
    assert "comment = Molecule test share" in content


def test_smb_conf_is_valid(host):
    """Verify that smb.conf is accepted by testparm and exposes the share."""
    result = host.run("sudo testparm -s")
    assert result.rc == 0
    assert "[shared]" in result.stdout


# Services

@pytest.mark.parametrize("name", ["smbd", "nmbd"])
def test_samba_services_are_running(host, name):
    """Verify that samba services are running and enabled."""
    service = host.service(name)
    assert service.is_running
    assert service.is_enabled


@pytest.mark.parametrize("port", [139, 445])
def test_samba_ports_are_listening(host, port):
    """Verify that smbd listens on the SMB ports."""
    assert host.socket(f"tcp://0.0.0.0:{port}").is_listening


# Share access

def test_share_login_and_write(host):
    """Verify that a samba user can log in to the share and write a file."""
    result = host.run(
        "smbclient //localhost/shared -U molecule-test%molecule-password "
        "-c 'put /etc/hostname molecule-test.txt; ls'"
    )
    assert result.rc == 0, result.stdout + result.stderr
    assert "molecule-test.txt" in result.stdout

    with host.sudo():
        written = host.file("/srv/samba/shared/molecule-test.txt")
        assert written.exists
        assert written.user == "molecule-test"
        assert written.group == "sambashare"
        # Group-writable, so other members of the group can edit it.
        assert written.mode & 0o060 == 0o060


def test_share_rejects_wrong_password(host):
    """Verify that a wrong password is refused."""
    result = host.run(
        "smbclient //localhost/shared -U molecule-test%wrong-password -c 'ls'"
    )
    assert result.rc != 0
    assert "NT_STATUS_LOGON_FAILURE" in result.stdout + result.stderr
