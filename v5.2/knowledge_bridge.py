"""挂接 VCS/vcs-knowledge：灌数门禁 + 业务模板算术切片（不改求解器、不灌实绩）。

知识源默认在 /Users/jeremylv/my_projects/VCS/vcs-knowledge。
可用环境变量 VCS_KNOWLEDGE_ROOT 覆盖。
"""
from __future__ import annotations

import csv
import json
import os
from typing import Iterable

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_KNOWLEDGE = "/Users/jeremylv/my_projects/VCS/vcs-knowledge"

# 与 RUL-ENG-PAINT_TURNONOFF / rules_energy_paint_turnonoff.py 对齐
# VCS energy.py 是 TOU×启炉次数口径；本式是业务模板「工作日开关机」切片，未接入优化目标。
PAINT_SAMPLES = (
    dict(id="E1-Jan", hours=2.0, workdays=20.0, baseline=4792.0, factor=1.0, price=0.63, expected=120758.4),
    dict(id="E1-Apr", hours=1.5, workdays=20.0, baseline=5309.0, factor=1.0, price=0.44, expected=70078.8),
)


def paint_turnonoff_cost(hours_per_workday, workdays, baseline_kwh_per_hr, factor, unit_price):
    return hours_per_workday * workdays * baseline_kwh_per_hr * factor * unit_price


def knowledge_root(explicit=None):
    """解析知识库根目录。优先：参数 > 环境变量 > 默认绝对路径 > 相对探测。"""
    cands = []
    if explicit:
        cands.append(explicit)
    env = os.environ.get("VCS_KNOWLEDGE_ROOT")
    if env:
        cands.append(env)
    cands.append(DEFAULT_KNOWLEDGE)
    # volume_cost_simulation 与 VCS 并列：../VCS/vcs-knowledge
    cands.append(os.path.abspath(os.path.join(HERE, "..", "..", "VCS", "vcs-knowledge")))
    cands.append(os.path.abspath(os.path.join(HERE, "..", "VCS", "vcs-knowledge")))
    for p in cands:
        if p and os.path.isdir(p) and os.path.isdir(os.path.join(p, "14-VCS映射")):
            return p
    return None


def _rd_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def business_map_path(root=None):
    root = root or knowledge_root()
    if root:
        p = os.path.join(root, "14-VCS映射", "business_to_vcs_map.csv")
        if os.path.exists(p):
            return p
    snap = os.path.join(HERE, "knowledge", "business_to_vcs_map.csv")
    return snap if os.path.exists(snap) else None


def load_business_map(root=None):
    p = business_map_path(root)
    return _rd_csv(p) if p else []


def load_source_trace(pack_dir):
    return _rd_csv(os.path.join(pack_dir, "source_trace.csv"))


def blocked_markers(pack_dir):
    return sorted(n for n in os.listdir(pack_dir) if n.endswith(".BLOCKED.md")) if os.path.isdir(pack_dir) else []


def is_knowledge_draft(pack_dir):
    pj = os.path.join(pack_dir, "plant.json")
    if not os.path.exists(pj):
        return bool(load_source_trace(pack_dir) or blocked_markers(pack_dir))
    plant = json.load(open(pj, encoding="utf-8"))
    ver = str(plant.get("config_version") or "")
    note = str(plant.get("note") or "")
    return (
        "DRAFT" in ver.upper()
        or "knowledge" in note.lower()
        or bool(load_source_trace(pack_dir))
        or bool(blocked_markers(pack_dir))
    )


def check_pack_knowledge(pack_dir):
    """相对 source_trace / *.BLOCKED.md 的灌数门禁检查项。

    返回 list[(类别, 检查项, 结果, 说明)]，结果为 PASS / WARN / FAIL / BLOCKED。
    """
    res = []
    add = lambda c, i, ok, msg="": res.append((c, i, ok, msg))
    if not is_knowledge_draft(pack_dir) and not os.path.exists(os.path.join(pack_dir, "source_trace.csv")):
        return res  # 普通示例包：不加知识门禁

    add("知识灌数", "识别为 Knowledge 草稿包", "WARN", "不可对外出数，直至阻断关闭并换正式 config_version")

    root = knowledge_root()
    add("知识灌数", "VCS/vcs-knowledge 可达", "PASS" if root else "WARN",
        root or f"未找到；可设 VCS_KNOWLEDGE_ROOT（默认 {DEFAULT_KNOWLEDGE}）")

    trace = load_source_trace(pack_dir)
    traced_stubs = set()
    if not trace:
        add("知识灌数", "source_trace.csv", "FAIL", "草稿包缺溯源表")
    else:
        for row in trace:
            stub = row.get("stub_file") or row.get("file") or "?"
            traced_stubs.add(stub)
            status = (row.get("status") or "").upper()
            note = row.get("note") or row.get("gap_or_note") or ""
            if status.startswith("BLOCK"):
                add("知识灌数", stub, "BLOCKED", note)
            elif "DRAFT" in status or status == "DRAFT_NOT_FOR_SOLVE":
                add("知识灌数", stub, "WARN", f"草稿禁止当结论；{note}")
            elif status in ("FILLED", "OK", "PASS"):
                add("知识灌数", stub, "PASS", note)
            else:
                add("知识灌数", stub, "WARN", f"status={status}; {note}")

    # *.BLOCKED.md：仅补充 trace 未覆盖的表，避免与 demand.csv 等重复一行
    for name in blocked_markers(pack_dir):
        stem = name[: -len(".BLOCKED.md")] + ".csv"
        if stem in traced_stubs or name.replace(".BLOCKED.md", "_DRAFT.csv") in traced_stubs:
            continue
        add("知识灌数", name, "BLOCKED", "见同目录说明；禁止生成可求解表冒充已填")

    if os.path.exists(os.path.join(pack_dir, "capacity_limit_DRAFT.csv")) and not os.path.exists(os.path.join(pack_dir, "capacity_limit.csv")):
        add("知识灌数", "capacity_limit.csv", "WARN", "仅有 capacity_limit_DRAFT.csv；未升格为可求解表")

    # 映射表里仍标阻断/隔离的核心字段（只提示，不改数）
    def _blocked_status(s):
        s = (s or "").strip()
        return s.startswith("阻断") or s in ("隔离",) or s.startswith("来源缺表")

    blocked_map = [r for r in load_business_map(root) if _blocked_status(r.get("mapping_status"))]
    if blocked_map:
        names = ", ".join((r.get("vcs_param") or "?") for r in blocked_map[:8])
        more = f" 等{len(blocked_map)}项" if len(blocked_map) > 8 else f"（{len(blocked_map)}项）"
        add("知识灌数", "business_to_vcs 阻断项", "BLOCKED", names + more)

    return res


def knowledge_blocks_external(res: Iterable[tuple]) -> bool:
    return any(r[0] == "知识灌数" and r[2] in ("FAIL", "BLOCKED") for r in res)


def run_paint_l1_samples(assume_factor=True):
    """算术样例。factor/workdays 为示意时 business_l1 仍为 FAIL。"""
    out = []
    for s in PAINT_SAMPLES:
        got = paint_turnonoff_cost(s["hours"], s["workdays"], s["baseline"], s["factor"], s["price"])
        out.append(dict(
            id=s["id"], got=got, expected=s["expected"],
            arithmetic_pass=abs(got - s["expected"]) < 0.01,
            business_l1="FAIL",  # #CIRCLE@ / 未确认工作日
            assumption="factor=1.0 与 workdays=20 为示意" if assume_factor else "",
        ))
    return out


def main(pack_dir=None):
    pack = os.path.abspath(pack_dir or os.path.join(HERE, "plants", "TZ_KNOWLEDGE_DRAFT"))
    root = knowledge_root()
    print(f"知识根: {root or '(未找到)'}")
    print(f"配置包: {pack}")
    res = check_pack_knowledge(pack)
    if not res:
        print("（非 Knowledge 草稿包，无灌数门禁项）")
    for c, i, ok, m in res:
        print(f"[{ok}] {c} | {i} | {m}")
    print("--- Paint L1 算术（业务 L1 仍 FAIL）---")
    for r in run_paint_l1_samples():
        print(r["id"], "PASS" if r["arithmetic_pass"] else "FAIL", r["got"], "business_l1=", r["business_l1"])
    if knowledge_blocks_external(res):
        print("结论: 阻断未关闭 → 禁止对外出数 / 禁止当正式配置包求解")
        return 2
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else None))
