import base64
import hashlib
import json
import shutil
import subprocess
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SITE = Path('/site')
MIRROR = Path('/mirror')
ARCH = 'https://archive.archlinux.org/repos'


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def fetch(url, path, digest, *options):
    cache = Path('/cache') / digest
    algorithm = 'sha256' if len(digest) == 64 else 'sha1'
    if not cache.exists():
        run('curl', '-fsSL', '--retry', '4', '--proto', '=https',
            *options, '-o', cache, url)
    with cache.open('rb') as stream:
        actual = hashlib.file_digest(stream, algorithm).hexdigest()
    if actual != digest:
        cache.unlink()
        raise ValueError(f'{url}: expected {digest}, got {actual}')
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(cache, path)


def base(repository, digest):
    # The 2014-07-25 schema 1 manifest repeats its only layer.
    auth = 'https://auth.docker.io/token?service=registry.docker.io'
    scope = f'repository:{repository}:pull'
    token = json.loads(run('curl', '-fsS', f'{auth}&scope={scope}'))['token']
    url = f'https://registry-1.docker.io/v2/{repository}/blobs/sha256:'
    fetch(url + digest, Path('base.tar.gz'), digest,
          '-H', f'Authorization: Bearer {token}')
    Path('/arch').mkdir()
    run('tar', '-xzf', 'base.tar.gz', '--exclude=dev/*', '-C', '/arch')
    fetch('https://archive.debian.org/debian/pool/main/f/faketime/'
          'libfaketime_0.9.7-3_amd64.deb', Path('clock.deb'),
          '8bd396800da4e5ae05ef6ba9f4bacb4094c69d7299ba046422991bf0807c744e')
    run('dpkg-deb', '-x', 'clock.deb', 'clock')
    MIRROR.mkdir()
    shutil.copyfile('clock/usr/lib/x86_64-linux-gnu/faketime/'
                    'libfaketime.so.1', MIRROR / 'clock.so')


def packages():
    for line in Path('arch.lock').read_text().splitlines():
        if ' ' not in line:
            date = line
            index = {}
            continue
        name, value = line.split()
        if name.endswith('.db'):
            directory = f'{date}/{name[:-3]}/os/x86_64'
            path = MIRROR / directory / name
            fetch(f'{ARCH}/{directory}/{name}', path, value)
            with tarfile.open(path) as db:
                for item in db:
                    if not item.name.endswith('/desc'):
                        continue
                    fields = db.extractfile(item).read().decode().splitlines()

                    def field(key):
                        return fields[fields.index('%' + key + '%') + 1]

                    key = field('NAME'), field('VERSION')
                    index[key] = (directory, field('FILENAME'),
                                  field('SHA256SUM'))
        else:
            directory, filename, digest = index[name, value]
            relative = f'{directory}/{filename}'
            yield f'{ARCH}/{relative}', MIRROR / relative, digest


def checkout(repo, tag, commit, path):
    run('git', 'clone', '-q', '--depth=1', '-b', tag,
        f'https://github.com/{repo}.git', path)
    if run('git', '-C', path, 'rev-parse', 'HEAD') != commit:
        raise ValueError(f'{repo} tag {tag} moved')


def npm():
    roots = {'bootstrap': SITE / 'bootstrap.git', 'jquery': SITE / 'jquery',
             'global': SITE}
    modules = {}
    for line in Path('npm.lock').read_text().splitlines():
        depth = len(line) - len(line.lstrip())
        if not depth:
            parents = [roots[line]]
            continue
        version, checksum = line.split()
        name, number = version.split('@')
        parents = parents[:depth]
        target = parents[-1] / 'node_modules' / name
        parents.append(target)
        digest = base64.b64decode(checksum).hex()
        url = f'https://registry.npmjs.org/{name}/-/{name}-{number}.tgz'
        modules.setdefault((url, digest), []).append(target)

    def install(entry):
        (url, digest), paths = entry
        tarball = Path('npm') / digest
        fetch(url, tarball, digest)
        for path in paths:
            path.mkdir(parents=True, exist_ok=True)
            run('tar', 'xzf', tarball, '--warning=no-unknown-keyword',
                '--strip-components=1', '-C', path)

    with ThreadPoolExecutor() as pool:
        list(pool.map(install, modules.items()))


def download(item):
    fetch(*item)


base('diethack/archlinux',
     '6fb924451488f9d8f678995a65efe220b925dccbf273c914017aabe27cb31694')
with ThreadPoolExecutor() as pool:
    list(pool.map(download, packages()))
checkout('twbs/bootstrap', 'v3.3.4',
         'a10eb60bc0b07b747fa0c4ebd8821eb7307bd07f', SITE / 'bootstrap.git')
npm()
checkout('diethack/diethack', '1.0.0',
         '2fa40270efc30264f648fc36bc6b1d8342c4e0a3', SITE / 'diethack.git')
fetch('https://www.ars.usda.gov/SP2UserFiles/Place/80400525/Data/'
      'SR27/dnload/sr27asc.zip',
      SITE / 'diethack.git/pkg/archlinux/sr27asc.zip',
      'd2794d838b9ba2e9e002633f036cbf5c7ac05814b147ce7fc02a4b1d52c789bd')
