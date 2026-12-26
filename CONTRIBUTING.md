# Contributing

Bug reports, questions and small pull requests are welcome. This is a research
preview maintained in spare time, so replies may take a while. Please open an
issue before starting a larger change.

1. Describe the behavior you want to change and add a test that fails without it.
2. Run the checks. They work offline and need no packages.

   ```sh
   sh factory/verify.sh
   (cd clarify && python3 -BEs -m unittest test_distribution)
   ```

3. Keep the code free of third-party dependencies.
4. Do not change archived results under `factory/experiments/`. Add new
   experiments in a new folder.

Files in `clarify/` match a published release and its checksums. Changes there
need a new Clarify version, so please open an issue first.

Use only synthetic examples. Never include credentials, personal data or private
project material. Report vulnerabilities as described in [SECURITY.md](SECURITY.md).
Contributions are licensed under [Apache-2.0](LICENSE).
