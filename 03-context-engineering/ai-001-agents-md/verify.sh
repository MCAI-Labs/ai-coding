#!/bin/sh
# Run with sh. Optionally pass a local MoteMQ checkout containing the pinned commit.
set -eu
cd_here=$(CDPATH='' cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
rev=76953bc4342d74faf73415010164ef3747ddb71d
file=crates/mqtt-protocol/src/lib.rs
if [ "$#" -eq 1 ]; then
    git -C "$1" show "$rev:$file" > "$tmp/lib.rs"
elif [ "$#" -eq 0 ]; then
    curl -fsSL --max-time 30 --retry 1 -H "Accept: application/vnd.github.raw+json" "https://api.github.com/repos/byx-darwin/motemq/contents/$file?ref=$rev" -o "$tmp/lib.rs"
else
    echo 'Usage: sh verify.sh [motemq-directory]' >&2
    exit 2
fi
if command -v sha256sum >/dev/null; then
    digest=$(sha256sum < "$tmp/lib.rs")
else
    digest=$(shasum -a 256 < "$tmp/lib.rs")
fi
if [ "${digest%% *}" != 80b7a36a825d2d159df492d7df45a44f8c8fc00e70fab7948cdbbb88c346db82 ]; then
    echo 'Source SHA-256 mismatch' >&2
    exit 1
fi
sed -n '25,27p' "$tmp/lib.rs" > "$tmp/topic.rs"
cp "$cd_here/cases.rs" "$tmp/cases.rs"
rustc --edition=2021 --test "$tmp/cases.rs" -o "$tmp/check"
"$tmp/check" --test-threads=1
