# TZ Knowledge 草稿包（不可求解）

镜像自知识库：

`/Users/jeremylv/my_projects/VCS/vcs-knowledge/14-VCS映射/pack_stub_TZ-cfg-2026.12-DRAFT`

- 数据版本：`VER-BASE-TZ-2026.12`
- `plant_id`：`TZ_KNOWLEDGE_DRAFT`（避免与示例包 `TZ` 的 readiness 互相覆盖）
- 配置版本：`TZ-cfg-2026.12-DRAFT-from-knowledge`
- **不要**用本目录跑 `run.py` / 工作台对外出数
- 仅 `calendar.csv` 可填；`demand` / `jph_options` / `global_params` / `shift_options` 见 `*.BLOCKED.md`
- `capacity_limit_DRAFT.csv` 仅对照，等 Q11

检查：

```bash
cd v5.2
python3 knowledge_bridge.py plants/TZ_KNOWLEDGE_DRAFT
python3 plant_check.py plants/TZ_KNOWLEDGE_DRAFT
```

期望：结构缺表 FAIL，知识门禁 BLOCKED，就绪度 **L0 知识草稿**。

业务补表并关闭阻断后：按知识库 `15-收口/灌数进VCS启动清单-v0.1.md` 新建正式包（新目录 + 新 `config_version`），不要覆盖 `data/` 示例包。
