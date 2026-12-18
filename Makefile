SHELL := /bin/bash
export npm_config_cache := $(CURDIR)/.cache/npm
CIRCOM_TAG := v2.2.2

.PHONY: install circom env
install:
	@if test -f package-lock.json; then npm ci; else npm install; fi

circom:
	mkdir -p .cache .tools
	test -d .cache/circom/.git || git clone --depth 1 --branch $(CIRCOM_TAG) https://github.com/iden3/circom.git .cache/circom
	git -C .cache/circom describe --tags --exact-match | grep -Fx $(CIRCOM_TAG)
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

.PHONY: integration-test binding-test regressions
binding-test:
	node test/verification/bindings.mjs

integration-test: binding-test
	PYTHONDONTWRITEBYTECODE=1 python3 scripts/integration_stage.py

regressions:
	bash test/verification/run-regressions.sh

.PHONY: bench analyze reproduce native-solc
bench:
	PYTHONDONTWRITEBYTECODE=1 python3 scripts/benchmark.py

analyze:
	python3 scripts/analyze.py

native-solc:
	@mkdir -p .tools/bin .cache
	@if ! echo "9a0fb7e0db2c0641dbae1c5cc645dc686820c83af516226abb1c0a2f76636f25  .tools/bin/solc" | sha256sum --check --status; then \
	  curl --fail --location -o .cache/solc.download https://github.com/ethereum/solidity/releases/download/v0.8.28/solc-static-linux && \
	  echo "9a0fb7e0db2c0641dbae1c5cc645dc686820c83af516226abb1c0a2f76636f25  .cache/solc.download" | sha256sum --check && \
	  install -m 755 .cache/solc.download .tools/bin/solc; fi

reproduce:
	$(MAKE) install
	$(MAKE) native-solc
	$(MAKE) circom
	$(MAKE) env
	$(MAKE) circuit-test
	$(MAKE) prove
	$(MAKE) contracts
	$(MAKE) integration-test
	$(MAKE) bench

.PHONY: sepolia-check sepolia
sepolia-check:
	PYTHONDONTWRITEBYTECODE=1 python3 scripts/sepolia_stage.py

sepolia:
	PYTHONDONTWRITEBYTECODE=1 python3 scripts/sepolia_stage.py --send
