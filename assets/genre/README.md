# assets/genre — the 1863 genre (Duet Round 4, the genre smith)

`round4-genre-smith.md` is the master document: Part A the genre guide (the style law for
1863 Adams County in the July-2 sector), Part B the four Foundry builders in full, Part C
the refinement protocol and the adoption gate for local-model variants.

The builders, standalone (identical to Part B, verbatim):

- `fence_wall.py` — worm fence / post-and-rail / stone wall, one family, with the
  crossing-cost readout (Stage 5 item 17).
- `farmstead.py` — Pennsylvania farmhouse + bank barn, one placed unit with yard logic.
- `napoleon.py` — M1857 12-pdr Napoleon + limber, one placed unit.
- `orchard.py` — orchard blocks in rows + singular witness hardwoods, one grammar.

Doctrine: seed + params ARE the asset; geometry is a cache. Invariant blocks in the code
are hashed by the adoption gate (Part C, G1) — do not edit them outside the gate.

FIRST ACT before any mint: run each builder's `--selftest` under the Thor's Blender 4.0.2
and compare hashes against the table at the top of the master document. The builders were
run by Duet on bpy 4.2.0 (the 4.0 wheel was unreachable from its session); until the 4.0.2
selftests pass, the code is "run on 4.2.0, untested on 4.0.2".
