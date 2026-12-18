#!/usr/bin/env python3
"""Check staged or incoming Git objects without printing their contents."""
import os, re, subprocess, sys
from pathlib import PurePosixPath

def git(*args):
    return subprocess.check_output(['git', *args])

secret = re.compile(rb'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{30,}|(?:sk|rk)_live_[A-Za-z0-9]{16,}|AKIA[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{20,}|sk-proj-[A-Za-z0-9_-]{35,}')
def forbidden(path):
    name = path.name.lower()
    return ((name == '.env' or name.startswith('.env.') or name.endswith('.env'))
            and not name.endswith(('.example','.sample','.template'))) or (
            name.endswith(('.p8','.p12','.pfx','.jks','.keystore','.key','.mobileprovision')) or
            name in ('id_rsa','id_ed25519','credentials.json','.npmrc.local') or
            any(x in path.parts for x in ('node_modules','.next','DerivedData','Intermediate','.gradle','dist','coverage')))

def scan(*args):
    bad = False
    items = git('diff','--raw','--no-abbrev','-z','--no-renames','--diff-filter=ACMT',*args,'--').split(b'\0')
    for meta, raw in zip(items[::2],items[1::2]):
        path = PurePosixPath(os.fsdecode(raw))
        _, mode, _, oid, status = meta.split()
        if mode == b'160000':
            continue
        if forbidden(path):
            reason = 'protected path'
        elif int(git('cat-file','-s',oid)) > 10*1024*1024:
            reason = 'over 10 MiB, use approved asset storage or Git LFS'
        elif secret.search(git('cat-file','blob',oid)):
            reason = 'possible credential'
        else:
            continue
        print(f'{reason} in {str(path)!r}',file=sys.stderr)
        bad = True
    return bad

def push(remote):
    bad = False
    for line in sys.stdin:
        local, tip, target, old = line.split()
        if not target.startswith('refs/heads/') or not tip.strip('0'):
            continue
        if old.strip('0') and subprocess.call(['git','merge-base','--is-ancestor',old,tip]):
            sys.exit('Non-fast-forward or unknown remote base. Fetch and reconcile first.')
        args = [tip,'^'+old] if old.strip('0') else [tip,'--not','--remotes='+remote]
        commits = git('rev-list',*args).decode().splitlines()
        for rev in commits:
            parents = git('rev-list','--parents','-1',rev).decode().split()
            base = parents[1] if len(parents)>1 else subprocess.check_output(['git','hash-object','-t','tree','--stdin'],input=b'').decode().strip()
            bad |= scan(base,rev)
    return bad

if __name__ == '__main__':
    if sys.argv[1:2] == ['push']:
        sys.exit(push(sys.argv[2]))
    sys.exit(scan(*(sys.argv[1:] or ['--cached'])))
