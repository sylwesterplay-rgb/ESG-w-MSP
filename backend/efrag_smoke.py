"""Offline, public-sample-only EFRAG 2.0.1 acceptance runner. Not a web API."""
import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

RELEASE = "2.0.1"
COMMIT = "01d6c0ed05151a982a6a91641424c3feb4c681a1"
SAMPLE = "VS-Digital-Template-Sample-2.0.1.xlsx"
SAMPLE_BLOB = "4858a23402b0373a79fe04b9bb0be7a0e08a9ed9"
SAMPLE_SIZE = 775949


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_sample(path):
    if path.name != SAMPLE or path.stat().st_size != SAMPLE_SIZE:
        raise ValueError("Only the exact official public sample is accepted")
    raw = path.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if blob != SAMPLE_BLOB:
        raise ValueError("Public sample identity mismatch")


def verify_packages(manifest, directory):
    """Manifest must be reviewed independently; do not generate or approve hashes here."""
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("release") != RELEASE or data.get("review_status") != "APPROVED":
        raise ValueError("Taxonomy manifest is not approved for this release")
    entries = data.get("packages")
    if not isinstance(entries, list) or not entries:
        raise ValueError("No approved taxonomy packages")
    paths = []
    for item in entries:
        name, digest = item["name"], item["sha256"]
        if not re.fullmatch(r"[A-Za-z0-9._-]+\.zip", name) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError("Invalid taxonomy manifest entry")
        path = directory / name
        if path.is_symlink() or path in paths or not path.is_file() or sha256(path) != digest:
            raise ValueError("Taxonomy package missing, duplicated or hash mismatch")
        paths.append(path)
    return paths


def validate_result(result):
    """The upstream CLI process exit code by itself does not attest validation."""
    required = {"taxonomy", "workbook", "report", "xbrlJsonOutput", "package", "xbrlJson"}
    done = {str(section.stage) for section in result.sections if not section.isSkipped and not section.hasErrors()}
    return bool(result.conversionSuccessful and result.isXbrlValid and not result.hasErrors() and required <= done)


def verify_checkout(root):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True, timeout=15).strip()
    if git("rev-parse", "HEAD") != COMMIT or git("status", "--porcelain", "--untracked-files=no"):
        raise ValueError("Converter checkout must match the pinned clean commit")
    if importlib.metadata.version("EFRAG-DigitalTemplateToXBRL-Converter") != RELEASE:
        raise ValueError("Installed converter version mismatch")


def run(root, sample, manifest, packages):
    verify_sample(sample)
    taxonomy = verify_packages(manifest, packages)
    verify_checkout(root)
    spec = importlib.util.spec_from_file_location("efrag_cli", root / "scripts/parse-and-ixbrl.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with TemporaryDirectory(prefix="esg360-public-smoke-") as temp:
        output = Path(temp) / "report"
        argv = [str(sample), str(output), "--offline", "--json", "--taxonomy-packages", *map(str, taxonomy)]
        args = module.createArgParser().parse_args(argv)
        # Match upstream parseArgs package validation (without changing process argv).
        args.taxonomy_packages = module.validateTaxonomyPackages(args.taxonomy_packages, module.createArgParser())
        result, _ = module.doConversion(args)
        if not validate_result(result):
            raise ValueError("Conversion or XBRL validation not successful")
        artifacts = {p.name: {"bytes": p.stat().st_size, "sha256": sha256(p)} for p in output.iterdir() if p.is_file()}
        if not all(any(name.lower().endswith(suffixes) and value["bytes"] > 0 for name, value in artifacts.items()) for suffixes in [(".html", ".xhtml"), (".zip", ".xbri"), (".json",)]):
            raise ValueError("Missing expected report artifacts")
        return {"status": "PASS_PUBLIC_SAMPLE_ONLY", "release": RELEASE, "commit": COMMIT,
                "sample_blob_sha1": SAMPLE_BLOB, "taxonomy_manifest_sha256": sha256(manifest),
                "run_id": result.conversionId, "artifacts": artifacts, "production": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "sample", "manifest", "packages"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    try:
        receipt = run(*(getattr(args, name).resolve() for name in ("checkout", "sample", "manifest", "packages")))
    except Exception as exc:
        print(json.dumps({"status": "HOLD", "error": str(exc), "production": False}), file=sys.stderr)
        return 2
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
