# aws-sdk-swift-s3

A SwiftPM distribution of the [AWS SDK for Swift](https://github.com/awslabs/aws-sdk-swift)
with AWSS3 as its only public service client. The original runtime modules,
internal credential clients, Smithy and AWS CRT dependencies remain in place.
This package is maintained independently of AWS.

## Use from SwiftPM

```swift
// Package dependencies
.package(url: "https://github.com/native-macos-apps/aws-sdk-swift-s3.git", from: "1.6.112")

// Target dependencies
.product(name: "AWSS3", package: "aws-sdk-swift-s3")
```

Continue to use `import AWSS3`. Avoid resolving the full SDK in the same
dependency graph because its runtime modules have identical names.

## Releases

Each tag matches an upstream version. UPSTREAM records the version and commit.
The initial 1.6.112 snapshot was generated from the S3 and Core directories
with the upstream manifest and doc generators. The daily Sync AWSS3 workflow
checks the latest stable numeric tag. Run it manually on main with a version
to select a specific release. Existing tags are skipped. The publish job
requires permission to push main and new tags atomically.

To reproduce a release, use a clean checkout on macOS with Xcode and Python 3.
The sync command replaces the generated Sources tree and package files.

```sh
scripts/sync.sh 1.6.112
swift package dump-package > /tmp/aws-s3-manifest.json
python3 scripts/verify.py /tmp/aws-s3-manifest.json
swift build --target AWSS3
swift test --filter DataExtensionTests
```

For targets using Smithy code generation, sync copies the referenced model
next to `swift-settings.json` as `model.json` and removes the external
`modelPath`. Both inputs travel with the target in the published Sources tree.

The sync script runs the upstream development utility `scripts/trim-sdk.sh`
when available. Older tags use their own Swift CLI generators after removing
other public service directories. CI checks the service list and builds the
client. The runtime smoke tests do not contact S3 or validate live transfers.

Upstream source is distributed under Apache-2.0. See LICENSE, NOTICE and
THIRD-PARTY-LICENSES.
