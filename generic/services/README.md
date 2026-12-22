# Service files to add to packages

init-sv service files for daemons whose packages have none. Each goes in the
directory of its package's build file, in `source` with its checksum, and is
installed by a line in `package()`; package-build makes the files for the
other inits from it.

```sh
install -Dm644 "$srcdir/NAME.toml" -t "$pkgdir/usr/lib/supervisor/"
```

| Package | Service | From |
|---|---|---|
| alsa-utils | alsa | a file in use on a machine, `alsactl(1)` |
| audit | auditd | upstream unit, `auditd(8)` |
| avahi | avahi-daemon | upstream unit, `avahi-daemon(8)` |
| bluez | bluetoothd | upstream unit, a file in use on a machine |
| device-mapper | dmeventd | `dmeventd(8)` |
| distcc | distccd | `distccd(1)` |
| dnscrypt-proxy | dnscrypt-proxy | a file in use on a machine |
| earlyoom | earlyoom | upstream unit, `--help` |
| hyperv | hv-kvp | `--help` |
| hyperv | hv-vss | `--help` |
| intel-lpmd | intel-lpmd | upstream unit, a file in use on a machine |
| krb5 | kadmind | `krb5kdc(8)`, `kadmind(8)` |
| krb5 | krb5kdc | `krb5kdc(8)`, `kadmind(8)` |
| lm_sensors | lm-sensors | upstream unit |
| nvidia-utils | nvidia-persistenced | `nvidia-persistenced(1)`, its D-Bus policy |
| nvidia-utils | nvidia-powerd | `nvidia-persistenced(1)`, its D-Bus policy |
| openldap | slapd | upstream unit, `slapd(8)` |
| pcsclite | pcscd | upstream unit and source |
| podman | podman | upstream unit, `podman-system-service(1)` |
| polkit | polkitd | upstream unit |
| process-priority-daemon | process-priority-daemon | a file in use on a machine |
| rsync | rsyncd | upstream unit |
| scx-scheds | scx | a file in use on a machine |
| scx-tools | scx_loader | upstream unit, a file in use on a machine |
| smartmontools | smartd | upstream unit, `smartd(8)` |
| tailscale | tailscaled | upstream unit, a file in use on a machine |
| thermald | thermald | upstream unit, a file in use on a machine |
| usbip | usbipd | `usbipd(8)` |
| util-linux | uuidd | upstream unit, `uuidd(8)` |

`iwd` has one in init-sv's examples; init-boot carries it for the other inits
until the iwd package has its own. That line goes then.

Without one: colord, flatpak's system helper and sysprofd (the message bus
starts them), debuginfod (needs to be told what to serve), kpropd,
avahi-dnsconfd, hv_fcopy_uio_daemon, healthd, and inetutils' servers (they want
an inetd).

## What native-tree's converter needs

To make these from the systemd units of an imported package:

- `ExecStart` with its specifiers and `$VARIABLES` filled in, `Type=notify`
  as `ready = "notify"` (only if the program is built with it: without
  libsystemd it never says so), `Type=dbus` as `dbus-ready BUSNAME`,
  `Type=forking` with `PIDFile`, better replaced by a foreground flag.
- `User`, `Group`, `EnvironmentFile`, `Restart`, `RestartSec`, `KillSignal`,
  `TimeoutStopSec` and `LimitNOFILE` have a key each. `RestartPreventExitStatus`
  and `SuccessExitStatus` are `give-up-codes`; `ExecReload=kill -HUP` is
  `reload-signal`.
- `RuntimeDirectory`, `StateDirectory` and the like have none: a tmpfiles.d
  line, or `install -d` before the program.
- `Requires`/`Wants`/`After` with systemd's names turned into ours
  (`network.target` is `network`, `dbus.socket` is `dbus`, `local-fs.target` is
  `early`), and the ones that only order systemd's own boot dropped.
- `Condition...`, sandboxing (`Protect...`, `Private...`, capabilities) and
  timers have no key: the converter has to name them for a person to look at.
