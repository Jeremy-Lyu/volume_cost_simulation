# 产量成本模拟（v5.2）

示例数据，配置包 `TZ-cfg-2026.10-示例`。数字不能当成工厂实绩。

读代码之前，先读仓库首页 [README.md](../README.md)，再读 [发布/设计说明.md](../发布/设计说明.md) 和 [发布/案例解析.md](../发布/案例解析.md)。文档都在仓库的 [发布/](../发布/)。尚未确认的判断在 [data/假设登记表.md](data/假设登记表.md)。求解结果在 `output/`，运行日志在 `output/logs/`。命令从本目录执行。

## 目录

| 位置 | 放什么 |
| :-- | :-- |
| 本目录根上的 `.py` | 日常求解：读表、月度模型、五个标准场景、三种策略、工作台 |
| [`lab/`](lab/) | 权重扫描、压力测试、情景分析和生成配置包。不在默认入口上 |
| [`diagrams/`](diagrams/) | 结构图和结果图 |
| [`docs_build/`](docs_build/) | 由说明生成 Word。检查命令是 `docs_build/doc_check.py` |
| `data/`、`plants/` | 示例配置包，以及 DEMO_B、FULL_COST、MARGIN_DEMO；`TZ_KNOWLEDGE_DRAFT` 为知识草稿（不可求解） |
| `knowledge/`、`knowledge_bridge.py` | 挂接 `VCS/vcs-knowledge`；灌数门禁与涂装启停算术样例 |
| `workbench/` | 决策卡、网页、本地规则对话 |
| `tests/` | 回归 |

旧说明里写成 `run_v5.py`、`stress_test.py`、`plot_v52.py` 的，现在分别在 `lab/` 和 `diagrams/`。历史版本记录不再改那些句子。

改工资、需求、班次、策略或公式，按 [修改流程说明](../发布/修改流程说明.md)。字段和核对项在 [工厂改数与重算指南](../发布/工厂改数与重算指南.md)。不要运行 `gen_data.py`：它会覆盖 `data/` 里已有的表，并写成更早的列。

## 运行

命令都在本目录执行。解释器用 `.venv`（已装 PuLP 2.9）。系统自带的 Python 没有求解器。

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python plant_check.py          # 先检查 data/ 的结构和规则
.venv/bin/python knowledge_bridge.py plants/TZ_KNOWLEDGE_DRAFT   # 知识草稿门禁（源在 VCS/vcs-knowledge）
.venv/bin/python run.py                  # 基准 + 需求±10% + 电价+20% + 工资+5%
.venv/bin/python -m workbench.api --scenario 旺季冲量
.venv/bin/streamlit run workbench/app.py --server.headless true --server.port 8501
```
演示样例（不必先求解）在 [发布/样例/](../发布/样例/)。

网页打开后有五页：选场景、滑块、对比与决策卡、参数来源、对话。对话只把中文译成旋钮，确认之后才求解。

`run.py`、`strategies.py`、`run_plant.py` 都调用 `engine.solved`，解一次，不读缓存。工作台和 `run_quick.py` 调用 `engine.solve_case`，同一个模型，同参数第二次读缓存。时限在 `data/global_params.csv` 的 `solver_time_limit`（示例 120 秒），五个场景通常要数分钟。一批情景在 `lab/factory_analysis.py`，权重扫描在 `lab/run_v5.py`。

## 结果放哪

| 文件 | 内容 |
| :-- | :-- |
| `output/results_summary.md` | 五个标准场景的总成本和班次 |
| `output/scenario_summary.csv` | 同上，并有间隙、下界、是否触到时限、求解秒、种子、线程 |
| `output/plan_<场景>.csv` | 每车间每月 JPH、班次、人数、加班、产量 |
| `output/cost_<场景>.csv` | 成本分项 |
| `output/workbench/*.md` | 网页或命令行写出的决策卡 |
| `output/strategy_summary.csv` | 成本优先 / 稳定优先 / 保人力 |

决策卡上的「运营成本」和 `run.py` 表上的「总成本」取整可能差一两万。案例解析文首写了怎么对。策略卡的对照是扫描口径里的成本优先，场景卡的对照是基准，两张卡的差额不要加在一起。决策卡在数字前面写可信等级、就绪度、间隙和是否触到时限。读法在 [设计说明](../发布/设计说明.md) 第 4 节。

## 模块

| 文件 | 做什么 |
| :-- | :-- |
| `data/*.csv`、`plant.json` | 主数据、需求、产能、JPH、班次、工厂配置包 |
| `engine.py` | 月度求解入口。`solved` 解一次；`solve_case` 是同一个模型加缓存 |
| `solve_meta.py` | 固定种子，线程空着时用 1，并记下界、间隙、是否触到时限 |
| `run_record.py` | 决策卡同名的 JSON 快照。字段见 `发布/样例/结果契约.md` |
| `model_builder.py` | 月度模型本身。日常命令不直接调用 |
| `data_loader.py` | 读表、校验、场景覆盖 |
| `scenarios.py` | 旋钮 `apply_knobs`，读取 `scenario_library.csv` |
| `cost_functions.py` | 人力、加班、能源接口、制造费用 |
| `energy.py` | 浙江分时电价、运行/待机/天然气/启停/需量 |
| `daily.py` | 焊装 → 白车身缓存 → 涂装，按天。有实际排法时只计价，不重新选班次 |
| `report.py` | 报表科目、自检 |
| `run.py` | 五个标准场景，并和 `golden.csv` 比对 |
| `workbench/` | 决策卡、网页、中文对话 |
| `strategies.py` | 三种策略和蒙特卡洛 |
| `lab/stress_test.py` | 场景库、焊装停线扫描 |
| `plant_check.py`、`run_plant.py` | 换配置包检查并求解；草稿阻断时 L0，`run_plant` 会停 |
| `knowledge_bridge.py` | 挂接 `VCS/vcs-knowledge`：溯源门禁、涂装启停算术样例（不进目标） |
| `weekly.py` | 周序列。默认不改月模型，`--apply` 才回写并重解一次 |

能源分项的参数表在 `data/tou_*.csv`、`shift_times.csv`、`shop_energy.csv`、`energy_config.json`。按天参数在 `data/daily_config.json`。尚未确认的假设在 `data/假设登记表.md`。

## 全成本口径（可选）

缺文件就不启用，和基础口径逐位一致。

```bash
.venv/bin/python lab/make_full_cost_plant.py
.venv/bin/python plant_check.py plants/FULL_COST
.venv/bin/python lab/full_cost_compare.py
```

物料只进报表。配了 `margin.csv` 之后，目标改为成本减去边际贡献。其余可选表（间接定员、FTT、爬坡、换型、发运、模具、折旧）见 [工厂改数与重算指南](../发布/工厂改数与重算指南.md) 第 2.4 节。

## 往场景库加一行

在 `data/scenario_library.csv` 加一行，`knobs` 用 JSON。CSV 里整段用双引号包住，内部双引号写两次。可用旋钮写在 `scenarios.py` 文件头。网页「选场景」和 `python -m workbench.api --scenario 名字` 都读这张表。
