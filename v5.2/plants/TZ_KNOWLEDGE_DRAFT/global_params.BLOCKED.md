# global_params 阻断/未映射标量

| VCS key | 业务侧 | 状态 |
|---|---|---|
| wage_per_head_month | 5.9.2.1 为多维费率矩阵 | 不能压成单标量，见 fix_cost_rate_long |
| elec_price | 5.5.1.2 按 Pattern×状态×月 | 不能压成单电价；可用 energy_unit_price_long |
| night_allowance_per_head_night | 5.10.2.2 | 部分；Q12 |
| ot_* | 依赖 5.9.2.2 | G01 阻断 |
