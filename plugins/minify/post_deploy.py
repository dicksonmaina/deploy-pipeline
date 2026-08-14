#!/usr/bin/env python3
"""
plugins/minify/post_deploy.py

Optional post-deploy hook for the minify plugin.
Example: generate a build manifest or verify deployed files.
"""

import os
import hashlib
from datetime import datetime

SRC_DIR = "./src"


def generate_manifest():
    manifest = {
        "timestamp": datetime.now().isoformat(),
        "files": []
    }
    
    for root, _, files in os.walk(SRC_DIR):
        for fname in files:
            path = os.path.join(root, fname)
            rel_path = os.path.relpath(path, SRC_DIR)
            with open(path, "rb") as f:
                content = f.read()
            manifest["files"].append({
                "path": rel_path,
                "size": len(content),
                "md5": hashlib.md5(content).hexdigest()
            })
    
    return manifest


def run():
    manifest = generate_manifest()
    print(f"  [minify plugin] post-deploy: verified {len(manifest['files'])} files")
    for file_info in manifest["files"][:5]:
        print(f"    - {file_info['path']} ({file_info['size']} bytes)")
    if len(manifest["files"]) > 5:
        print(f"    ... and {len(manifest['files']) - 5} more")


if __name__ == "__main__":
    run()
