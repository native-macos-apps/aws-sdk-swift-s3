"""Check the trimmed package and its Smithy build inputs from the SDK root."""
import argparse
import json
import shutil
import sys
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("manifest", type=Path)
parser.add_argument("--bundle-models", action="store_true",
                    help="Copy referenced Smithy models into the trimmed source tree")
args = parser.parse_args()
manifest = json.loads(args.manifest.read_text())
services = [t["name"] for t in manifest["targets"]
            if (t.get("path") or "").startswith("Sources/Services/")]
if services != ["AWSS3"]:
    sys.exit(f"Expected only AWSS3, found {services}")
if not any(p["name"] == "AWSS3" and p["targets"] == ["AWSS3"]
           for p in manifest["products"]):
    sys.exit("Missing AWSS3 product")

# SmithyCodeGeneratorPlugin uses a sibling model.json when modelPath is absent.
# Only Sources/ is shipped, so resolve upstream paths before leaving the checkout.
model_dir = Path("codegen/sdk-codegen/aws-models").resolve()
for settings in Path("Sources").rglob("swift-settings.json"):
    config = json.loads(settings.read_text())
    model = settings.with_name("model.json")
    if config.get("modelPath") is not None:
        source = Path(config["modelPath"]).resolve()
        if not args.bundle_models:
            sys.exit(f"{settings}: unbundled Smithy model {source}")
        if source.parent != model_dir or source.suffix != ".json" or not source.is_file():
            sys.exit(f"{settings}: invalid or missing Smithy model {source}")
        shutil.copyfile(source, model)
        del config["modelPath"]
        settings.write_text(json.dumps(config, indent=4) + "\n")
    if not model.is_file() or not json.loads(model.read_text()).get("shapes"):
        sys.exit(f"{settings}: missing or empty Smithy model {model}")
