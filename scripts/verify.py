"""Check the public service surface of the generated Swift package."""
import json
import sys
from pathlib import Path

manifest = json.loads(Path(sys.argv[1]).read_text())
services = [t["name"] for t in manifest["targets"]
            if (t.get("path") or "").startswith("Sources/Services/")]
if services != ["AWSS3"]:
    sys.exit(f"Expected only AWSS3, found {services}")
if not any(p["name"] == "AWSS3" and p["targets"] == ["AWSS3"]
           for p in manifest["products"]):
    sys.exit("Missing AWSS3 product")
