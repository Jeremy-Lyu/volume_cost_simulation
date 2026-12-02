# 从 Knowledge 灌数进本引擎

知识源在并列目录 **`VCS/vcs-knowledge`**（本机常见路径：`/Users/jeremylv/my_projects/VCS/vcs-knowledge`）。业务表与映射**不在本仓库维护**。本仓库只做测算引擎；Knowledge 已收口映射与草稿包，**尚未**把厂级数灌进示例 `data/`（`TZ-cfg-2026.10-示例`）。

环境变量：`VCS_KNOWLEDGE_ROOT`（可选）。未设时由 `knowledge_bridge.py` 探测上述默认路径。

## 现在能做什么

| 动作 | 命令 / 位置 |
| :-- | :-- |
| 看映射 | 知识库 `14-VCS映射/business_to_vcs_map.csv`；引擎侧离线快照：`v5.2/knowledge/business_to_vcs_map.csv` |
| 看链是否可算 | 知识库 `15-收口/成本链就绪度矩阵-v0.1.md` |
| 灌数启动清单 | 知识库 `15-收口/灌数进VCS启动清单-v0.1.md` |
| 检查草稿门禁 | `cd v5.2 && .venv/bin/python knowledge_bridge.py plants/TZ_KNOWLEDGE_DRAFT` |
| `plant_check` | 同上目录；草稿 → **L0 知识草稿**；示例 `data/` → **L2** |
| 就绪度文件 | `plants/` 下按**目录名**落盘，如 `output/readiness_TZ_KNOWLEDGE_DRAFT.md`，不覆盖示例 `readiness_TZ.md` |

草稿包身份：`plant_id=TZ_KNOWLEDGE_DRAFT`，`config_version=TZ-cfg-2026.12-DRAFT-from-knowledge`。镜像自知识库 `14-VCS映射/pack_stub_TZ-cfg-2026.12-DRAFT`。

## 明确不要做

- 不改求解公式来「凑」业务 L1
- 不把 `#CIRCLE@` 改成 1.0 当实绩
- 不覆盖 `v5.2/data/` 示例包
- 不用 `capacity_limit_DRAFT.csv` 对外出数
- 不对草稿包跑 `run.py` / 工作台对外发布（`run_plant.py` 遇 L0/L1 会停）

## 口径差（优化方向，尚未接线）

| 业务模板（Knowledge） | 本引擎（`energy.py`） |
| :-- | :-- |
| 涂装开关机：`Hours × Workdays × Baseline × Factor × Price` | 启炉次数 ×（升温电 + 升温气）+ 分时运行/待机 |

两边都对，但是**两套切面**。引擎里保留了与规则卡对齐的算术样例（`knowledge_bridge.paint_turnonoff_cost`），**未接入**优化目标。关闭 Q01/Q02 后再做适配层。

## 业务补表后怎么灌

按知识库 `15-收口/灌数进VCS启动清单-v0.1.md`：

1. 关闭 G01 / G02 / G03 / G08 / Q10 / Q11 中至少一条可出数链所需项  
2. **新建** `v5.2/plants/本厂代号/`（可从示例 `data/` 复制结构），改 `plant_id` 与 `config_version`；不要改名把草稿包直接当正式包  
3. 按 `business_to_vcs_map.csv` 填表；来源写入本厂 `data_source_map.csv`；保留 `source_trace.csv`  
4. `plant_check` 目标 ≥ L2，且「知识灌数」无 BLOCKED / FAIL  
5. 对照知识库规则卡做 L1；有 `actual.csv` 与实绩再谈 L3  

知识侧重跑（在 `vcs-knowledge` 目录）：

```bash
python3 tools/rebuild_knowledge.py
```

引擎侧重跑：

```bash
cd v5.2
.venv/bin/python knowledge_bridge.py plants/TZ_KNOWLEDGE_DRAFT
.venv/bin/python plant_check.py plants/本厂代号
.venv/bin/python -m pytest tests/test_knowledge_bridge.py -q
```
