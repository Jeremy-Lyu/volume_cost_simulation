# Knowledge 挂接（源在 VCS）

业务知识与灌数材料的**唯一源**在：

`/Users/jeremylv/my_projects/VCS/vcs-knowledge`

本目录只放引擎侧薄挂接，不复制整库。

| 本目录文件 | 作用 |
|---|---|
| `business_to_vcs_map.csv` | 映射表快照，离线兜底；有知识库时以知识库 `14-VCS映射/` 为准 |
| `../knowledge_bridge.py` | 解析知识根、读 `source_trace`、涂装启停算术样例、灌数门禁 |

环境变量：`VCS_KNOWLEDGE_ROOT`（未设则按常见相对路径探测 VCS 下的 `vcs-knowledge`）。

草稿配置包镜像：`plants/TZ_KNOWLEDGE_DRAFT/`（对应知识库 `pack_stub_TZ-cfg-2026.12-DRAFT`）。**不可求解、不可对外出数。**
