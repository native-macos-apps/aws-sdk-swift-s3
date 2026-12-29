#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
version=${1:-}
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Usage: scripts/sync.sh X.Y.Z" >&2; exit 2; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
sdk=$tmp/aws-sdk-swift
git clone --depth 1 --branch "$version" --single-branch \
    https://github.com/awslabs/aws-sdk-swift.git "$sdk"
cd "$sdk"
revision=$(git rev-parse HEAD)
git show-ref --verify --quiet "refs/tags/$version"
if [[ -f scripts/trim-sdk.sh ]]; then
    bash scripts/trim-sdk.sh --service AWSS3 --yes
else
    # Older tags, including 1.6.112, predate trim-sdk.sh.
    smithy=$(/usr/libexec/PlistBuddy -c 'Print :clientRuntimeVersion' packageDependencies.plist)
    git clone --depth 1 --branch "$smithy" https://github.com/smithy-lang/smithy-swift.git ../smithy-swift
    find Sources/Services -mindepth 1 -maxdepth 1 -type d ! -name AWSS3 -exec rm -rf {} +
    (cd AWSSDKSwiftCLI
     swift run AWSSDKSwiftCLI generate-package-manifest ..
     swift run AWSSDKSwiftCLI generate-doc-index ..)
fi
[[ -d Sources/Services/AWSS3 && "$(ls Sources/Services)" == AWSS3 ]]
swift package dump-package > "$tmp/manifest.json"
python3 "$root/scripts/verify.py" "$tmp/manifest.json" --bundle-models
for file in Package.swift LICENSE NOTICE THIRD-PARTY-LICENSES; do
    test -f "$file"
done
rsync -a --delete Sources/ "$root/Sources/"
cp Package.swift LICENSE NOTICE THIRD-PARTY-LICENSES "$root/"
printf '%s\n%s\n' "$version" "$revision" > "$root/UPSTREAM"
