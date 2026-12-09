"""Fetch only manifest-pinned public source files and verify Git blob hashes.
No installation, credentials, upstream setup scripts or model calls are used.
"""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

p=argparse.ArgumentParser()
p.add_argument('--source-dir',type=Path,required=True)
args=p.parse_args()
manifest=json.loads(Path(__file__).with_name('sources.json').read_text())
args.source_dir.mkdir(parents=True,exist_ok=True)
for row in manifest['sources']:
    url=f"https://raw.githubusercontent.com/{row['repo']}/{row['commit']}/{row['path']}"
    with urlopen(url,timeout=30) as response:
        data=response.read(1_000_001)
    if len(data)>1_000_000:
        raise ValueError('Unexpected oversized source')
    digest=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if digest!=row['git_blob_sha']:
        raise ValueError(f"Integrity mismatch: {row['path']}")
    destination=args.source_dir/row['local_name']
    destination.write_bytes(data)
    print(destination.name,digest)
