# COPR runs this inside the directory set as "Subdirectory" of the COPR package,
# so one file serves every package in this repository that has an srpm target.
.PHONY: srpm
srpm:
	dnf -y install rpm-build rpmdevtools rust-srpm-macros
	$(MAKE) -C "$(CURDIR)" srpm outdir="$(outdir)"
