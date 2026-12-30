# OpenEngineeringFactory · Clarify release verification

This record applies to [the tagged Clarify package](https://github.com/SudhinsLab/OpenEngineeringFactory/tree/v0.5.0-rc.1).
For ongoing development, see the [project overview](.github/README.md).

17 December 2026 · Tag `v0.5.0-rc.1` · Report protocol `oef-clarify-3`

This version records the M5 milestone for Clarify. It accepts explicit
policies and staged JSON observations and runs offline. It has no
authority to integrate changes. The steps below refer to the release tag.

## What to verify

1. Compare the SHA-256 of `oef-clarify-0.5.0-rc.1-source.zip` with the
   digest supplied separately by the distributor. GitHub-generated source
   downloads have different container bytes.
2. Extract into a fresh directory. Check `shasum -a 256 -c SHA256SUMS`
   or `sha256sum -c SHA256SUMS`. Expect 19 payload entries.
3. Review the source and run `python3 -BEs -m unittest -v test_distribution`.
   Expect 15 tests. Run each README tutorial from the root in a fresh
   shell and run the Python example separately.
4. For a Git checkout, verify the release tag resolves to the commit in
   the publisher's release notes. The public history has one root commit.
   From that checkout the packaging command is:

```sh
git archive --format=zip -0 --prefix=oef-clarify-0.5.0-rc.1/ \
  -o ../oef-clarify-0.5.0-rc.1-source.zip v0.5.0-rc.1
```

Archive metadata can vary with tooling. When comparing another container,
verify the full inventory and payload digests. Checksums check consistency.
They do not authenticate the distributor.

## Migration and limits

Earlier answers must be collected again under protocol 3. There is no
implicit migration of approvals. Only the data partition supplied by the
owner is checked. Observe code behavior independently. Keep private
outputs away from workers. See [SECURITY.md](SECURITY.md) for disclosure
and [TECHNICAL_REPORT.md](TECHNICAL_REPORT.md) for what was measured.

The publication package changes documentation and packaging only.
The Python files, eight JSON fixtures and Apache-2.0 text were compared
byte for byte with the M5 review archive. Earlier audits addressed earlier
versions. A maintainer rerun does not constitute independent acceptance.
