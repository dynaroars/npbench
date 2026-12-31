SOLVER_ROOT ?= ../..
CXXFLAGS ?= -O3 -march=native -std=c++17 -Wall -Wextra
.PHONY: all baselines cliquefox colorbee
all: cliquefox colorbee

cliquefox: ../build/cliquefox ../build/clique
colorbee: ../build/colorbee ../build/coloring

../build/clique: ../build/cliquefox
../build/coloring: ../build/colorbee
../build/clique ../build/coloring:
	ln -sfn $(notdir $<) $@

../build/cliquefox: $(SOLVER_ROOT)/maxclique/cliquefox/cliquefox.cpp $(SOLVER_ROOT)/maxclique/cliquefox/parallel.hpp
../build/colorbee: $(SOLVER_ROOT)/coloring/colorbee/colorbee.cpp $(SOLVER_ROOT)/coloring/colorbee/parallel.hpp
../build/cliquefox ../build/colorbee:
	mkdir -p ../build
	$(CXX) $(CXXFLAGS) -pthread $< -o $@

baselines:
	python3 build_numvc.py
	python3 build_hea.py
