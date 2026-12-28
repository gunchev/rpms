SPEC := rust-mdterm.spec
RPM_DIR ?= rpms
outdir ?= $(RPM_DIR)

# VERSION-RELEASE as written in the spec, without the Fedora suffix (.fc45)
VR = $(shell rpmspec -q --srpm --undefine=dist --qf '%{version}-%{release}' "$(SPEC)")
TAG = mdterm-$(VR)


.PHONY: help
help:
	@echo "mdterm RPM Builder"
	@echo ""
	@echo "Usage:"
	@echo "  make [target]"
	@echo ""
	@echo "Targets:"
	@echo "  all          Build the RPM using mock, then test it"
	@echo "  latest       Set the package to the latest mdterm release"
	@echo "  spec         Regenerate the spec file for the version it already has"
	@echo "  sources      Download the mdterm source"
	@echo "  srpm         Build the source RPM (also what COPR runs)"
	@echo "  mock         Build the RPM using mock"
	@echo "  test         Test the built RPM: licences, rpmlint, and does it run"
	@echo "  release      Tag the committed version; pushing the tag starts the COPR build"
	@echo "  clean        Remove build artifacts"
	@echo "  install-deps Install required build dependencies"
	@echo ""
	@echo "Variables:"
	@echo "  RPM_DIR      Directory for RPM output (default: ./rpms/)"



.PHONY: all
all: mock
	$(MAKE) test



.PHONY: latest
latest:
	./gen_spec.py latest



.PHONY: spec
spec:
	./gen_spec.py



.PHONY: sources
sources:
	spectool -g -S "$(SPEC)"



.PHONY: srpm
srpm: sources
	mkdir -p "$(outdir)"
	rpmbuild -bs --define "_sourcedir $(CURDIR)" --define "_srcrpmdir $(abspath $(outdir))" "$(SPEC)"



.PHONY: mock
mock: srpm
	mock --rebuild "$(outdir)"/rust-mdterm-$(VR).*.src.rpm --resultdir="$(RPM_DIR)/"
	@echo "RPM built successfully in $(RPM_DIR)/"



.PHONY: test
test:
	./test_rpm.sh "$(RPM_DIR)"/mdterm-$(VR).*."$$(uname -m)".rpm



.PHONY: release
release:
	@test -z "$$(git status --porcelain -- .)" || { echo "Error: commit your changes first"; exit 1; }
	git tag -a "$(TAG)" -m "mdterm $(VR)"
	@echo "To start the COPR build: git push origin master $(TAG)"



.PHONY: clean
clean:
	rm -rf "$(RPM_DIR)" ./*.crate
	@echo "Cleaned build artifacts"



.PHONY: install-deps
install-deps:
	sudo dnf install -y rust2rpm rpmdevtools rpm-build rust-srpm-macros mock rpmlint cpio
