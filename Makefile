SHELL := /bin/bash
export npm_config_cache := $(CURDIR)/.cache/npm
CIRCOM_TAG := v2.2.2

.PHONY: install circom env
install:
	@if test -f package-lock.json; then npm ci; else npm install; fi

circom:
	mkdir -p .cache .tools
	git clone --depth 1 --branch $(CIRCOM_TAG) https://github.com/iden3/circom.git .cache/circom
	CARGO_HOME=$(CURDIR)/.cache/cargo cargo install --locked --path .cache/circom/circom --root $(CURDIR)/.tools
	.tools/bin/circom --version

env:
	python3 scripts/environment.py

.PHONY: circuit-test
circuit-test:
	PYTHONDONTWRITEBYTECODE=1 python3 scripts/circuit_stage.py

.PHONY: prove
prove:
	PYTHONDONTWRITEBYTECODE=1 python3 scripts/proving_stage.py

.PHONY: contracts
contracts:
	PYTHONDONTWRITEBYTECODE=1 python3 scripts/contracts_stage.py

.PHONY: integration-test
integration-test:
	PYTHONDONTWRITEBYTECODE=1 python3 scripts/integration_stage.py
