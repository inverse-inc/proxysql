#!/usr/bin/env python3
"""Publish ProxySQL to a PacketFence release's existing Trixie repository.

The Pulp and Psono helpers are vendored from inverse-inc/packetfence so the
workflow can run from ProxySQL's checkout with the same publication safeguards.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from native import find
from published import identity, published
from pulp_publish import Pulp, publish


def pulp_credentials():
    psono = Path(__file__).resolve().parent / 'vendor' / 'psono.py'
    env = dict(os.environ, PSONO_API_KEY_ID=os.environ['PSONO_CI_API_KEY_ID'],
               PSONO_API_KEY_SECRET_KEY=os.environ['PSONO_CI_API_SECRET_KEY_HEX'])
    result = subprocess.run(
        [sys.executable, str(psono), '--secret_id', os.environ['PSONO_CI_PULP_PACKAGES_ID']],
        env=env, capture_output=True, text=True,
    )
    if result.returncode:
        raise RuntimeError('Could not read the Pulp credentials from Psono')
    entry = json.loads(result.stdout)
    credentials = []
    for field in ('username', 'password'):
        value = next((entry[key] for key in (f'website_password_{field}', f'application_password_{field}', field)
                      if entry.get(key)), None)
        if not value:
            raise ValueError(f'The Psono entry has no {field}')
        credentials.append(value)
    return credentials


def publish_trixie(client, release, packages):
    repository = find(client, 'deb', release, 'trixie')
    if not repository:
        raise ValueError(f'No active public Trixie repository for PacketFence {release}')
    pending = []
    for package in packages:
        fields = identity('deb', package)
        if published(client, 'deb', repository, fields):
            print(f'{repository} already serves {fields["package"]} {fields["version"]}', flush=True)
        else:
            pending.append(package)
    if pending:
        publish(client, 'deb', repository, pending, codename='trixie', component='trixie', release=release)
        print(f'Published {len(pending)} package(s) to {repository}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', required=True)
    parser.add_argument('packages', nargs='+', type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r'[0-9]+\.[0-9]+', args.release):
        parser.error('the release must use X.Y format')
    try:
        client = Pulp(os.environ['PF_PACKAGE_ORIGIN'], *pulp_credentials())
        publish_trixie(client, args.release, args.packages)
    except (KeyError, ValueError, RuntimeError, subprocess.SubprocessError, OSError) as error:
        sys.exit(f'Publish failed: {error}')


if __name__ == '__main__':
    main()
