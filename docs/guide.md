# Operator guide

Run everything from the `factory` directory of a trusted checkout. You need
Python 3.9 or later, Git 2.28 or later and a POSIX system (Linux or macOS).
Signing also needs OpenSSH with `ssh-keygen -Y`. No model account is required.

## See it run

```sh
python3 -Es pilot.py
```

This creates a disposable Git repository, repairs a reporting query, checks the
repair, records the approval and moves the disposable `main` branch. Everything
is scripted. No model and no human review is involved.

## Hand a task to an agent

The quick path supports one registered report, `smoke`. The task is to repair
`report.sql` and add a `test.json` that fails on the original query.

```sh
ROOT=$(mktemp -d)
python3 -Es -c 'import sys; sys.path.insert(0, "."); from pathlib import Path; import pilot; pilot.setup(Path(sys.argv[1]), "smoke")' "$ROOT/repo"
factory() { python3 -Es flow.py "$ROOT/control" "$@"; }
factory quick "$ROOT/repo" smoke "$ROOT/work"
factory next
```

Give the agent only the `work` folder. It reads `ticket.json` and `report.sql`,
edits the query and adds `test.json`. It needs neither Git nor access to the
control folder. Any chat or terminal agent can do this. To practice without an
agent, supply a correct answer yourself:

```sh
echo 'SELECT customer, count(*) FROM sales GROUP BY customer' > "$ROOT/work/report.sql"
echo '{"rows":[[1,"U","N",1,5,"pending"]],"expected":[["U",1]]}' > "$ROOT/work/test.json"
factory collect "$ROOT/work"
```

`collect` refuses extra files and changed tickets. It builds one commit from the
original baseline and runs the check. The output shows the full candidate ID.
Inspect the change, then decide. Replace the placeholder with that ID.

```sh
ID=FULL_CANDIDATE_ID
git -C "$ROOT/repo" diff main "$ID"
factory approve "$ID"
factory integrate "$ID" --unsigned-local
factory next
```

Approval and integration are separate operator actions. Without a reviewer,
approval records that you waived the review.

## Add a separate reviewer

Start with `factory quick ... --review`. After `collect`, run
`factory handoff "$ROOT/review"` and give that folder to a different session.
The reviewer returns the nested reply object with a verdict, finding and
coverage. Import it with `factory receive "$ROOT/review/reply.json"`. Session and
model names are labels you assign. They do not prove who acted.

## Sign the decision

Keep both keys outside the control folder, the work folder and the repository.
Get the public key from a source the worker cannot change.

```sh
factory quick "$ROOT/repo" smoke "$ROOT/work" --signer "$PUB"
# after collect and your own inspection
factory approve "$ID" --trust "$PUB" --key "$PRIVATE"
factory integrate "$ID" --trust "$PUB"
```

Both steps require the public key again. The key stored in the state is only a
consistency check. If verification fails, stop. A signed task cannot be
integrated with `--unsigned-local`.

## When something goes wrong

- **The check failed.** `collect` exits with 1. Run
  `factory operator REV retry 'Correct the failure'` with the revision shown by
  `next`, then `factory handoff "$ROOT/retry"` for a fresh ticket. The old ticket
  no longer works. There are two attempts.
- **The input was refused.** The command exits with 2 and changes no decision.
  Fix the cause and repeat it.
- **Intake was interrupted.** Repeat `collect` with exactly the same files.
- **Main has moved.** The old approval cannot be integrated. Review the
  competing change and issue a new task. There is no force and no automatic rebase.
- **You want to stop.** Run `factory operator REV cancel 'Reason'` before
  approval. This changes local state only and cannot stop a remote agent.

For tasks with research, review and retained lessons see the
[full role workflow](workflow.md).
