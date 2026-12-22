#!/bin/bash
# Add the desktop's build files to an instance made by setup.sh, when no build runs:
#   desktop.sh DIR SEED_TREE
set -euo pipefail
(( $# == 2 )) || { sed -n '2,3p' "$0"; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
dir=$1 seed_tree=$2
source "$here/add"
add_list "$here/packages-desktop"
for d in "$here"/extra-desktop/*/; do add "${d%/}"; done
"$here/widen" "$dir/data/tree"
chown -R root:root "$dir/data/tree"
echo "added; now: BUILDBOT_CONFIG=$dir/buildbot.toml buildbot build"
