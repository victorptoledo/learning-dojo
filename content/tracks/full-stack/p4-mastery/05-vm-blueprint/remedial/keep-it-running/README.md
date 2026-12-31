# Keep It Running

Practice for *VM Blueprint*. On the old server, somebody started the program by hand as `root`, in a window that must never close. Do it right: with an Ansible playbook and a **systemd** service. Nothing runs here; the check reads your two files.

**`site.yml`** has one play for the group `web` with `become: true`. Every task has a name and uses only the modules below, with their full names. In this order:

1. `ansible.builtin.user`: the user `notes`, with `system: true` and the shell `/usr/sbin/nologin`. Nobody can log in as this user.
2. `ansible.builtin.file`: the folder `/opt/notes` (`state: directory`), the owner `root` and the mode `"0755"`: the program cannot change itself.
3. `ansible.builtin.copy`: `notes.js` to `/opt/notes/notes.js`, the owner `root`, the mode `"0644"`.
4. `ansible.builtin.template`: `notes.service.j2` to `/etc/systemd/system/notes.service`, the mode `"0644"`.
5. `ansible.builtin.service`: `notes` is `started` and `enabled`, so it is there again after a restart of the machine.

Tasks 3 and 4 **notify** the handler `restart notes`. It uses `ansible.builtin.systemd_service` with the name `notes`, `state: restarted` and `daemon_reload: true`: systemd must read the changed file again. A handler runs once at the end, and only when something changed.

Write the modes in quotes. Without them YAML reads `0644` as another number.

**`notes.service.j2`**:

| Section | Lines |
| --- | --- |
| `[Unit]` | a `Description`, and `After=network-online.target` |
| `[Service]` | `User=notes`, `ExecStart=/usr/bin/node /opt/notes/notes.js`, `Environment=PORT={{ notes_port }}`, `Restart=on-failure`, `NoNewPrivileges=true`, `ProtectSystem=strict` and `StateDirectory=notes` (the only place where it may write) |
| `[Install]` | `WantedBy=multi-user.target` |

`notes_port` is a variable of the play (`vars`) with the value `3000`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
