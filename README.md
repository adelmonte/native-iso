# native-iso

Builds native's ISOs from a package repo.

- `generic/`: a separate buildbot instance that builds the ISO's packages once, for plain x86-64. `setup.sh` makes it, `packages` lists the build files it takes from an existing tree, `extra/` holds the ones that tree lacks.
- `editions/`: what each ISO's live system has installed.
- `live/`: the initramfs script and files of the live system.
- `mkiso`: makes the ISO. UEFI only. Its tools come from the same repo; nothing is installed on the host.
- `vm/test`: installs from an ISO in a headless VM, unattended, and boots the result.

Status: written, not yet run. The console edition is the only one.
