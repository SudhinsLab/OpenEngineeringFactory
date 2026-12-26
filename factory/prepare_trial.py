"""Rebuild only the original E03 baseline in a disposable directory."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from flow_demo import HERE

EXP = HERE / "experiments/03"


def prepare(root):
    repo = root / "repo"
    repo.mkdir()
    def git(*args):
        env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                   GIT_AUTHOR_DATE="2001-01-01T00:00:00+0000",
                   GIT_COMMITTER_DATE="2001-01-01T00:00:00+0000")
        subprocess.check_call(["git", "-C", repo, *args], env=env)
    git("init", "-qb", "main")
    git("config", "user.name", "Trial")
    git("config", "user.email", "trial@localhost")
    git("config", "commit.gpgsign", "false")
    shutil.copyfile(EXP / "base.txt", repo / "match.py")
    git("add", "match.py")
    git("commit", "-qm", "baseline")
    git("switch", "-qc", "candidate")
