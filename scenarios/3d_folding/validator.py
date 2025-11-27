#!/usr/bin/env python3
"""
Validator for 3D Folding dataset.
"""

import json
import os
from typing import Dict, List

from generator import ThreeDFoldingGenerator, PolyhedronTopology, FacePosition


def validate_dataset(path: str = "../../data/3d_folding/3d_folding_dataset.json") -> bool:
    if not os.path.exists(path):
        print(f"Dataset not found: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"=== Validating {path} ===")
    print(f"Total samples: {len(data)}")

    topology = PolyhedronTopology()
    errors: List[str] = []

    for sample in data:
        sid = sample.get("id", "<unknown>")
        diff = sample.get("difficulty")
        poly_type = sample.get("polyhedron_type")
        
        if diff not in (1, 2, 3):
            errors.append(f"{sid}: invalid difficulty {diff}")
            continue

        if poly_type not in ['cube', 'tetrahedron', 'incomplete_cube']:
            errors.append(f"{sid}: invalid polyhedron_type {poly_type}")
            continue

        for field in ["ascii_net", "face_symbols", "questions"]:
            if field not in sample:
                errors.append(f"{sid}: missing field '{field}'")
                continue

        face_symbols = sample["face_symbols"]
        missing_faces = sample.get("missing_faces", [])
        missing_set = set(missing_faces)

        # Validate questions
        for q in sample["questions"]:
            qtype = q.get("type")
            ans = q.get("answer")
            meta = q.get("meta", {})

            if qtype == "opposite_face":
                face_name = meta.get("face")
                opposite_missing = meta.get("opposite_missing", False)
                
                try:
                    face = FacePosition(face_name)
                    expected_opposite = topology.cube_opposites[face]
                    
                    if opposite_missing or expected_opposite.value in missing_set:
                        if ans != "no opposite face":
                            errors.append(f"{sid}: opposite_face should be 'no opposite face' when missing")
                    else:
                        expected_symbol = face_symbols[expected_opposite.value]
                        if ans != expected_symbol:
                            errors.append(f"{sid}: opposite_face answer mismatch")
                except Exception as e:
                    errors.append(f"{sid}: opposite_face validation error: {e}")

            elif qtype == "rotation_reasoning":
                front_face = meta.get("front_face")
                top_face = meta.get("top_face")
                
                try:
                    front = FacePosition(front_face)
                    top = FacePosition(top_face)
                    
                    if (front, top) in topology.cube_rotations:
                        expected_right = topology.cube_rotations[(front, top)]
                        expected_symbol = face_symbols[expected_right.value]
                        
                        if ans != expected_symbol:
                            errors.append(f"{sid}: rotation_reasoning answer mismatch")
                except Exception as e:
                    errors.append(f"{sid}: rotation_reasoning validation error: {e}")

            elif qtype == "tetra_adjacency":
                face_name = meta.get("face")
                
                try:
                    face = FacePosition(face_name)
                    expected_neighbors = topology.tetra_adjacencies[face]
                    expected_symbols = [face_symbols[n.value] for n in expected_neighbors]
                    
                    ans_symbols = [s.strip() for s in ans.split(",")]
                    if sorted(ans_symbols) != sorted(expected_symbols):
                        errors.append(f"{sid}: tetra_adjacency answer mismatch")
                except Exception as e:
                    errors.append(f"{sid}: tetra_adjacency validation error: {e}")

            elif qtype == "tetra_orientation":
                remaining_symbols = meta.get("remaining_symbols", [])
                ans_symbols = [s.strip() for s in ans.split(",")]
                
                if sorted(ans_symbols) != sorted(remaining_symbols):
                    errors.append(f"{sid}: tetra_orientation answer mismatch")

            else:
                errors.append(f"{sid}: unknown question type {qtype}")

    if errors:
        print(f"\nFound {len(errors)} errors:")
        for e in errors[:20]:
            print(" -", e)
        if len(errors) > 20:
            print(" ... and", len(errors) - 20, "more")
        return False

    print("\n✅ Dataset is consistent.")
    return True


if __name__ == "__main__":
    ok = validate_dataset()
    if not ok:
        raise SystemExit(1)
