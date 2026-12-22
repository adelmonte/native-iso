#!/bin/bash
# Set up a separate buildbot instance that builds the ISOs' packages once, for
# plain x86-64. Run as root on a build host:
#   setup.sh DIR SEED_TREE SEED_REPO SEED_KEY
#   DIR        new directory for everything (tree, repo, chroot, logs)
#   SEED_TREE  a tree the build files are copied from
#   SEED_REPO  a repo directory this host can run: the first build room comes from it
#   SEED_KEY   the public key that repo is signed with
# Nothing outside DIR is written, except the system user `buildbot` if missing.
set -euo pipefail
(( $# == 4 )) || { sed -n '2,10p' "$0"; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
dir=$1 seed_tree=$2 seed_repo=$3 seed_key=$4
[[ ! -e $dir/buildbot.toml ]] || { echo "$dir is already set up"; exit 1; }
mkdir -p "$dir/data/tree" "$dir/data/repo/native-generic"

cat > "$dir/buildbot.toml" <<TOML
data_dir = "$dir/data"
native = "/usr/bin/native"
repo_name = "native-generic"
march = "x86-64"
rust_target_cpu = "x86-64"
goamd64 = "v1"
host_can_run_target = true
parallel_builds = 2
makeflags = "-j6"
max_load = 14.0
package_ids_start = 3200000
chroot_base = "native-base-devel"
tree_history = false
sign = true
# one pass over versions already built elsewhere: no staging
toolchain = []
always_stage = []

[chroot_native]
# the build room has its own keyring (both repos' keys)
never = ["*systemd*", "native-keyring"]
stand_in = { systemd = [], native-keyring = [] }
prefer = ["rust"]
repos = [
  { name = "native-generic", server = "file://$dir/data/repo/native-generic" },
  { name = "$(basename "$seed_repo")", server = "file://$seed_repo" },
]
TOML

add() { # DIR of one package
  local n=${1##*/} t="$dir/data/tree/${1##*/}"
  rm -rf "$t"; cp -r "$1" "$t"
  touch "$t/SETTINGS"
  # no per-CPU settings; tests ran when these versions were first built
  sed -i -E '/^(policy|march|rust_cpu|host_only|tests|jobs|update_days|nvchecker_generated|release_check_generated)\b/d' "$t/SETTINGS"
  { echo 'policy = "manual"'; echo 'tests = false'; } | cat - "$t/SETTINGS" > "$t/.s" && mv "$t/.s" "$t/SETTINGS"
}
while read -r p; do
  [[ -z $p || $p = \#* ]] && continue
  [[ -d $seed_tree/$p ]] || { echo "not in the seed tree: $p"; continue; }
  add "$seed_tree/$p"
done < "$here/packages"
for d in "$here"/extra/*/; do add "${d%/}"; done
chown -R root:root "$dir/data/tree"

install -dm700 "$dir/data/gnupg-signing"
gpg --homedir "$dir/data/gnupg-signing" --batch --quiet --import "$seed_key"
BUILDBOT_CONFIG="$dir/buildbot.toml" buildbot init
# the source-signing public keys the seed's buildbot already has, newer subkeys included
[[ ! -d $seed_tree/../gnupg-build ]] || { cp "$seed_tree/../gnupg-build/pubring.kbx" "$dir/data/gnupg-build/"; chown --reference="$dir/data/gnupg-build" "$dir/data/gnupg-build/pubring.kbx"; }

# The keyring package carries this repo's key, not the seed's.
k="$dir/data/tree/native-keyring"
cp "$dir/data/repo/native-generic/native-generic.asc" "$k/buildbot-key.txt"
sed -i "s/^sha256sums=.*/sha256sums=('$(sha256sum "$k/buildbot-key.txt" | cut -d' ' -f1)')/" "$k/package.build"
echo "ready: BUILDBOT_CONFIG=$dir/buildbot.toml buildbot build"
