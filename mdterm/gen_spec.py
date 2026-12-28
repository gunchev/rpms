#!/usr/bin/env python3
"""Write rust-mdterm.spec with rust2rpm, then fill in what rust2rpm leaves open.

rust2rpm writes a new spec every time. It leaves the licence of the compiled
program as a FIXME and drops the changelog, so both are put back here.
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CRATE = "mdterm"
HERE = Path(__file__).resolve().parent
SPEC = HERE / f"rust-{CRATE}.spec"
PATCH = HERE / f"{CRATE}-fix-metadata.diff"
CONFIG = HERE / "rust2rpm.toml"
LICENSES = HERE / "licenses.txt"

VERSION_RE = re.compile(r"^Version:\s*(\S+)$", re.MULTILINE)
RELEASE_RE = re.compile(r"^Release:.*$", re.MULTILINE)
LICENSE_FIXME = (
    "# FIXME: paste output of %%cargo_license_summary here\nLicense:        # FIXME\n"
)
CHANGELOG = "\n%changelog\n"


def fail(message: str) -> None:
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)


def spec_field(pattern: re.Pattern[str], spec: str) -> re.Match[str]:
    match = pattern.search(spec)
    if match is None:
        fail(f"no line matching {pattern.pattern!r} in the spec")
    return match


def run_rust2rpm(version: str | None, workdir: Path) -> tuple[str, str | None]:
    """Return the new spec and the re-made Cargo.toml patch, if there is one.

    It runs in a scratch directory so that a failure leaves the packaged files
    as they were.
    """
    shutil.copy(CONFIG, workdir)
    command = ["rust2rpm", "--no-rpmautospec", "--no-reports", "--no-existence-check"]
    if PATCH.exists():
        shutil.copy(PATCH, workdir)
        command.append("--reuse-patch")
    command.append(f"{CRATE}@{version}" if version else CRATE)

    if subprocess.run(command, check=False, cwd=workdir).returncode != 0:
        fail(
            "rust2rpm failed, nothing was changed. If it could not re-apply the patch, "
            f"{CRATE} changed its dependencies: update or delete {PATCH.name} "
            f"(and its comment in {CONFIG.name})."
        )

    new_patch = workdir / PATCH.name
    return (
        (workdir / SPEC.name).read_text(encoding="utf-8"),
        new_patch.read_text(encoding="utf-8") if new_patch.exists() else None,
    )


def license_expression() -> str:
    """Join the licences of everything compiled into the program with AND."""
    names = LICENSES.read_text(encoding="utf-8").splitlines()
    return " AND ".join(f"({name})" if " " in name else name for name in names)


def changelog_entry(version: str, text: str) -> str:
    packager = subprocess.run(
        ["rpmdev-packager"], check=True, capture_output=True, text=True
    ).stdout.strip()
    return f"* {time.strftime('%a %b %d %Y')} {packager} - {version}-1\n- {text}\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Generate {SPEC.name} with rust2rpm")
    parser.add_argument(
        "version",
        nargs="?",
        help="'latest', or a version number (default: the version already in the spec)",
    )
    args = parser.parse_args()

    old_spec = SPEC.read_text(encoding="utf-8") if SPEC.exists() else None
    old_version = spec_field(VERSION_RE, old_spec).group(1) if old_spec else None
    wanted = None if args.version == "latest" else args.version or old_version

    with tempfile.TemporaryDirectory() as workdir:
        spec, patch = run_rust2rpm(wanted, Path(workdir))
    version = spec_field(VERSION_RE, spec).group(1)

    if LICENSE_FIXME not in spec:
        fail("rust2rpm changed how it marks the missing licence, update LICENSE_FIXME")
    spec = spec.replace(LICENSE_FIXME, f"License:        {license_expression()}\n")
    if "FIXME" in spec:
        fail("rust2rpm left another FIXME in the spec, which needs a decision")

    spec = spec.partition(CHANGELOG)[0] + CHANGELOG
    if old_spec is None:
        spec += changelog_entry(version, "Initial package")
    else:
        old_changelog = old_spec.partition(CHANGELOG)[2]
        if version == old_version:
            # Same version: a release number raised by hand has to survive.
            spec = RELEASE_RE.sub(
                spec_field(RELEASE_RE, old_spec).group(0), spec, count=1
            )
            spec += old_changelog
        else:
            spec += (
                changelog_entry(version, f"Update to {version}") + "\n" + old_changelog
            )

    SPEC.write_text(spec, encoding="utf-8")
    # The patch header holds a timestamp, so rewriting it for the same version
    # would show up in git as a change when nothing changed.
    if patch is not None and version != old_version:
        PATCH.write_text(patch, encoding="utf-8")

    if version == old_version:
        print(f"{SPEC.name} is at {version}, as before")
    else:
        print(f"{SPEC.name} is now at {version} (was {old_version or 'missing'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
