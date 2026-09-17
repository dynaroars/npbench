# NPBench Phase 1 Audit Report

Total files inventoried: 1204

## Notes on interpreting issues

- `declared_edges_is_2x_decoded_directed_count` / the ascii equivalent (declared M matches 2x the unique undirected edge count) is an **expected historical quirk**, not a bug: several original DIMACS-era generators counted each undirected edge twice (once per direction) in the `p` header. Preserved as-is.
- `nonstandard_p_prefixed_edge_lines`: the `vertex_cover/clique_complement/*.txt` files reuse the letter `p` as the edge-line prefix (`p u v`) instead of the standard `e u v`, in addition to the normal `p col N M` header line. Handled by the parser as a documented format variant, not an error.
- `binary_body_length_mismatch` (11 files, all under `coloring/graph_color_bin_format/`): these `.col.b` files are exactly 1 byte shorter than the byte count implied by the standard DIMACS-II binary layout (`README.binformat`) applied literally with rows `i = 1..N`. The discrepancy is consistent with these encoders omitting the always-trivial row for vertex 1 (which under the `j <= i` convention only ever encodes a meaningless self-loop bit), i.e. body rows run `i = 2..N`. This does not appear to lose any edge information (edges `(i,1)` for `i>1` are still captured in row `i`), but it means this subset of files uses a slightly different binary sub-variant than `clique/DIMACS_cliques/*.clq.b`. Flagged here rather than silently reinterpreted; a normalized re-decoding should confirm this before being relied upon.

## File classification

| Kind | Count |
|---|---|
| ascii_dimacs | 681 |
| binary_dimacs | 281 |
| other | 179 |
| other_txt | 36 |
| sol | 27 |

## Issue summary

| Issue | Count |
|---|---|
| nonstandard_p_prefixed_edge_lines | 78 |
| both_uv_and_vu_present | 72 |
| self_loops | 48 |
| declared_edges_disagree_with_unique_undirected | 42 |
| declared_edges_is_2x_decoded_directed_count | 29 |
| declared_edges_disagree_with_decoded | 23 |
| binary_body_length_mismatch | 11 |
| edge_record_count_mismatch | 9 |
| duplicate_edge_records | 8 |

## Files with issues

### `instances/benchmark/r100.5.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 100
  - declared_edges: 5016
  - decoded_undirected_edges: 2508
  - decoded_self_loops: 0
  - expected_body_bytes: 676
  - actual_body_bytes: 676

### `instances/benchmark/r200.5.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 200
  - declared_edges: 20072
  - decoded_undirected_edges: 10036
  - decoded_self_loops: 0
  - expected_body_bytes: 2600
  - actual_body_bytes: 2600

### `instances/benchmark/r300.5.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 300
  - declared_edges: 44722
  - decoded_undirected_edges: 22361
  - decoded_self_loops: 0
  - expected_body_bytes: 5776
  - actual_body_bytes: 5776

### `instances/benchmark/r400.5.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 400
  - declared_edges: 80122
  - decoded_undirected_edges: 40061
  - decoded_self_loops: 0
  - expected_body_bytes: 10200
  - actual_body_bytes: 10200

### `instances/benchmark/r500.5.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 500
  - declared_edges: 124322
  - decoded_undirected_edges: 62161
  - decoded_self_loops: 0
  - expected_body_bytes: 15876
  - actual_body_bytes: 15876

### `instances/clique/Additional_cliques/DSJC1000.5.clq`

- kind: `ascii_dimacs`
- issues: edge_record_count_mismatch
  - declared_vertices: 1000
  - declared_edges: 499652
  - edge_records: 249826
  - unique_undirected_edges: 249826
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1000

### `instances/clique/Additional_cliques/DSJC500.5.clq`

- kind: `ascii_dimacs`
- issues: edge_record_count_mismatch
  - declared_vertices: 500
  - declared_edges: 125248
  - edge_records: 62624
  - unique_undirected_edges: 62624
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM100.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 100
  - declared_edges: 647
  - edge_records: 647
  - unique_undirected_edges: 547
  - self_loops: 100
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 100

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM100a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 100
  - declared_edges: 1092
  - edge_records: 1092
  - unique_undirected_edges: 992
  - self_loops: 100
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 100

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM100b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 100
  - declared_edges: 1150
  - edge_records: 1150
  - unique_undirected_edges: 1050
  - self_loops: 100
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 100

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM110.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 110
  - declared_edges: 748
  - edge_records: 748
  - unique_undirected_edges: 638
  - self_loops: 110
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 110

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM110a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 110
  - declared_edges: 1317
  - edge_records: 1317
  - unique_undirected_edges: 1207
  - self_loops: 110
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 110

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM110b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 110
  - declared_edges: 1366
  - edge_records: 1366
  - unique_undirected_edges: 1256
  - self_loops: 110
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 110

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM120.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 120
  - declared_edges: 893
  - edge_records: 893
  - unique_undirected_edges: 773
  - self_loops: 120
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 120

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM120a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 120
  - declared_edges: 1554
  - edge_records: 1554
  - unique_undirected_edges: 1434
  - self_loops: 120
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 120

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM120b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 120
  - declared_edges: 1611
  - edge_records: 1611
  - unique_undirected_edges: 1491
  - self_loops: 120
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 120

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM20.col`

- kind: `ascii_dimacs`
- issues: self_loops
  - declared_vertices: 20
  - declared_edges: 40
  - edge_records: 40
  - unique_undirected_edges: 20
  - self_loops: 20
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 20

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM20a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 20
  - declared_edges: 57
  - edge_records: 57
  - unique_undirected_edges: 37
  - self_loops: 20
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 20

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM20b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 20
  - declared_edges: 52
  - edge_records: 52
  - unique_undirected_edges: 32
  - self_loops: 20
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 20

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM30.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 30
  - declared_edges: 80
  - edge_records: 80
  - unique_undirected_edges: 50
  - self_loops: 30
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 30

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM30a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 30
  - declared_edges: 111
  - edge_records: 111
  - unique_undirected_edges: 81
  - self_loops: 30
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 30

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM30b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 30
  - declared_edges: 111
  - edge_records: 111
  - unique_undirected_edges: 81
  - self_loops: 30
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 30

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM40.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 40
  - declared_edges: 118
  - edge_records: 118
  - unique_undirected_edges: 78
  - self_loops: 40
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 40

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM40a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 40
  - declared_edges: 186
  - edge_records: 186
  - unique_undirected_edges: 146
  - self_loops: 40
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 40

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM40b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 40
  - declared_edges: 197
  - edge_records: 197
  - unique_undirected_edges: 157
  - self_loops: 40
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 40

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM50.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 50
  - declared_edges: 177
  - edge_records: 177
  - unique_undirected_edges: 127
  - self_loops: 50
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 50

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM50a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 50
  - declared_edges: 288
  - edge_records: 288
  - unique_undirected_edges: 238
  - self_loops: 50
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 50

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM50b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 50
  - declared_edges: 299
  - edge_records: 299
  - unique_undirected_edges: 249
  - self_loops: 50
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 50

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM60.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 60
  - declared_edges: 245
  - edge_records: 245
  - unique_undirected_edges: 185
  - self_loops: 60
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 60

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM60a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 60
  - declared_edges: 399
  - edge_records: 399
  - unique_undirected_edges: 339
  - self_loops: 60
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 60

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM60b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 60
  - declared_edges: 426
  - edge_records: 426
  - unique_undirected_edges: 366
  - self_loops: 60
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 60

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM70.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 70
  - declared_edges: 337
  - edge_records: 337
  - unique_undirected_edges: 267
  - self_loops: 70
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 70

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM70a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 70
  - declared_edges: 529
  - edge_records: 529
  - unique_undirected_edges: 459
  - self_loops: 70
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 70

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM70b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 70
  - declared_edges: 558
  - edge_records: 558
  - unique_undirected_edges: 488
  - self_loops: 70
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 70

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM80.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 80
  - declared_edges: 429
  - edge_records: 429
  - unique_undirected_edges: 349
  - self_loops: 80
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 80

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM80a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 80
  - declared_edges: 692
  - edge_records: 692
  - unique_undirected_edges: 612
  - self_loops: 80
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 80

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM80b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 80
  - declared_edges: 743
  - edge_records: 743
  - unique_undirected_edges: 663
  - self_loops: 80
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 80

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM90.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 90
  - declared_edges: 531
  - edge_records: 531
  - unique_undirected_edges: 441
  - self_loops: 90
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 90

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM90a.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 90
  - declared_edges: 879
  - edge_records: 879
  - unique_undirected_edges: 789
  - self_loops: 90
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 90

### `instances/coloring/bandwidth_multicolor/GEOM/GEOM90b.col`

- kind: `ascii_dimacs`
- issues: self_loops, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 90
  - declared_edges: 950
  - edge_records: 950
  - unique_undirected_edges: 860
  - self_loops: 90
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 90

### `instances/coloring/bandwidth_multicolor/Instances_g/DSJC500.9g.col`

- kind: `ascii_dimacs`
- issues: edge_record_count_mismatch
  - declared_vertices: 500
  - declared_edges: 224874
  - edge_records: 112437
  - unique_undirected_edges: 112437
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/coloring/bandwidth_multicolor/Instances_g/DSJC500.9gb.col`

- kind: `ascii_dimacs`
- issues: edge_record_count_mismatch
  - declared_vertices: 500
  - declared_edges: 224874
  - edge_records: 112437
  - unique_undirected_edges: 112437
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/coloring/bandwidth_multicolor/Instances_g/abb313GPIAg.col`

- kind: `ascii_dimacs`
- issues: edge_record_count_mismatch, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 1557
  - declared_edges: 53356
  - edge_records: 46546
  - unique_undirected_edges: 46546
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1557

### `instances/coloring/bandwidth_multicolor/Instances_g/abb313GPIAgb.col`

- kind: `ascii_dimacs`
- issues: edge_record_count_mismatch, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 1557
  - declared_edges: 53356
  - edge_records: 46546
  - unique_undirected_edges: 46546
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1557

### `instances/coloring/bandwidth_multicolor/Instances_g/annag.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 138
  - declared_edges: 986
  - edge_records: 986
  - unique_undirected_edges: 493
  - self_loops: 0
  - both_directions_present: 493
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 138

### `instances/coloring/bandwidth_multicolor/Instances_g/annagb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 138
  - declared_edges: 986
  - edge_records: 986
  - unique_undirected_edges: 493
  - self_loops: 0
  - both_directions_present: 493
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 138

### `instances/coloring/bandwidth_multicolor/Instances_g/ash331GPIAg.col`

- kind: `ascii_dimacs`
- issues: duplicate_edge_records, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 662
  - declared_edges: 4185
  - edge_records: 4185
  - unique_undirected_edges: 4181
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 4
  - max_vertex_id: 662

### `instances/coloring/bandwidth_multicolor/Instances_g/ash331GPIAgb.col`

- kind: `ascii_dimacs`
- issues: duplicate_edge_records, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 662
  - declared_edges: 4185
  - edge_records: 4185
  - unique_undirected_edges: 4181
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 4
  - max_vertex_id: 662

### `instances/coloring/bandwidth_multicolor/Instances_g/davidg.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 87
  - declared_edges: 812
  - edge_records: 812
  - unique_undirected_edges: 406
  - self_loops: 0
  - both_directions_present: 406
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 87

### `instances/coloring/bandwidth_multicolor/Instances_g/davidgb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 87
  - declared_edges: 812
  - edge_records: 812
  - unique_undirected_edges: 406
  - self_loops: 0
  - both_directions_present: 406
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 87

### `instances/coloring/bandwidth_multicolor/Instances_g/games120g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 120
  - declared_edges: 1276
  - edge_records: 1276
  - unique_undirected_edges: 638
  - self_loops: 0
  - both_directions_present: 638
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 120

### `instances/coloring/bandwidth_multicolor/Instances_g/games120gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 120
  - declared_edges: 1276
  - edge_records: 1276
  - unique_undirected_edges: 638
  - self_loops: 0
  - both_directions_present: 638
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 120

### `instances/coloring/bandwidth_multicolor/Instances_g/homerg.col`

- kind: `ascii_dimacs`
- issues: self_loops, both_uv_and_vu_present, duplicate_edge_records, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 561
  - declared_edges: 3258
  - edge_records: 3258
  - unique_undirected_edges: 1628
  - self_loops: 2
  - both_directions_present: 1628
  - raw_duplicate_edge_records: 1
  - max_vertex_id: 561

### `instances/coloring/bandwidth_multicolor/Instances_g/homergb.col`

- kind: `ascii_dimacs`
- issues: self_loops, both_uv_and_vu_present, duplicate_edge_records, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 561
  - declared_edges: 3258
  - edge_records: 3258
  - unique_undirected_edges: 1628
  - self_loops: 2
  - both_directions_present: 1628
  - raw_duplicate_edge_records: 1
  - max_vertex_id: 561

### `instances/coloring/bandwidth_multicolor/Instances_g/huckg.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 74
  - declared_edges: 602
  - edge_records: 602
  - unique_undirected_edges: 301
  - self_loops: 0
  - both_directions_present: 301
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 74

### `instances/coloring/bandwidth_multicolor/Instances_g/huckgb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 74
  - declared_edges: 602
  - edge_records: 602
  - unique_undirected_edges: 301
  - self_loops: 0
  - both_directions_present: 301
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 74

### `instances/coloring/bandwidth_multicolor/Instances_g/jeang.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 80
  - declared_edges: 508
  - edge_records: 508
  - unique_undirected_edges: 254
  - self_loops: 0
  - both_directions_present: 254
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 80

### `instances/coloring/bandwidth_multicolor/Instances_g/jeangb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 80
  - declared_edges: 508
  - edge_records: 508
  - unique_undirected_edges: 254
  - self_loops: 0
  - both_directions_present: 254
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 80

### `instances/coloring/bandwidth_multicolor/Instances_g/miles1000g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 6432
  - edge_records: 6432
  - unique_undirected_edges: 3216
  - self_loops: 0
  - both_directions_present: 3216
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/miles1000gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 6432
  - edge_records: 6432
  - unique_undirected_edges: 3216
  - self_loops: 0
  - both_directions_present: 3216
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/miles1500g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 10396
  - edge_records: 10396
  - unique_undirected_edges: 5198
  - self_loops: 0
  - both_directions_present: 5198
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/miles1500gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 10396
  - edge_records: 10396
  - unique_undirected_edges: 5198
  - self_loops: 0
  - both_directions_present: 5198
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/miles250g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 774
  - edge_records: 774
  - unique_undirected_edges: 387
  - self_loops: 0
  - both_directions_present: 387
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/miles250gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 774
  - edge_records: 774
  - unique_undirected_edges: 387
  - self_loops: 0
  - both_directions_present: 387
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/miles500g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 2340
  - edge_records: 2340
  - unique_undirected_edges: 1170
  - self_loops: 0
  - both_directions_present: 1170
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/miles500gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 2340
  - edge_records: 2340
  - unique_undirected_edges: 1170
  - self_loops: 0
  - both_directions_present: 1170
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/miles750g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 4226
  - edge_records: 4226
  - unique_undirected_edges: 2113
  - self_loops: 0
  - both_directions_present: 2113
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/miles750gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 4226
  - edge_records: 4226
  - unique_undirected_edges: 2113
  - self_loops: 0
  - both_directions_present: 2113
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/bandwidth_multicolor/Instances_g/queen10_10g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 100
  - declared_edges: 2940
  - edge_records: 2940
  - unique_undirected_edges: 1470
  - self_loops: 0
  - both_directions_present: 1470
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 100

### `instances/coloring/bandwidth_multicolor/Instances_g/queen10_10gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 100
  - declared_edges: 2940
  - edge_records: 2940
  - unique_undirected_edges: 1470
  - self_loops: 0
  - both_directions_present: 1470
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 100

### `instances/coloring/bandwidth_multicolor/Instances_g/queen11_11g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 121
  - declared_edges: 3960
  - edge_records: 3960
  - unique_undirected_edges: 1980
  - self_loops: 0
  - both_directions_present: 1980
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 121

### `instances/coloring/bandwidth_multicolor/Instances_g/queen11_11gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 121
  - declared_edges: 3960
  - edge_records: 3960
  - unique_undirected_edges: 1980
  - self_loops: 0
  - both_directions_present: 1980
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 121

### `instances/coloring/bandwidth_multicolor/Instances_g/queen12_12g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 144
  - declared_edges: 5192
  - edge_records: 5192
  - unique_undirected_edges: 2596
  - self_loops: 0
  - both_directions_present: 2596
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 144

### `instances/coloring/bandwidth_multicolor/Instances_g/queen12_12gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 144
  - declared_edges: 5192
  - edge_records: 5192
  - unique_undirected_edges: 2596
  - self_loops: 0
  - both_directions_present: 2596
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 144

### `instances/coloring/bandwidth_multicolor/Instances_g/queen13_13g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 169
  - declared_edges: 6656
  - edge_records: 6656
  - unique_undirected_edges: 3328
  - self_loops: 0
  - both_directions_present: 3328
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 169

### `instances/coloring/bandwidth_multicolor/Instances_g/queen13_13gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 169
  - declared_edges: 6656
  - edge_records: 6656
  - unique_undirected_edges: 3328
  - self_loops: 0
  - both_directions_present: 3328
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 169

### `instances/coloring/bandwidth_multicolor/Instances_g/queen14_14g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 196
  - declared_edges: 8372
  - edge_records: 8372
  - unique_undirected_edges: 4186
  - self_loops: 0
  - both_directions_present: 4186
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 196

### `instances/coloring/bandwidth_multicolor/Instances_g/queen14_14gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 196
  - declared_edges: 8372
  - edge_records: 8372
  - unique_undirected_edges: 4186
  - self_loops: 0
  - both_directions_present: 4186
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 196

### `instances/coloring/bandwidth_multicolor/Instances_g/queen15_15g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 225
  - declared_edges: 10360
  - edge_records: 10360
  - unique_undirected_edges: 5180
  - self_loops: 0
  - both_directions_present: 5180
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 225

### `instances/coloring/bandwidth_multicolor/Instances_g/queen15_15gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 225
  - declared_edges: 10360
  - edge_records: 10360
  - unique_undirected_edges: 5180
  - self_loops: 0
  - both_directions_present: 5180
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 225

### `instances/coloring/bandwidth_multicolor/Instances_g/queen16_16g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 256
  - declared_edges: 12640
  - edge_records: 12640
  - unique_undirected_edges: 6320
  - self_loops: 0
  - both_directions_present: 6320
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 256

### `instances/coloring/bandwidth_multicolor/Instances_g/queen16_16gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 256
  - declared_edges: 12640
  - edge_records: 12640
  - unique_undirected_edges: 6320
  - self_loops: 0
  - both_directions_present: 6320
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 256

### `instances/coloring/bandwidth_multicolor/Instances_g/queen5_5g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 25
  - declared_edges: 320
  - edge_records: 320
  - unique_undirected_edges: 160
  - self_loops: 0
  - both_directions_present: 160
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 25

### `instances/coloring/bandwidth_multicolor/Instances_g/queen5_5gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 25
  - declared_edges: 320
  - edge_records: 320
  - unique_undirected_edges: 160
  - self_loops: 0
  - both_directions_present: 160
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 25

### `instances/coloring/bandwidth_multicolor/Instances_g/queen6_6g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 36
  - declared_edges: 580
  - edge_records: 580
  - unique_undirected_edges: 290
  - self_loops: 0
  - both_directions_present: 290
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 36

### `instances/coloring/bandwidth_multicolor/Instances_g/queen6_6gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 36
  - declared_edges: 580
  - edge_records: 580
  - unique_undirected_edges: 290
  - self_loops: 0
  - both_directions_present: 290
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 36

### `instances/coloring/bandwidth_multicolor/Instances_g/queen7_7g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 49
  - declared_edges: 952
  - edge_records: 952
  - unique_undirected_edges: 476
  - self_loops: 0
  - both_directions_present: 476
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 49

### `instances/coloring/bandwidth_multicolor/Instances_g/queen7_7gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 49
  - declared_edges: 952
  - edge_records: 952
  - unique_undirected_edges: 476
  - self_loops: 0
  - both_directions_present: 476
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 49

### `instances/coloring/bandwidth_multicolor/Instances_g/queen8_12g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 96
  - declared_edges: 2736
  - edge_records: 2736
  - unique_undirected_edges: 1368
  - self_loops: 0
  - both_directions_present: 1368
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 96

### `instances/coloring/bandwidth_multicolor/Instances_g/queen8_12gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 96
  - declared_edges: 2736
  - edge_records: 2736
  - unique_undirected_edges: 1368
  - self_loops: 0
  - both_directions_present: 1368
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 96

### `instances/coloring/bandwidth_multicolor/Instances_g/queen8_8g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 64
  - declared_edges: 1456
  - edge_records: 1456
  - unique_undirected_edges: 728
  - self_loops: 0
  - both_directions_present: 728
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 64

### `instances/coloring/bandwidth_multicolor/Instances_g/queen8_8gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 64
  - declared_edges: 1456
  - edge_records: 1456
  - unique_undirected_edges: 728
  - self_loops: 0
  - both_directions_present: 728
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 64

### `instances/coloring/bandwidth_multicolor/Instances_g/queen9_9g.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 81
  - declared_edges: 2112
  - edge_records: 2112
  - unique_undirected_edges: 1056
  - self_loops: 0
  - both_directions_present: 1056
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 81

### `instances/coloring/bandwidth_multicolor/Instances_g/queen9_9gb.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 81
  - declared_edges: 2112
  - edge_records: 2112
  - unique_undirected_edges: 1056
  - self_loops: 0
  - both_directions_present: 1056
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 81

### `instances/coloring/graph_color/DSJC1000.5.clq`

- kind: `ascii_dimacs`
- issues: edge_record_count_mismatch
  - declared_vertices: 1000
  - declared_edges: 499652
  - edge_records: 249826
  - unique_undirected_edges: 249826
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1000

### `instances/coloring/graph_color/DSJC500.5.clq`

- kind: `ascii_dimacs`
- issues: edge_record_count_mismatch
  - declared_vertices: 500
  - declared_edges: 125248
  - edge_records: 62624
  - unique_undirected_edges: 62624
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/coloring/graph_color/DSJC500.9.col`

- kind: `ascii_dimacs`
- issues: edge_record_count_mismatch
  - declared_vertices: 500
  - declared_edges: 224874
  - edge_records: 112437
  - unique_undirected_edges: 112437
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/coloring/graph_color/abb313GPIA.col`

- kind: `ascii_dimacs`
- issues: duplicate_edge_records, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 1557
  - declared_edges: 65390
  - edge_records: 65390
  - unique_undirected_edges: 53356
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 12034
  - max_vertex_id: 1557

### `instances/coloring/graph_color/anna.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 138
  - declared_edges: 986
  - edge_records: 986
  - unique_undirected_edges: 493
  - self_loops: 0
  - both_directions_present: 493
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 138

### `instances/coloring/graph_color/ash331GPIA.col`

- kind: `ascii_dimacs`
- issues: duplicate_edge_records, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 662
  - declared_edges: 4185
  - edge_records: 4185
  - unique_undirected_edges: 4181
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 4
  - max_vertex_id: 662

### `instances/coloring/graph_color/david.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 87
  - declared_edges: 812
  - edge_records: 812
  - unique_undirected_edges: 406
  - self_loops: 0
  - both_directions_present: 406
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 87

### `instances/coloring/graph_color/games120.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 120
  - declared_edges: 1276
  - edge_records: 1276
  - unique_undirected_edges: 638
  - self_loops: 0
  - both_directions_present: 638
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 120

### `instances/coloring/graph_color/homer.col`

- kind: `ascii_dimacs`
- issues: self_loops, both_uv_and_vu_present, duplicate_edge_records, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 561
  - declared_edges: 3258
  - edge_records: 3258
  - unique_undirected_edges: 1628
  - self_loops: 2
  - both_directions_present: 1628
  - raw_duplicate_edge_records: 1
  - max_vertex_id: 561

### `instances/coloring/graph_color/huck.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 74
  - declared_edges: 602
  - edge_records: 602
  - unique_undirected_edges: 301
  - self_loops: 0
  - both_directions_present: 301
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 74

### `instances/coloring/graph_color/jean.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 80
  - declared_edges: 508
  - edge_records: 508
  - unique_undirected_edges: 254
  - self_loops: 0
  - both_directions_present: 254
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 80

### `instances/coloring/graph_color/miles1000.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 6432
  - edge_records: 6432
  - unique_undirected_edges: 3216
  - self_loops: 0
  - both_directions_present: 3216
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/graph_color/miles1500.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 10396
  - edge_records: 10396
  - unique_undirected_edges: 5198
  - self_loops: 0
  - both_directions_present: 5198
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/graph_color/miles250.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 774
  - edge_records: 774
  - unique_undirected_edges: 387
  - self_loops: 0
  - both_directions_present: 387
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/graph_color/miles500.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 2340
  - edge_records: 2340
  - unique_undirected_edges: 1170
  - self_loops: 0
  - both_directions_present: 1170
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/graph_color/miles750.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 128
  - declared_edges: 4226
  - edge_records: 4226
  - unique_undirected_edges: 2113
  - self_loops: 0
  - both_directions_present: 2113
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 128

### `instances/coloring/graph_color/queen10_10.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 100
  - declared_edges: 2940
  - edge_records: 2940
  - unique_undirected_edges: 1470
  - self_loops: 0
  - both_directions_present: 1470
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 100

### `instances/coloring/graph_color/queen11_11.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 121
  - declared_edges: 3960
  - edge_records: 3960
  - unique_undirected_edges: 1980
  - self_loops: 0
  - both_directions_present: 1980
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 121

### `instances/coloring/graph_color/queen12_12.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 144
  - declared_edges: 5192
  - edge_records: 5192
  - unique_undirected_edges: 2596
  - self_loops: 0
  - both_directions_present: 2596
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 144

### `instances/coloring/graph_color/queen13_13.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 169
  - declared_edges: 6656
  - edge_records: 6656
  - unique_undirected_edges: 3328
  - self_loops: 0
  - both_directions_present: 3328
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 169

### `instances/coloring/graph_color/queen14_14.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 196
  - declared_edges: 8372
  - edge_records: 8372
  - unique_undirected_edges: 4186
  - self_loops: 0
  - both_directions_present: 4186
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 196

### `instances/coloring/graph_color/queen15_15.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 225
  - declared_edges: 10360
  - edge_records: 10360
  - unique_undirected_edges: 5180
  - self_loops: 0
  - both_directions_present: 5180
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 225

### `instances/coloring/graph_color/queen16_16.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 256
  - declared_edges: 12640
  - edge_records: 12640
  - unique_undirected_edges: 6320
  - self_loops: 0
  - both_directions_present: 6320
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 256

### `instances/coloring/graph_color/queen5_5.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 25
  - declared_edges: 320
  - edge_records: 320
  - unique_undirected_edges: 160
  - self_loops: 0
  - both_directions_present: 160
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 25

### `instances/coloring/graph_color/queen6_6.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 36
  - declared_edges: 580
  - edge_records: 580
  - unique_undirected_edges: 290
  - self_loops: 0
  - both_directions_present: 290
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 36

### `instances/coloring/graph_color/queen7_7.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 49
  - declared_edges: 952
  - edge_records: 952
  - unique_undirected_edges: 476
  - self_loops: 0
  - both_directions_present: 476
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 49

### `instances/coloring/graph_color/queen8_12.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 96
  - declared_edges: 2736
  - edge_records: 2736
  - unique_undirected_edges: 1368
  - self_loops: 0
  - both_directions_present: 1368
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 96

### `instances/coloring/graph_color/queen8_8.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 64
  - declared_edges: 1456
  - edge_records: 1456
  - unique_undirected_edges: 728
  - self_loops: 0
  - both_directions_present: 728
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 64

### `instances/coloring/graph_color/queen9_9.col`

- kind: `ascii_dimacs`
- issues: both_uv_and_vu_present
  - declared_vertices: 81
  - declared_edges: 2112
  - edge_records: 2112
  - unique_undirected_edges: 1056
  - self_loops: 0
  - both_directions_present: 1056
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 81

### `instances/coloring/graph_color/will199GPIA.col`

- kind: `ascii_dimacs`
- issues: duplicate_edge_records, declared_edges_disagree_with_unique_undirected
  - declared_vertices: 701
  - declared_edges: 7065
  - edge_records: 7065
  - unique_undirected_edges: 6772
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 293
  - max_vertex_id: 701

### `instances/coloring/graph_color_bin_format/1-Insertions_4.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 67
  - declared_edges: 232
  - decoded_undirected_edges: 200
  - decoded_self_loops: 7
  - expected_body_bytes: 315
  - actual_body_bytes: 314

### `instances/coloring/graph_color_bin_format/1-Insertions_5.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 202
  - declared_edges: 1227
  - decoded_undirected_edges: 1159
  - decoded_self_loops: 17
  - expected_body_bytes: 2652
  - actual_body_bytes: 2651

### `instances/coloring/graph_color_bin_format/1-Insertions_6.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 607
  - declared_edges: 6337
  - decoded_undirected_edges: 6198
  - decoded_self_loops: 34
  - expected_body_bytes: 23332
  - actual_body_bytes: 23331

### `instances/coloring/graph_color_bin_format/2-Insertions_3.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 37
  - declared_edges: 72
  - decoded_undirected_edges: 58
  - decoded_self_loops: 5
  - expected_body_bytes: 105
  - actual_body_bytes: 104

### `instances/coloring/graph_color_bin_format/2-Insertions_4.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 149
  - declared_edges: 541
  - decoded_undirected_edges: 509
  - decoded_self_loops: 8
  - expected_body_bytes: 1463
  - actual_body_bytes: 1462

### `instances/coloring/graph_color_bin_format/2-Insertions_5.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 597
  - declared_edges: 3936
  - decoded_undirected_edges: 3869
  - decoded_self_loops: 15
  - expected_body_bytes: 22575
  - actual_body_bytes: 22574

### `instances/coloring/graph_color_bin_format/3-Insertions_3.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 56
  - declared_edges: 110
  - decoded_undirected_edges: 97
  - decoded_self_loops: 5
  - expected_body_bytes: 224
  - actual_body_bytes: 223

### `instances/coloring/graph_color_bin_format/3-Insertions_4.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 281
  - declared_edges: 1046
  - decoded_undirected_edges: 1015
  - decoded_self_loops: 10
  - expected_body_bytes: 5076
  - actual_body_bytes: 5075

### `instances/coloring/graph_color_bin_format/3-Insertions_5.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 1406
  - declared_edges: 9695
  - decoded_undirected_edges: 9628
  - decoded_self_loops: 16
  - expected_body_bytes: 124256
  - actual_body_bytes: 124255

### `instances/coloring/graph_color_bin_format/4-Insertions_3.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 79
  - declared_edges: 156
  - decoded_undirected_edges: 142
  - decoded_self_loops: 5
  - expected_body_bytes: 430
  - actual_body_bytes: 429

### `instances/coloring/graph_color_bin_format/4-Insertions_4.col.b`

- kind: `binary_dimacs`
- issues: binary_body_length_mismatch, self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 475
  - declared_edges: 1795
  - decoded_undirected_edges: 1764
  - decoded_self_loops: 8
  - expected_body_bytes: 14340
  - actual_body_bytes: 14339

### `instances/coloring/graph_color_bin_format/DSJC500.9.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 500
  - declared_edges: 224874
  - decoded_undirected_edges: 112437
  - decoded_self_loops: 0
  - expected_body_bytes: 15876
  - actual_body_bytes: 15876

### `instances/coloring/graph_color_bin_format/abb313GPIA.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 1557
  - declared_edges: 65390
  - decoded_undirected_edges: 53356
  - decoded_self_loops: 0
  - expected_body_bytes: 152295
  - actual_body_bytes: 152295

### `instances/coloring/graph_color_bin_format/anna.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 138
  - declared_edges: 986
  - decoded_undirected_edges: 493
  - decoded_self_loops: 0
  - expected_body_bytes: 1260
  - actual_body_bytes: 1260

### `instances/coloring/graph_color_bin_format/ash331GPIA.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 662
  - declared_edges: 4185
  - decoded_undirected_edges: 4181
  - decoded_self_loops: 0
  - expected_body_bytes: 27722
  - actual_body_bytes: 27722

### `instances/coloring/graph_color_bin_format/david.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 87
  - declared_edges: 812
  - decoded_undirected_edges: 406
  - decoded_self_loops: 0
  - expected_body_bytes: 517
  - actual_body_bytes: 517

### `instances/coloring/graph_color_bin_format/games120.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 120
  - declared_edges: 1276
  - decoded_undirected_edges: 638
  - decoded_self_loops: 0
  - expected_body_bytes: 960
  - actual_body_bytes: 960

### `instances/coloring/graph_color_bin_format/homer.col.b`

- kind: `binary_dimacs`
- issues: self_loops, declared_edges_disagree_with_decoded
  - declared_vertices: 561
  - declared_edges: 3258
  - decoded_undirected_edges: 1628
  - decoded_self_loops: 1
  - expected_body_bytes: 19951
  - actual_body_bytes: 19951

### `instances/coloring/graph_color_bin_format/huck.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 74
  - declared_edges: 602
  - decoded_undirected_edges: 301
  - decoded_self_loops: 0
  - expected_body_bytes: 380
  - actual_body_bytes: 380

### `instances/coloring/graph_color_bin_format/jean.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 80
  - declared_edges: 508
  - decoded_undirected_edges: 254
  - decoded_self_loops: 0
  - expected_body_bytes: 440
  - actual_body_bytes: 440

### `instances/coloring/graph_color_bin_format/miles1000.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 128
  - declared_edges: 6432
  - decoded_undirected_edges: 3216
  - decoded_self_loops: 0
  - expected_body_bytes: 1088
  - actual_body_bytes: 1088

### `instances/coloring/graph_color_bin_format/miles1500.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 128
  - declared_edges: 10396
  - decoded_undirected_edges: 5198
  - decoded_self_loops: 0
  - expected_body_bytes: 1088
  - actual_body_bytes: 1088

### `instances/coloring/graph_color_bin_format/miles250.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 128
  - declared_edges: 774
  - decoded_undirected_edges: 387
  - decoded_self_loops: 0
  - expected_body_bytes: 1088
  - actual_body_bytes: 1088

### `instances/coloring/graph_color_bin_format/miles500.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 128
  - declared_edges: 2340
  - decoded_undirected_edges: 1170
  - decoded_self_loops: 0
  - expected_body_bytes: 1088
  - actual_body_bytes: 1088

### `instances/coloring/graph_color_bin_format/miles750.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 128
  - declared_edges: 4226
  - decoded_undirected_edges: 2113
  - decoded_self_loops: 0
  - expected_body_bytes: 1088
  - actual_body_bytes: 1088

### `instances/coloring/graph_color_bin_format/queen10_10.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 100
  - declared_edges: 2940
  - decoded_undirected_edges: 1470
  - decoded_self_loops: 0
  - expected_body_bytes: 676
  - actual_body_bytes: 676

### `instances/coloring/graph_color_bin_format/queen11_11.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 121
  - declared_edges: 3960
  - decoded_undirected_edges: 1980
  - decoded_self_loops: 0
  - expected_body_bytes: 976
  - actual_body_bytes: 976

### `instances/coloring/graph_color_bin_format/queen12_12.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 144
  - declared_edges: 5192
  - decoded_undirected_edges: 2596
  - decoded_self_loops: 0
  - expected_body_bytes: 1368
  - actual_body_bytes: 1368

### `instances/coloring/graph_color_bin_format/queen13_13.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 169
  - declared_edges: 6656
  - decoded_undirected_edges: 3328
  - decoded_self_loops: 0
  - expected_body_bytes: 1870
  - actual_body_bytes: 1870

### `instances/coloring/graph_color_bin_format/queen14_14.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 196
  - declared_edges: 8372
  - decoded_undirected_edges: 4186
  - decoded_self_loops: 0
  - expected_body_bytes: 2500
  - actual_body_bytes: 2500

### `instances/coloring/graph_color_bin_format/queen15_15.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 225
  - declared_edges: 10360
  - decoded_undirected_edges: 5180
  - decoded_self_loops: 0
  - expected_body_bytes: 3277
  - actual_body_bytes: 3277

### `instances/coloring/graph_color_bin_format/queen16_16.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 256
  - declared_edges: 12640
  - decoded_undirected_edges: 6320
  - decoded_self_loops: 0
  - expected_body_bytes: 4224
  - actual_body_bytes: 4224

### `instances/coloring/graph_color_bin_format/queen5_5.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 25
  - declared_edges: 320
  - decoded_undirected_edges: 160
  - decoded_self_loops: 0
  - expected_body_bytes: 52
  - actual_body_bytes: 52

### `instances/coloring/graph_color_bin_format/queen6_6.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 36
  - declared_edges: 580
  - decoded_undirected_edges: 290
  - decoded_self_loops: 0
  - expected_body_bytes: 100
  - actual_body_bytes: 100

### `instances/coloring/graph_color_bin_format/queen7_7.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 49
  - declared_edges: 952
  - decoded_undirected_edges: 476
  - decoded_self_loops: 0
  - expected_body_bytes: 175
  - actual_body_bytes: 175

### `instances/coloring/graph_color_bin_format/queen8_12.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 96
  - declared_edges: 2736
  - decoded_undirected_edges: 1368
  - decoded_self_loops: 0
  - expected_body_bytes: 624
  - actual_body_bytes: 624

### `instances/coloring/graph_color_bin_format/queen8_8.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 64
  - declared_edges: 1456
  - decoded_undirected_edges: 728
  - decoded_self_loops: 0
  - expected_body_bytes: 288
  - actual_body_bytes: 288

### `instances/coloring/graph_color_bin_format/queen9_9.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_is_2x_decoded_directed_count
  - declared_vertices: 81
  - declared_edges: 2112
  - decoded_undirected_edges: 1056
  - decoded_self_loops: 0
  - expected_body_bytes: 451
  - actual_body_bytes: 451

### `instances/coloring/graph_color_bin_format/wap01.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 2368
  - declared_edges: 110871
  - decoded_undirected_edges: 110832
  - decoded_self_loops: 0
  - expected_body_bytes: 351648
  - actual_body_bytes: 351648

### `instances/coloring/graph_color_bin_format/wap02.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 2464
  - declared_edges: 111742
  - decoded_undirected_edges: 111703
  - decoded_self_loops: 0
  - expected_body_bytes: 380688
  - actual_body_bytes: 380688

### `instances/coloring/graph_color_bin_format/wap03.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 4730
  - declared_edges: 286722
  - decoded_undirected_edges: 286683
  - decoded_self_loops: 0
  - expected_body_bytes: 1400672
  - actual_body_bytes: 1400672

### `instances/coloring/graph_color_bin_format/wap04.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 5231
  - declared_edges: 294902
  - decoded_undirected_edges: 294863
  - decoded_self_loops: 0
  - expected_body_bytes: 1712826
  - actual_body_bytes: 1712826

### `instances/coloring/graph_color_bin_format/wap05.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 905
  - declared_edges: 43081
  - decoded_undirected_edges: 43051
  - decoded_self_loops: 0
  - expected_body_bytes: 51642
  - actual_body_bytes: 51642

### `instances/coloring/graph_color_bin_format/wap06.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 947
  - declared_edges: 43571
  - decoded_undirected_edges: 43532
  - decoded_self_loops: 0
  - expected_body_bytes: 56525
  - actual_body_bytes: 56525

### `instances/coloring/graph_color_bin_format/wap07.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 1809
  - declared_edges: 103368
  - decoded_undirected_edges: 103341
  - decoded_self_loops: 0
  - expected_body_bytes: 205435
  - actual_body_bytes: 205435

### `instances/coloring/graph_color_bin_format/wap08.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 1870
  - declared_edges: 104176
  - decoded_undirected_edges: 104088
  - decoded_self_loops: 0
  - expected_body_bytes: 219492
  - actual_body_bytes: 219492

### `instances/coloring/graph_color_bin_format/will199GPIA.col.b`

- kind: `binary_dimacs`
- issues: declared_edges_disagree_with_decoded
  - declared_vertices: 701
  - declared_edges: 7065
  - decoded_undirected_edges: 6772
  - decoded_self_loops: 0
  - expected_body_bytes: 31064
  - actual_body_bytes: 31064

### `instances/vertex_cover/clique_complement/C1000.9.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1000
  - declared_edges: 49421
  - edge_records: 49421
  - unique_undirected_edges: 49421
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1000

### `instances/vertex_cover/clique_complement/C125.9.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 125
  - declared_edges: 787
  - edge_records: 787
  - unique_undirected_edges: 787
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 125

### `instances/vertex_cover/clique_complement/C2000.5.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 2000
  - declared_edges: 999164
  - edge_records: 999164
  - unique_undirected_edges: 999164
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 2000

### `instances/vertex_cover/clique_complement/C2000.9.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 2000
  - declared_edges: 199468
  - edge_records: 199468
  - unique_undirected_edges: 199468
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 2000

### `instances/vertex_cover/clique_complement/C250.9.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 250
  - declared_edges: 3141
  - edge_records: 3141
  - unique_undirected_edges: 3141
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 250

### `instances/vertex_cover/clique_complement/C4000.5.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 4000
  - declared_edges: 3997732
  - edge_records: 3997732
  - unique_undirected_edges: 3997732
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 4000

### `instances/vertex_cover/clique_complement/C500.9.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 500
  - declared_edges: 12418
  - edge_records: 12418
  - unique_undirected_edges: 12418
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/vertex_cover/clique_complement/MANN_a27.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 378
  - declared_edges: 702
  - edge_records: 702
  - unique_undirected_edges: 702
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 378

### `instances/vertex_cover/clique_complement/MANN_a45.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1035
  - declared_edges: 1980
  - edge_records: 1980
  - unique_undirected_edges: 1980
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1035

### `instances/vertex_cover/clique_complement/MANN_a81.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 3321
  - declared_edges: 6480
  - edge_records: 6480
  - unique_undirected_edges: 6480
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 3321

### `instances/vertex_cover/clique_complement/MANN_a9.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 45
  - declared_edges: 72
  - edge_records: 72
  - unique_undirected_edges: 72
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 45

### `instances/vertex_cover/clique_complement/brock200_1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 5066
  - edge_records: 5066
  - unique_undirected_edges: 5066
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/brock200_2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 10024
  - edge_records: 10024
  - unique_undirected_edges: 10024
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/brock200_3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 7852
  - edge_records: 7852
  - unique_undirected_edges: 7852
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/brock200_4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 6811
  - edge_records: 6811
  - unique_undirected_edges: 6811
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/brock400_1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 20077
  - edge_records: 20077
  - unique_undirected_edges: 20077
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/brock400_2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 20014
  - edge_records: 20014
  - unique_undirected_edges: 20014
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/brock400_3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 20119
  - edge_records: 20119
  - unique_undirected_edges: 20119
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/brock400_4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 20035
  - edge_records: 20035
  - unique_undirected_edges: 20035
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/brock800_1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 800
  - declared_edges: 112095
  - edge_records: 112095
  - unique_undirected_edges: 112095
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 800

### `instances/vertex_cover/clique_complement/brock800_2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 800
  - declared_edges: 111434
  - edge_records: 111434
  - unique_undirected_edges: 111434
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 800

### `instances/vertex_cover/clique_complement/brock800_3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 800
  - declared_edges: 112267
  - edge_records: 112267
  - unique_undirected_edges: 112267
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 800

### `instances/vertex_cover/clique_complement/brock800_4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 800
  - declared_edges: 111957
  - edge_records: 111957
  - unique_undirected_edges: 111957
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 800

### `instances/vertex_cover/clique_complement/c-fat200-1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 18366
  - edge_records: 18366
  - unique_undirected_edges: 18366
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/c-fat200-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 16665
  - edge_records: 16665
  - unique_undirected_edges: 16665
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/c-fat200-5.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 11427
  - edge_records: 11427
  - unique_undirected_edges: 11427
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/c-fat500-1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 500
  - declared_edges: 120291
  - edge_records: 120291
  - unique_undirected_edges: 120291
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/vertex_cover/clique_complement/c-fat500-10.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 500
  - declared_edges: 78123
  - edge_records: 78123
  - unique_undirected_edges: 78123
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/vertex_cover/clique_complement/c-fat500-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 500
  - declared_edges: 115611
  - edge_records: 115611
  - unique_undirected_edges: 115611
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/vertex_cover/clique_complement/c-fat500-5.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 500
  - declared_edges: 101559
  - edge_records: 101559
  - unique_undirected_edges: 101559
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/vertex_cover/clique_complement/gen200_p0.9_44.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 1990
  - edge_records: 1990
  - unique_undirected_edges: 1990
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/gen200_p0.9_55.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 1990
  - edge_records: 1990
  - unique_undirected_edges: 1990
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/gen400_p0.9_55.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 7980
  - edge_records: 7980
  - unique_undirected_edges: 7980
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/gen400_p0.9_65.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 7980
  - edge_records: 7980
  - unique_undirected_edges: 7980
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/gen400_p0.9_75.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 7980
  - edge_records: 7980
  - unique_undirected_edges: 7980
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/hamming10-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1024
  - declared_edges: 5120
  - edge_records: 5120
  - unique_undirected_edges: 5120
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1024

### `instances/vertex_cover/clique_complement/hamming10-4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1024
  - declared_edges: 89600
  - edge_records: 89600
  - unique_undirected_edges: 89600
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1024

### `instances/vertex_cover/clique_complement/hamming6-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 64
  - declared_edges: 192
  - edge_records: 192
  - unique_undirected_edges: 192
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 64

### `instances/vertex_cover/clique_complement/hamming6-4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 64
  - declared_edges: 1312
  - edge_records: 1312
  - unique_undirected_edges: 1312
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 64

### `instances/vertex_cover/clique_complement/hamming8-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 256
  - declared_edges: 1024
  - edge_records: 1024
  - unique_undirected_edges: 1024
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 256

### `instances/vertex_cover/clique_complement/hamming8-4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 256
  - declared_edges: 11776
  - edge_records: 11776
  - unique_undirected_edges: 11776
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 256

### `instances/vertex_cover/clique_complement/johnson16-2-4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 120
  - declared_edges: 1680
  - edge_records: 1680
  - unique_undirected_edges: 1680
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 120

### `instances/vertex_cover/clique_complement/johnson32-2-4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 496
  - declared_edges: 14880
  - edge_records: 14880
  - unique_undirected_edges: 14880
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 496

### `instances/vertex_cover/clique_complement/johnson8-2-4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 28
  - declared_edges: 168
  - edge_records: 168
  - unique_undirected_edges: 168
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 28

### `instances/vertex_cover/clique_complement/johnson8-4-4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 70
  - declared_edges: 560
  - edge_records: 560
  - unique_undirected_edges: 560
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 70

### `instances/vertex_cover/clique_complement/keller4.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 171
  - declared_edges: 5100
  - edge_records: 5100
  - unique_undirected_edges: 5100
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 171

### `instances/vertex_cover/clique_complement/keller5.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 776
  - declared_edges: 74710
  - edge_records: 74710
  - unique_undirected_edges: 74710
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 776

### `instances/vertex_cover/clique_complement/keller6.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 3361
  - declared_edges: 1026582
  - edge_records: 1026582
  - unique_undirected_edges: 1026582
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 3361

### `instances/vertex_cover/clique_complement/p_hat1000-1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1000
  - declared_edges: 377247
  - edge_records: 377247
  - unique_undirected_edges: 377247
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1000

### `instances/vertex_cover/clique_complement/p_hat1000-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1000
  - declared_edges: 254701
  - edge_records: 254701
  - unique_undirected_edges: 254701
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1000

### `instances/vertex_cover/clique_complement/p_hat1000-3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1000
  - declared_edges: 127754
  - edge_records: 127754
  - unique_undirected_edges: 127754
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1000

### `instances/vertex_cover/clique_complement/p_hat1500-1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1500
  - declared_edges: 839327
  - edge_records: 839327
  - unique_undirected_edges: 839327
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1500

### `instances/vertex_cover/clique_complement/p_hat1500-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1500
  - declared_edges: 555290
  - edge_records: 555290
  - unique_undirected_edges: 555290
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1500

### `instances/vertex_cover/clique_complement/p_hat1500-3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1500
  - declared_edges: 277006
  - edge_records: 277006
  - unique_undirected_edges: 277006
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1500

### `instances/vertex_cover/clique_complement/p_hat300-1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 300
  - declared_edges: 33917
  - edge_records: 33917
  - unique_undirected_edges: 33917
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 300

### `instances/vertex_cover/clique_complement/p_hat300-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 300
  - declared_edges: 22922
  - edge_records: 22922
  - unique_undirected_edges: 22922
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 300

### `instances/vertex_cover/clique_complement/p_hat300-3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 300
  - declared_edges: 11460
  - edge_records: 11460
  - unique_undirected_edges: 11460
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 300

### `instances/vertex_cover/clique_complement/p_hat500-1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 500
  - declared_edges: 93181
  - edge_records: 93181
  - unique_undirected_edges: 93181
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/vertex_cover/clique_complement/p_hat500-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 500
  - declared_edges: 61804
  - edge_records: 61804
  - unique_undirected_edges: 61804
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/vertex_cover/clique_complement/p_hat500-3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 500
  - declared_edges: 30950
  - edge_records: 30950
  - unique_undirected_edges: 30950
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 500

### `instances/vertex_cover/clique_complement/p_hat700-1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 700
  - declared_edges: 183651
  - edge_records: 183651
  - unique_undirected_edges: 183651
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 700

### `instances/vertex_cover/clique_complement/p_hat700-2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 700
  - declared_edges: 122922
  - edge_records: 122922
  - unique_undirected_edges: 122922
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 700

### `instances/vertex_cover/clique_complement/p_hat700-3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 700
  - declared_edges: 61640
  - edge_records: 61640
  - unique_undirected_edges: 61640
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 700

### `instances/vertex_cover/clique_complement/san1000.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 1000
  - declared_edges: 249000
  - edge_records: 249000
  - unique_undirected_edges: 249000
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 1000

### `instances/vertex_cover/clique_complement/san200_0.7_1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 5970
  - edge_records: 5970
  - unique_undirected_edges: 5970
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/san200_0.7_2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 5970
  - edge_records: 5970
  - unique_undirected_edges: 5970
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/san200_0.9_1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 1990
  - edge_records: 1990
  - unique_undirected_edges: 1990
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/san200_0.9_2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 1990
  - edge_records: 1990
  - unique_undirected_edges: 1990
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/san200_0.9_3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 1990
  - edge_records: 1990
  - unique_undirected_edges: 1990
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/san400_0.5_1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 39900
  - edge_records: 39900
  - unique_undirected_edges: 39900
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/san400_0.7_1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 23940
  - edge_records: 23940
  - unique_undirected_edges: 23940
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/san400_0.7_2.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 23940
  - edge_records: 23940
  - unique_undirected_edges: 23940
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/san400_0.7_3.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 23940
  - edge_records: 23940
  - unique_undirected_edges: 23940
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/san400_0.9_1.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 7980
  - edge_records: 7980
  - unique_undirected_edges: 7980
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/sanr200_0.7.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 6032
  - edge_records: 6032
  - unique_undirected_edges: 6032
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/sanr200_0.9.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 200
  - declared_edges: 2037
  - edge_records: 2037
  - unique_undirected_edges: 2037
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 200

### `instances/vertex_cover/clique_complement/sanr400_0.5.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 39816
  - edge_records: 39816
  - unique_undirected_edges: 39816
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

### `instances/vertex_cover/clique_complement/sanr400_0.7.clq-compliment.txt`

- kind: `ascii_dimacs`
- issues: nonstandard_p_prefixed_edge_lines
  - declared_vertices: 400
  - declared_edges: 23931
  - edge_records: 23931
  - unique_undirected_edges: 23931
  - self_loops: 0
  - both_directions_present: 0
  - raw_duplicate_edge_records: 0
  - max_vertex_id: 400

