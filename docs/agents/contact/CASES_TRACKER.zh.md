# Contact 模块 Case 台账（CASES_TRACKER）

— 目的
- 记录 Contact 模块“已完成 / 暂缓 / 待补充”用例，避免每次迭代先读代码反查。
- 用例编写与断言规则以 `docs/agents/AGENTS.zh.md` 为准；本文件只记录执行状态与范围。

— 已完成（当前基线）
- 暂无（待首次批次补充后登记）。

— 暂缓实现
- 暂无（待评估后登记）。

— 待补充（建议首批）
- `addContact`：正常链路（A 发起 → B 收 `onContactInvited`）+ 异常（不存在用户、加自己、空字符串）。
- `acceptInvitation`：正常链路（双方 `onContactAdded`）+ 异常（邀请不存在/已处理后的幂等语义）。
- `declineInvitation`：正常 + 异常（邀请不存在/已处理后的幂等语义）。
- `deleteContact`：正常 + 异常（非好友删除）。
- `getAllContactsFromServer`：正常 + 异常（分页/参数边界按业务语义定制）。
- `addUserToBlockList` / `removeUserFromBlockList` / `getBlockListFromServer`：正常链路 + 不存在用户 / 状态幂等语义。

— 维护要求
- 每次新增/调整/暂缓 Contact 用例后，必须同步更新本文件。
- 新增用例前先产出 API 清单，默认可直接批量实现（无需逐条人工确认）。
- 模块回归通过后，必须执行代码审查门禁，并按 `docs/agents/AGENTS.zh.md` 的“4) 断言”逐条核对。
