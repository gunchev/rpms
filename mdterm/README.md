# mdterm RPM Package

[![Copr build status](https://copr.fedorainfracloud.org/coprs/dgunchev/dgunchev/package/mdterm/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/dgunchev/dgunchev/package/mdterm/)

Fedora package for [mdterm](https://github.com/bahdotsh/mdterm), a Markdown viewer for the terminal.
It is compiled from the source on crates.io and uses the Rust libraries that Fedora ships.

## Install

```bash
sudo dnf copr enable dgunchev/dgunchev
sudo dnf install mdterm
```

If you installed mdterm with `cargo install` before, remove that copy with `cargo uninstall mdterm`.
Otherwise it may be found first and hide the packaged one.

## Build

```bash
make install-deps   # Once: install the build tools
make all            # Build with mock, then test the result
```

The packages are written to `rpms/`. `make` on its own lists all commands.

There is no `make rpm` here, unlike in the other directories. It would install over 500 Rust library
packages on your system, while mock keeps them in its own build area.

## Move to a new mdterm version

The version is fixed in `rust-mdterm.spec`, so a build gives the same mdterm version every time.

```bash
make latest         # Update the spec and the patch to the newest release
make all            # Build and test it
git diff            # Review, then commit
make release        # Tag it, for example mdterm-2.5.0-1
git push origin master mdterm-2.5.0-1
```

Pushing the tag starts the COPR build.

To publish a packaging fix for the same mdterm version, raise `Release:` in the spec by one and add a
changelog entry. Otherwise dnf does not see it as an update.

## Connect to COPR

This is done once, after this directory is on the `master` branch on GitHub.

1. Get an API token from <https://copr.fedorainfracloud.org/api/> and save it as `~/.config/copr`.
2. Add the package for Fedora 44 and 45. COPR adds later Fedora releases by itself when they branch:

   ```bash
   copr-cli add-package-scm dgunchev/dgunchev --name mdterm \
       --clone-url https://github.com/gunchev/rpms.git --subdir mdterm \
       --method make_srpm --webhook-rebuild on \
       --chroot-denylist 'fedora-43-*,fedora-rawhide-*,epel-*,rhel-*'
   ```

3. Copy the GitHub webhook address from the project's Settings, Integrations page in COPR. Add it to the
   `rpms` repository on GitHub under Settings, Webhooks: content type `application/json`, and only the
   event "Branch or tag creation".

To start a build by hand: `copr-cli build-package dgunchev/dgunchev --name mdterm`.

## Files

- `rust-mdterm.spec` - RPM spec file, written by `gen_spec.py`
- `mdterm-fix-metadata.diff` - lets mdterm use the newer `dirs` and `notify` libraries in Fedora
- `licenses.txt` - licences of everything compiled into the program, used for the `License:` line
- `rust2rpm.toml` - settings for `rust2rpm`, Fedora's spec generator for Rust programs
- `gen_spec.py` - runs `rust2rpm`, then fills in the licence and the changelog
- `test_rpm.sh` - checks a built package without installing it
- `../.copr/Makefile` - what COPR runs to make the source package
