# Torso-Decompositions

Heuristic solver for the **Torso Decompositions** challenge of the ESA Space
Optimisation Competition (SpOC-3). For each graph it builds a set of up to 20
solutions that approximate the Pareto frontier between **torso size**
(maximise) and **torso width** (minimise), and writes them in the format
accepted by the ESA Optimise platform.

## Problem

A solution is a decision vector `[p_1, ..., p_n, t]`: a permutation `p` of the
vertices `0..n-1` and a threshold `t`.

- Vertices are eliminated in permutation order. Eliminating a vertex connects
  all its remaining (later) neighbours with fill-in edges.
- The **torso** is the last `n - t` vertices of the permutation, so the torso
  size is `n - t`.
- The **torso width** is the largest number of later neighbours (out-degree,
  including fill-in edges) of any vertex in the torso.
- The width of the whole permutation must be at most **500**.

Solutions are scored by the hypervolume of the submitted points.

## Data

The three graphs in `data/esa_instances/` are the official instances of the
ESA SpOC-3 Torso Decompositions challenge
([challenge page](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About),
[ESA repository](https://github.com/esa/SpOC3)). Each file is an edge list with
one edge `u v` per line and vertices numbered `0..n-1`.

| File | Problem ID | Vertices | Edges |
|---|---|---|---|
| `easy.gr` | `small-graph` | 1357 | 2280 |
| `medium.gr` | `medium-graph` | 1399 | 13799 |
| `hard.gr` | `large-graph` | 2426 | 253895 |

## Approach

1. **Greedy minimum degree:** repeatedly eliminate a vertex of smallest degree.
2. **Randomized greedy:** the same, with random tie-breaking, repeated over
   several seeds.
3. **Local search** and **simulated annealing:** swap two vertices and keep the
   change if the width does not get worse (or, for annealing, with a
   temperature-based probability).
4. **Multi-objective local search:** swaps accepted when the hypervolume of the
   permutation's frontier does not decrease.
5. **Global Pareto archive:** every threshold of every permutation is a
   candidate point; dominated points are discarded.
6. **Selection:** the archive is reduced to 20 points by repeatedly removing
   the point that contributes least to the hypervolume.
7. **Export and validation:** the selected points are written as an ESA
   submission and checked again from the written file.

Elimination runs on plain adjacency sets (`src/elimination.py`) instead of
networkx graph copies. It stops early once the width exceeds 500, and once the
remaining vertices form a clique it fills in their widths directly.

## Project structure

```
data/esa_instances/   easy.gr, medium.gr, hard.gr (ESA graphs, edge lists)
src/
  graph.py              load a graph from an edge list
  elimination.py        fast elimination, widths and min-degree orders
  evaluation.py         torso size / torso width / full width of one solution
  threshold.py          size and width for every threshold of a permutation
  torso.py              build the torso graph explicitly
  greedy.py             greedy minimum degree
  randomized_greedy.py  randomized greedy
  local_search.py       swap local search
  simulated_annealing.py
  multi_objective.py    hypervolume-driven local search
  pareto.py             Pareto frontier
  hypervolume.py        2-D hypervolume
  archive.py            global Pareto archive
  selection.py          hypervolume-based selection of 20 points
  export.py             ESA submission JSON
  validation.py         validate a submission file
  main.py               full pipeline
esa/esa_easy.py       build or validate the easy submission
results/              generated submissions
tests/                pytest tests
```

## Setup

```
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

## Usage

Run the full pipeline (default: medium graph):

```
python -m src.main
python -m src.main --instance easy
python -m src.main --instance hard
python -m src.main --instance all
```

Options:

| Option | Default | Meaning |
|---|---|---|
| `--instance` | `medium` | `easy`, `medium`, `hard` or `all` |
| `--ls-iterations` | 50 | local search iterations |
| `--sa-iterations` | 50 | simulated annealing iterations |
| `--mo-iterations` | 100 | multi-objective search iterations |
| `--random-starts N` | 5 | randomized greedy with seeds 1..N |
| `--seeds S1 S2 ...` | | explicit seeds instead of `--random-starts` |

The submission is written to `results/<instance>_submission.json` and
validated automatically.

Easy graph only:

```
python esa/esa_easy.py                  # build and validate
python esa/esa_easy.py --validate-only  # validate the existing file
```

Validate the submissions in `results/` (all three, or name some):

```
python -m src.validation
python -m src.validation hard
```

Tests:

```
python -m pytest
```

## Results

Submissions in `results/`, hypervolume with reference width `n`:

| Instance | Problem ID | Vertices | Edges | Full width | Hypervolume | Settings | Run time |
|---|---|---|---|---|---|---|---|
| easy | `small-graph` | 1357 | 2280 | 20 | 1,814,518 | default | ~5 s |
| medium | `medium-graph` | 1399 | 13799 | 267 | 1,617,652 | `--random-starts 100` | ~2.5 min |
| hard | `large-graph` | 2426 | 253895 | 499 | 4,825,711 | `--mo-iterations 400` | ~50 min |

On the medium graph, more random starts helped most (5 starts: 1,602,873;
30 starts: 1,608,540; 100 starts: 1,617,652), lowering the full width from
285 (greedy) to 267. On the easy and hard graphs, greedy and randomized greedy
reached the same full width (20 and 499).
On the hard graph, the multi-objective search was the only method that
improved the result (100 iterations: 4,806,088; 400 iterations: 4,825,711).

A min-fill ordering was also tested separately; it was slower and did not
improve the results, so it is not included in the code.

### Relation to the official score

The official evaluation code evaluates each vector as the fitness
`[torso width, t]` (both minimised) and reports minus the hypervolume with
reference point `(n, n)`. Since `n - t` is the torso size, this is the same
area as computed here (`size x (n - width)`), so the official score of each
submission is minus the hypervolume in the table. This equality is checked in
`tests/test_pareto_hypervolume.py`.
