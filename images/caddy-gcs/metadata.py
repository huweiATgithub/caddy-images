#!/usr/bin/env python3
"""Check the pinned GCS release and emit its immutable GHCR references."""
import hashlib
import json
import os
from pathlib import Path
import re

directory = Path(__file__).resolve().parent
root = directory.parents[1]
cfg = json.loads((directory / 'image.json').read_text())
version = cfg['caddy_version']
revision = cfg['build_revision']
owner = os.environ.get('GITHUB_REPOSITORY_OWNER', 'OWNER').lower()
if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', owner):
    raise ValueError('Invalid owner')
if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version) or cfg['platform'] != 'linux/amd64':
    raise ValueError('Expected stable Caddy on linux/amd64')
if type(revision) is not int or not 1 <= revision <= 999999:
    raise ValueError('Expected a positive build revision')
if cfg['plugin_module'] != 'github.com/hillgatehq/caddy-storage-gcs' or not re.fullmatch(
        r'[0-9a-f]{40}', cfg['plugin_revision']):
    raise ValueError('Pin the GCS module to a full commit')
for field, suffix in [('builder_image', 'builder-alpine'), ('runtime_image', 'alpine')]:
    prefix = f'caddy:{version}-{suffix}@sha256:'
    if not re.fullmatch(re.escape(prefix) + r'[0-9a-f]{64}', cfg[field]):
        raise ValueError(f'{field} must pin the matching official Caddy image')

dockerfile = (directory / 'Dockerfile').read_text().splitlines()
for key in ['caddy_version', 'plugin_module', 'plugin_revision', 'builder_image', 'runtime_image']:
    arg = 'BUILD_CADDY_VERSION' if key == 'caddy_version' else key.upper()
    if f'ARG {arg}={cfg[key]}' not in dockerfile:
        raise ValueError(f'{arg} in Dockerfile disagrees with image.json')

fingerprint = hashlib.sha256()
inputs = [*directory.glob('*'), root / '.github/workflows/caddy-gcs.yml',
          root / 'scripts/check-release.py']
for path in sorted(p for p in inputs if p.is_file()):
    fingerprint.update(str(path.relative_to(root)).encode() + b'\0' + path.read_bytes() + b'\0')

image = f'ghcr.io/{owner}/caddy-gcs'
release = f'{version}-r{revision}'
tags = [f'{image}:{release}']
if revision == 1:
    tags.append(f'{image}:{version}')
outputs = dict(image=image, release=release, tags=','.join(tags),
               fingerprint=fingerprint.hexdigest(), caddy_version=version,
               runtime_image=cfg['runtime_image'], plugin_revision=cfg['plugin_revision'])
text = ''.join(f'{key}={value}\n' for key, value in outputs.items())
print(text, end='')
if os.environ.get('GITHUB_OUTPUT'):
    with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
        out.write(text)
