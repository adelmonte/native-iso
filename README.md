# native-iso

Builds native's ISOs from a package repo.

- `generic/`: a separate buildbot instance that builds the ISO's packages once, for plain x86-64. `setup.sh` makes it, `packages` lists the build files it takes from an existing tree, `extra/` holds the ones that tree lacks. `desktop.sh` adds the desktop, `refresh` takes newer build files in.
- `editions/`: what each ISO's live system has installed.
- `live/`: the initramfs script and files of the live system.
- `mkiso`: makes the ISO. UEFI only. Its tools come from the same repo; nothing is installed on the host.
- `vm/test`: installs from an ISO in a headless VM, unattended, and boots the result.
- `vm/desktop`: pictures of the desktop ISO, an install from it through the menu (`--install`), and pictures of what that made (`--installed`).

Both editions are built and run in a VM: see `vm/test` and `vm/desktop`.

## License

The scripts and files of this project are GPL-3.0-or-later (see LICENSE). Build files of other projects carry their own `license=`.
