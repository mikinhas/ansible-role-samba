# ansible-role-samba

[![Lint](https://github.com/mikinhas/ansible-role-samba/actions/workflows/lint.yml/badge.svg)](https://github.com/mikinhas/ansible-role-samba/actions/workflows/lint.yml)

Ansible role to install and configure a Samba file server on Debian and Ubuntu.

## Installation

```bash
ansible-galaxy role install mikinhas.samba
```

## Features

- Samba installation, `smbd` and `nmbd` enabled and started
- `smb.conf` generated from variables (SMB2 minimum by default)
- Shares with their directory on disk (owner, group, mode)
- Unix users registered in the Samba password database

## Supported Platforms

- Ubuntu 24.04 (Noble)
- Ubuntu 26.04 (Resolute)
- Debian 13 (Trixie)

## Role Variables

### Packages and services

| Variable | Default | Description |
| --- | --- | --- |
| `samba_packages` | `[samba]` | Packages to install |
| `samba_apt_cache_valid_time` | `3600` | Max age of the apt cache before it is refreshed (seconds) |
| `samba_services` | `[smbd, nmbd]` | Services enabled, started and restarted on config change |
| `samba_config_path` | `/etc/samba/smb.conf` | Path of the generated configuration |
| `samba_group` | `sambashare` | Unix group created by the role, default group of users and shares |

### Global configuration

| Variable | Default | Description |
| --- | --- | --- |
| `samba_workgroup` | `WORKGROUP` | Workgroup |
| `samba_server_string` | `Samba Server %h` | Server description |
| `samba_log_file` | `/var/log/samba/log.%m` | Log file |
| `samba_max_log_size` | `1000` | Max log size (KiB) |
| `samba_log_level` | `1` | Log level |
| `samba_interfaces` | `[]` | Interfaces to listen on (all when empty) |
| `samba_bind_interfaces_only` | `false` | Only serve `samba_interfaces` (used when it is not empty) |
| `samba_security` | `user` | Security mode |
| `samba_encrypt_passwords` | `true` | Encrypted password negotiation |
| `samba_passdb_backend` | `tdbsam` | Password database backend |
| `samba_server_min_protocol` | `SMB2` | Minimum protocol accepted by the server |
| `samba_client_min_protocol` | `SMB2` | Minimum protocol used by client tools |
| `samba_client_max_protocol` | `SMB3` | Maximum protocol used by client tools |
| `samba_vfs_objects` | `[acl_xattr]` | VFS modules |
| `samba_map_acl_inherit` | `true` | Map ACL inheritance |
| `samba_store_dos_attributes` | `true` | Store DOS attributes in extended attributes |
| `samba_disable_netbios` | `false` | Disable NetBIOS |
| `samba_dns_proxy` | `false` | Resolve NetBIOS names through DNS |
| `samba_socket_options` | `TCP_NODELAY` | Socket options |
| `samba_blocking_locks` | `true` | Blocking locks |
| `samba_kernel_oplocks` | `true` | Kernel oplocks |
| `samba_oplocks` | `true` | Oplocks |
| `samba_level2_oplocks` | `true` | Level 2 oplocks |
| `samba_global_extra_options` | `{}` | Any other `[global]` parameter, as `name: value` |

### Shares

`samba_shares` is a list. The default is a single `shared` share in
`/srv/samba/shared`, writable by the members of `samba_group`.

| Key | Default | Description |
| --- | --- | --- |
| `name` | required | Share name |
| `path` | required | Directory, created by the role |
| `owner` | `root` | Owner of the directory |
| `group` | `samba_group` | Group of the directory |
| `mode` | `2770` | Mode of the directory (setgid keeps the group on new files) |
| `browseable` | `true` | Visible when browsing the server |
| `writable` | `false` | Allow writes |
| `guest_ok` | `false` | Allow access without password |
| `create_mask` | `0755` | Mask for new files |
| `directory_mask` | `0755` | Mask for new directories |
| `valid_users` | unset | Users or `@groups` allowed to connect |
| `force_user` | unset | Unix user used for all file operations |
| `force_group` | unset | Unix group used for all file operations |
| `read_only` | unset | Read-only share |
| `comment` | unset | Description |
| `extra_options` | `{}` | Any other share parameter, as `name: value` |

The defaults of `owner`, `group`, `mode`, `browseable`, `writable`, `guest_ok`,
`create_mask` and `directory_mask` can be changed for all shares with the
matching `samba_share_default_*` variable.

For a share where every member of a group can edit the files of the others,
set `force_group` with group-writable masks, as the default share does.

### Users

`samba_users` is a list, empty by default.

| Key | Default | Description |
| --- | --- | --- |
| `name` | required | Unix user, created if missing |
| `password` | required | Samba password |
| `groups` | `samba_group` | Groups the user is added to |
| `update_password` | `false` | Reset the Samba password on every run |

Samba keeps its own password database, separate from the Unix one. The
password is set when the user is first registered, then left untouched unless
`update_password` is `true`. Keep passwords in Ansible Vault.

## Usage

```yaml
- hosts: servers
  roles:
    - role: mikinhas.samba
      vars:
        samba_users:
          - name: alice
            password: "{{ vault_alice_samba_password }}"
        samba_shares:
          - name: documents
            path: /srv/samba/documents
            writable: true
            valid_users: "@sambashare"
            force_group: sambashare
            create_mask: "0660"
            directory_mask: "2770"
```

## Testing

Tests are run using Molecule with Vagrant (VirtualBox):

```bash
pip install -r requirements.txt
molecule test
```

## License

MIT

## Author

[mikinhas](https://github.com/mikinhas)
