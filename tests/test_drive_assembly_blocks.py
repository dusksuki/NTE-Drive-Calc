# 验证已保存驱动盘矩阵可转换为装配块坐标数据。
"""Tests for extracting assembly blocks from saved equipped_state data."""

import json
import tempfile
import unittest
from pathlib import Path


class DriveAssemblyBlockTests(unittest.TestCase):
    def test_extracts_numbered_blocks_with_board_relative_offsets(self):
        from src.features.drive_assembly.blocks import extract_drive_blocks_from_state

        state = {
            "角色A": {
                "blueprint_priority": 7,
                "total_score": 88.8,
                "blueprint_layout": [
                    ["0", "A", "A", "XX", "C"],
                    ["B", "A", "0", "C", "C"],
                    ["B", "0", "D", "D", "0"],
                    ["0", "0", "0", "D", "0"],
                    ["E", "E", "0", "0", "0"],
                ],
                "equipped_drives": [
                    {"uid": "drive-a", "shape_id": "H_2"},
                    {"uid": "drive-c", "shape_id": "L_3"},
                    {"uid": "drive-b", "shape_id": "V_2"},
                    {"uid": "drive-d", "shape_id": "S_4"},
                    {"uid": "drive-e", "shape_id": "I_2"},
                ],
            }
        }

        blocks = extract_drive_blocks_from_state(state)

        self.assertEqual(["A", "C", "B", "D", "E"], [block["matrix_name"] for block in blocks])
        self.assertEqual([1, 2, 3, 4, 5], [block["block_id"] for block in blocks])
        self.assertEqual([(1, 2), (1, 3), (2, 2)], blocks[0]["cells"])
        self.assertEqual((1, 2), blocks[0]["top_left"])
        self.assertEqual(0, blocks[0]["left_count"])
        self.assertEqual(0, blocks[0]["up_count"])
        self.assertEqual((1, 5), blocks[1]["top_left"])
        self.assertEqual(2, blocks[1]["left_count"])
        self.assertEqual(0, blocks[1]["up_count"])
        self.assertEqual((2, 1), blocks[2]["top_left"])
        self.assertEqual(0, blocks[2]["left_count"])
        self.assertEqual(0, blocks[2]["up_count"])
        self.assertEqual((3, 3), blocks[3]["top_left"])
        self.assertEqual(1, blocks[3]["left_count"])
        self.assertEqual(1, blocks[3]["up_count"])
        self.assertEqual("drive-d", blocks[3]["drive"]["uid"])
        self.assertEqual("角色A", blocks[0]["blueprint_role_name"])
        self.assertEqual(88.8, blocks[0]["blueprint_priority"])
        self.assertEqual("H_2", blocks[0]["drive_type"])
        self.assertEqual("S_4", blocks[3]["drive_type"])

    def test_loads_blocks_from_equipped_state_file(self):
        from src.features.drive_assembly.blocks import load_drive_blocks

        state = {
            "角色A": {
                "blueprint_layout": [["X", "Z"], ["X", "Y"]],
                "equipped_drives": [{"uid": "drive-x"}, {"uid": "drive-y"}],
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "equipped_state.json"
            path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")

            blocks = load_drive_blocks(path)

        self.assertEqual(["X", "Z", "Y"], [block["matrix_name"] for block in blocks])
        self.assertEqual((1, 1), blocks[0]["top_left"])
        self.assertEqual((2, 2), blocks[2]["top_left"])
        self.assertEqual(1, blocks[2]["left_count"])
        self.assertEqual(1, blocks[2]["up_count"])
        self.assertEqual("Y", blocks[2]["drive_type"])

    def test_prefers_saved_drive_type_field_when_present(self):
        from src.features.drive_assembly.blocks import extract_drive_blocks_from_state

        state = {
            "角色A": {
                "blueprint_layout": [["A"]],
                "equipped_drives": [{"uid": "drive-a", "drive_type": "custom-type", "shape_id": "H_2"}],
            }
        }

        blocks = extract_drive_blocks_from_state(state)

        self.assertEqual("custom-type", blocks[0]["drive_type"])

    def test_uses_higher_scores_as_higher_blueprint_priority(self):
        from src.features.drive_assembly.blocks import extract_drive_blocks_from_state

        state = {
            "角色A": {
                "total_score": 42.5,
                "blueprint_layout": [["A"]],
                "equipped_drives": [{"uid": "drive-a"}],
            },
            "角色B": {
                "score": 12.0,
                "blueprint_layout": [["B"]],
                "equipped_drives": [{"uid": "drive-b"}],
            },
        }

        blocks = extract_drive_blocks_from_state(state)

        self.assertEqual(["角色A", "角色B"], [block["blueprint_role_name"] for block in blocks])
        self.assertEqual([42.5, 12.0], [block["blueprint_priority"] for block in blocks])
        self.assertGreater(blocks[0]["blueprint_priority"], blocks[1]["blueprint_priority"])

    def test_falls_back_to_saved_priority_when_score_is_missing(self):
        from src.features.drive_assembly.blocks import extract_drive_blocks_from_state

        state = {
            "角色A": {
                "priority": 2,
                "blueprint_layout": [["A"]],
                "equipped_drives": [{"uid": "drive-a"}],
            }
        }

        blocks = extract_drive_blocks_from_state(state)

        self.assertEqual(2, blocks[0]["blueprint_priority"])

    def test_uses_empty_top_left_anchor_for_trap_v_and_h_blocks(self):
        from src.features.drive_assembly.blocks import extract_drive_blocks_from_state

        state = {
            "角色A": {
                "blueprint_layout": [
                    ["0", "P", "0", "0", "0"],
                    ["P", "0", "H", "H", "0"],
                    ["0", "H", "H", "0", "V"],
                    ["0", "0", "0", "V", "V"],
                    ["0", "0", "0", "V", "0"],
                ],
                "equipped_drives": [
                    {"uid": "prefix", "shape_id": "V_2"},
                    {"uid": "trap-h", "shape_id": "Trap_4_H"},
                    {"uid": "trap-v", "shape_id": "Trap_4_V"},
                ],
            }
        }

        blocks = extract_drive_blocks_from_state(state)
        trap_h = blocks[1]
        trap_v = blocks[2]

        self.assertEqual("Trap_4_H", trap_h["drive_type"])
        self.assertEqual((2, 2), trap_h["top_left"])
        self.assertEqual(1, trap_h["left_count"])
        self.assertEqual(1, trap_h["up_count"])
        self.assertEqual("Trap_4_V", trap_v["drive_type"])
        self.assertEqual((3, 4), trap_v["top_left"])
        self.assertEqual(2, trap_v["left_count"])
        self.assertEqual(1, trap_v["up_count"])


if __name__ == "__main__":
    unittest.main()
