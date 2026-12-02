"""Knowledge 挂接：涂装启停算术样例 + 草稿包门禁（源在 VCS/vcs-knowledge）。"""
import os
import knowledge_bridge as kb
import plant_check

HERE = os.path.dirname(os.path.abspath(__file__))
V52 = os.path.dirname(HERE)
DRAFT = os.path.join(V52, "plants", "TZ_KNOWLEDGE_DRAFT")
DATA = os.path.join(V52, "data")


def test_paint_l1_arithmetic_samples():
    rows = kb.run_paint_l1_samples()
    assert all(r["arithmetic_pass"] for r in rows)
    assert all(r["business_l1"] == "FAIL" for r in rows)
    assert kb.paint_turnonoff_cost(2.0, 20.0, 4792.0, 1.0, 0.63) == 120758.4


def test_draft_pack_blocks_external_readiness():
    assert os.path.isdir(DRAFT)
    plant, res = plant_check.check(DRAFT)
    assert plant.get("plant_id") == "TZ_KNOWLEDGE_DRAFT"
    assert plant.get("config_version", "").startswith("TZ-cfg-2026.12-DRAFT")
    assert any(r[0] == "知识灌数" and r[2] == "BLOCKED" for r in res)
    assert plant_check.readiness(res).startswith("L0 知识草稿")
    # 不与 source_trace 里已列的 demand.csv 再重复 demand.BLOCKED.md
    blocked_items = [r[1] for r in res if r[0] == "知识灌数" and r[2] == "BLOCKED"]
    assert "demand.csv" in blocked_items
    assert "demand.BLOCKED.md" not in blocked_items


def test_example_pack_unaffected_by_knowledge_gate():
    plant, res = plant_check.check(DATA)
    assert not any(r[0] == "知识灌数" for r in res)
    assert plant_check.readiness(res).startswith("L2")


def test_knowledge_root_prefers_vcs():
    root = kb.knowledge_root()
    # 本机有 VCS 知识库时应命中；CI 无库时允许 None，映射走 knowledge/ 快照
    if root:
        assert root.endswith("vcs-knowledge")
        assert os.path.isdir(os.path.join(root, "14-VCS映射"))
