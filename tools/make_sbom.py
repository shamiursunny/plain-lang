"""Write the Plain application SBOM in CycloneDX 1.5 format.

Run from the repository root with: python tools/make_sbom.py
The project is proprietary; do not label it with an SPDX licence identifier.
"""
import hashlib
import json
import os
import sys
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import plain

source_path = os.path.join(ROOT, "plain.py")
with open(source_path, "rb") as source_file:
    digest = hashlib.sha256(source_file.read()).hexdigest()

sbom = {
    "bomFormat": "CycloneDX",
    "specVersion": "1.5",
    "version": 1,
    "serialNumber": "urn:uuid:" + str(
        uuid.uuid5(uuid.NAMESPACE_URL, "plain-lang/%s/%s" % (plain.__version__, digest))
    ),
    "metadata": {
        "component": {
            "type": "application",
            "name": "plain-lang",
            "version": plain.__version__,
            "licenses": [{"license": {"name": "Proprietary, All Rights Reserved"}}],
            "hashes": [{"alg": "SHA-256", "content": digest}],
            "description": "Plain: a Python-powered domain-specific language for business data jobs",
        },
        "tools": [{"name": "tools/make_sbom.py"}],
    },
    "components": [],
    "dependencies": [{"ref": "plain-lang", "dependsOn": []}],
    "properties": [
        {"name": "runtime", "value": "Python standard library only (Python 3.8 or newer)"},
        {"name": "third-party-runtime-dependencies", "value": "none"},
        {"name": "build-system", "value": "setuptools (declared in pyproject.toml)"},
        {"name": "sbom-scope", "value": "Plain application and declared runtime dependencies; Python and operating-system components are outside this file"},
    ],
}

output_path = os.path.join(ROOT, "sbom.cdx.json")
with open(output_path, "w", encoding="utf-8") as output_file:
    json.dump(sbom, output_file, indent=2)
    output_file.write("\n")
print("sbom.cdx.json written for Plain", plain.__version__)
