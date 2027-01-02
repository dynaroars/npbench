SOLVER_ROOT ?= ../..
CLIQUEFOX_DIR ?= $(SOLVER_ROOT)/cliquefox
RUSTFLAGS ?= -C target-cpu=native
export RUSTFLAGS
CXXFLAGS ?= -O3 -march=native -std=c++17 -Wall -Wextra
.PHONY: all baselines cliquefox colorbee
all: cliquefox colorbee

cliquefox: ../build/cliquefox ../build/clique
colorbee: ../build/colorbee ../build/coloring

../build/clique: ../build/cliquefox
../build/coloring: ../build/colorbee
../build/clique ../build/coloring:
	ln -sfn $(notdir $<) $@

.PHONY: ../build/cliquefox
../build/cliquefox:
	cargo build --locked --release --manifest-path $(CLIQUEFOX_DIR)/Cargo.toml --target-dir $(CLIQUEFOX_DIR)/target
	mkdir -p $(@D)
	cp $(CLIQUEFOX_DIR)/target/release/cliquefox $@

../build/colorbee: $(SOLVER_ROOT)/coloring/colorbee/colorbee.cpp $(SOLVER_ROOT)/coloring/colorbee/parallel.hpp
	mkdir -p ../build
	$(CXX) $(CXXFLAGS) -pthread $< -o $@

baselines:
	python3 build_numvc.py
	python3 build_hea.py
