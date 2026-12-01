"""Check that a protected standalone build does not ship loose assets or private files."""

import argparse
import os
from pathlib import Path
import re
from zipfile import ZipFile

from doku2d.config import ProjectConfig
from doku2d.core.asset_pack import MARKER


def check_distribution(config, *, fixture=None):
    distribution = config.output / f'{config.app_id}.dist'
    assets = distribution / config.assets.relative_to(config.root)
    pack_name = f'{config.app_id}.dpk'
    reader = '_doku2d_assets.pyd' if os.name == 'nt' else '_doku2d_assets.so'
    expected = {MARKER, pack_name, reader}
    actual = {path.name for path in assets.iterdir()}
    unexpected = sorted(actual - expected)
    if unexpected:
        raise ValueError(f'Unexpected files in protected asset directory: {", ".join(unexpected)}')
    missing = sorted(name for name in expected if not (assets / name).is_file())
    if missing:
        raise ValueError(f'Missing protected asset files: {", ".join(missing)}')
    if (assets / MARKER).read_text(encoding='utf-8').strip() != pack_name:
        raise ValueError(f'{MARKER} does not point to {pack_name}')

    forbidden = {'doku2d_pack_key.h', 'asset-reader'}
    if fixture is not None:
        forbidden.add(fixture.casefold())
    for path in distribution.rglob('*'):
        if path.name.casefold() in forbidden:
            raise ValueError(f'Private build file or loose asset in distribution: {path.relative_to(distribution)}')

    with ZipFile(assets / pack_name) as archive:
        names = archive.namelist()
        if names.count('index') != 1 or len(names) < 2 or any(
            name != 'index' and re.fullmatch(r'[0-9a-f]{16}', name) is None for name in names
        ):
            raise ValueError(f'Unexpected archive entries in {pack_name}: {names}')
    print(f'Protected distribution checked: {distribution}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--fixture', help='Name of a test asset that must never appear loose in the distribution')
    args = parser.parse_args()
    check_distribution(ProjectConfig.load(args.project), fixture=args.fixture)
