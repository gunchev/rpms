# Agent Instructions for mdterm

Packages mdterm from crates.io for Fedora, following the
[Rust Packaging Guidelines](https://docs.fedoraproject.org/en-US/packaging-guidelines/Rust/).
`README.md` has the commands, the release steps, and the COPR setup.

## How this differs from the other directories

- It compiles source code. The others repackage a vendor's `.deb`.
- `rust-mdterm.spec` is committed. COPR builds from git, so the spec has to be there.
- The version changes only through `make latest`.

## Rules

- **Do not edit the spec by hand**, except `Release:` and `%changelog`. `gen_spec.py` rewrites the rest.
  Change `rust2rpm.toml`, `licenses.txt`, or the patch, then run `make spec`.
- **Names:** the source package must be `rust-mdterm` (guideline for crates.io programs). Users install
  `mdterm`. The COPR package is also `mdterm`, because COPR matches it against the tag `mdterm-VERSION-RELEASE`.
- **Do not bundle the libraries.** Fedora 44 and 45 have all of them. The patch only widens two version ranges:
  `dirs` to `>=5, <7` and `notify` to `>=7, <9`. mdterm 2.5.0 passes all its tests with dirs 6 and notify 8.
- **`.copr/Makefile` must stay at the top of the repository.** COPR looks for it only there and runs it inside
  the package's subdirectory.

## Supported releases

Fedora 44 and 45. EPEL 10 lacks `ureq`, `ureq-proto`, `utf8-zero` and `assert_no_alloc`, so mdterm does not build
there without adding those four first. They were requested on 2026-12-29 in
<https://bugzilla.redhat.com/show_bug.cgi?id=2607635>, which links the other three requests.

## When something breaks

- **`make latest` says rust2rpm failed:** if the patch does not apply, mdterm changed the `dirs` or `notify`
  line in its `Cargo.toml`. Update the patch. If it is no longer needed, delete it together with
  `cargo-toml-patch-comments` in `rust2rpm.toml`; with only the comment left, rust2rpm opens an editor.
- **mock cannot find `crate(NAME)`:** mdterm needs a library, or a version of one, that Fedora does not have.
  Try widening the range in the patch, and trust it only if the tests pass in the build.
- **`make test` reports different licences:** copy the new list from its output into `licenses.txt`, run
  `make spec`, and build again. The list can also change when only Fedora's libraries changed.

## Checks

```bash
ruff check gen_spec.py && ruff format --check gen_spec.py
shellcheck test_rpm.sh
make all
```
