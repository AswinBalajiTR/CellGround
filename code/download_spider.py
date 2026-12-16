#!/usr/bin/env python3
"""Download and extract the complete SPIDER-breast dataset."""

import argparse
import json
import os
import re
import shutil
import tarfile
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download


REPO_ID = "histai/SPIDER-breast"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
PART_PATTERN = re.compile(r"spider-breast\.tar\.(\d+)$")


class SplitArchive:
    """Present ordered tar parts as one readable stream without joining them on disk."""

    def __init__(self, parts):
        self.parts = iter(parts)
        self.current = None

    def read(self, size):
        chunks = []
        remaining = size
        while remaining:
            if self.current is None:
                try:
                    self.current = next(self.parts).open("rb")
                except StopIteration:
                    break
            chunk = self.current.read(remaining)
            if chunk:
                chunks.append(chunk)
                remaining -= len(chunk)
            else:
                self.current.close()
                self.current = None
        return b"".join(chunks)

    def close(self):
        if self.current is not None:
            self.current.close()


def archive_parts(source):
    numbered = []
    for path in source.iterdir():
        match = PART_PATTERN.fullmatch(path.name)
        if match:
            numbered.append((int(match.group(1)), path))
    numbered.sort()
    if not numbered or [number for number, _ in numbered] != list(range(len(numbered))):
        raise RuntimeError("Missing or out-of-order spider-breast.tar.* parts")
    parts = [path for _, path in numbered]
    if any(not path.is_file() or path.stat().st_size == 0 for path in parts):
        raise RuntimeError("An archive part is empty or missing")
    return parts


def extract(parts, destination):
    stream = SplitArchive(parts)
    extracted = 0
    try:
        with tarfile.open(fileobj=stream, mode="r|") as archive:
            for member in archive:
                relative = Path(member.name)
                if relative.is_absolute() or ".." in relative.parts:
                    raise RuntimeError(f"Unsafe archive path: {member.name}")
                target = destination / relative
                if member.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                elif member.isfile():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    temporary = target.with_name(target.name + ".spider-partial")
                    try:
                        with archive.extractfile(member) as source_file, temporary.open("wb") as output:
                            shutil.copyfileobj(source_file, output, length=1024 * 1024)
                        os.replace(temporary, target)
                    finally:
                        temporary.unlink(missing_ok=True)
                    extracted += 1
                    if extracted % 10000 == 0:
                        print(f"Extracted {extracted} files", flush=True)
                else:
                    raise RuntimeError(f"Unsupported archive entry: {member.name}")
    finally:
        stream.close()
    print(f"Extracted {extracted} files", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=PROJECT_ROOT / "data" / "spider")
    args = parser.parse_args()
    destination = args.destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    source = destination / "source"
    dataset = destination / "SPIDER-breast"
    marker = destination / ".extraction_complete.json"

    print(f"Checking {REPO_ID} revision", flush=True)
    revision = HfApi().dataset_info(REPO_ID).sha
    print(f"Downloading complete repository revision {revision} to {source}", flush=True)
    snapshot_download(repo_id=REPO_ID, repo_type="dataset", revision=revision,
                      local_dir=source, max_workers=4)
    parts = archive_parts(source)
    print(f"Found {len(parts)} archive parts", flush=True)

    if marker.exists():
        try:
            if json.loads(marker.read_text()).get("revision") == revision and \
                    (dataset / "images").is_dir() and (dataset / "metadata.json").is_file():
                print("This revision is already extracted", flush=True)
                return
        except (OSError, ValueError):
            pass

    print(f"Extracting into {destination}", flush=True)
    extract(parts, destination)
    if not (dataset / "images").is_dir() or not (dataset / "metadata.json").is_file():
        raise RuntimeError("Extraction finished, but images/ or metadata.json is missing")
    temporary_marker = marker.with_suffix(".tmp")
    temporary_marker.write_text(json.dumps({"repo": REPO_ID, "revision": revision,
                                           "parts": len(parts)}, indent=2) + "\n")
    os.replace(temporary_marker, marker)
    print(f"Complete: {destination}", flush=True)


if __name__ == "__main__":
    main()
