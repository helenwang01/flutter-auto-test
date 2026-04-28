# Group 模块 Case 台账（CASES_TRACKER）

— 目的
- 记录 Group 模块“已完成 / 暂缓 / 待补充”用例，避免每次迭代先读代码反查。
- 用例编写与断言规则以 `docs/agents/AGENTS.zh.md` 为准；本文件仅记录执行状态与范围。

— 已完成（当前基线）
- `createGroup`：正常创建并清理销毁。
- `addMembers` / `removeMembers`：添加成员后服务端校验，再移除成员并校验。
- `getGroupWithId`：创建后从本地缓存获取群信息。
- `getGroupSpecificationFromServer`：从服务端获取群信息。
- 人数一致性复现流程：邀请入群后比对本地/服务端人数，并验证服务端拉取后本地人数同步。
- 2026-04-20：`tests/group/test_group.py` 主断言收紧，补齐 `name/owner/memberCount` 关键字段，并将成员校验收紧为精确集合比对。
- 2026-04-28：按规范补充群组正常链路“操作后回调断言”（`createGroup`、`addMembers`、`removeMembers`、`destroyGroup`），事件主断言直接对 `receive_message(...)` 原始返回体断言。
- 2026-04-28：启动 Group 全量重构，新增 `docs/agents/group/AGENTS.md`（模块规范）；测试按语义拆分为 `lifecycle/members/metadata + exceptions` 多文件，公共逻辑抽离至 `tests/group/group_helpers.py`。
- 2026-04-28：事件策略升级为“多回调必须全部出现 + 单回调以 `assert_response_matches` 为主断言”，移除随机命中策略。
- 2026-04-28：按代码审查门禁收紧最小忽略：同步响应以 `sequence` 为基线，允许对白名单不稳定字段（如时间戳、动态 id/url、端侧漂移辅助字段）做最小补充；事件以 `timestamp/serverTime/localTime/sequence` 为基线并同样执行白名单最小补充。

— 现有 Cases 自然语言清单（2026-04-28）
- 正常链路
- `test_group_lifecycle.py::test_group_create_group`：A 创建群并邀请 B，校验创建响应关键字段；B 侧校验邀请/自动入群相关回调全部出现且字段合法；最后销毁群并校验销毁回调。
- `test_group_lifecycle.py::test_group_get_group`：创建群后调用 `getGroupWithId`，校验本地群快照关键字段与成员数。
- `test_group_lifecycle.py::test_group_get_group_from_server`：创建群后调用 `getGroupSpecificationFromServer`，校验服务端群快照关键字段与成员数。
- `test_group_members.py::test_group_add_remove_members`：先创建群，再 `addMembers` 添加 B，校验添加成功响应与 B 侧入群回调全集；再 `removeMembers` 移除 B，校验移除成功响应与 B 侧被移除回调；前后分别校验服务端成员快照。
- `test_group_members.py::test_group_join_and_leave_public_group`：A 创建公开群后，B 执行 `joinPublicGroup`/`leaveGroup`；在当前环境基线下这两步返回 603 权限错误，按错误语义严格断言；最终销毁群。
- `test_group_metadata.py::test_group_update_subject`：创建群后更新 subject，校验更新接口成功响应（`result=null`）；再校验本地/服务端群快照与当前环境稳定行为（`name` 为空串）。
- `test_group_metadata.py::test_group_update_description`：创建群后更新 description，校验更新接口成功响应（`result=null`）；再校验本地/服务端群快照与当前环境稳定行为（`desc` 为空串）。

- 异常链路（lifecycle）
- `test_group_exceptions_lifecycle.py::test_group_create_group_empty_name`：空群名创建，当前环境仍可创建成功；校验返回结构可提取 `groupId`，并立即销毁清理。
- `test_group_exceptions_lifecycle.py::test_group_destroy_group_nonexistent`：销毁不存在群，断言错误码 600 与“群不存在”语义。
- `test_group_exceptions_lifecycle.py::test_group_destroy_group_empty_group_id`：销毁空群 ID，断言错误码 600 与“Group ID is invalid”语义。
- `test_group_exceptions_lifecycle.py::test_group_get_group_with_id_nonexistent`：查询不存在群本地信息，断言 `result=null`。
- `test_group_exceptions_lifecycle.py::test_group_get_group_from_server_nonexistent`：查询不存在群服务端信息，断言错误码 600 与“群不存在”语义。

- 异常链路（members）
- `test_group_exceptions_members.py::test_group_add_members_empty_members`：对空成员列表执行添加，当前环境返回成功，按成功响应断言。
- `test_group_exceptions_members.py::test_group_add_members_nonexistent_group`：向不存在群加人，断言 600 群不存在。
- `test_group_exceptions_members.py::test_group_add_members_nonexistent_user`：向存在群添加不存在用户，断言 603 用户不存在语义。
- `test_group_exceptions_members.py::test_group_remove_members_non_member`：移除非群成员，断言 603 非成员语义。
- `test_group_exceptions_members.py::test_group_leave_group_non_member`：非成员退不存在群，断言 600 群不存在语义。

- 异常链路（metadata）
- `test_group_exceptions_metadata.py::test_group_update_subject_empty`：subject 置空，当前环境返回成功（`result=null`），按成功断言。
- `test_group_exceptions_metadata.py::test_group_update_subject_too_long`：超长 subject，当前环境返回成功（`result=null`），按成功断言。
- `test_group_exceptions_metadata.py::test_group_update_description_empty`：description 置空，当前环境返回成功（`result=null`），按成功断言。
- `test_group_exceptions_metadata.py::test_group_update_description_too_long`：超长 description，当前环境返回成功（`result=null`），按成功断言。
- `test_group_exceptions_metadata.py::test_group_update_subject_nonexistent_group`：更新不存在群 subject，断言 600 群不存在。
- `test_group_exceptions_metadata.py::test_group_update_description_nonexistent_group`：更新不存在群 description，断言 600 群不存在。

- 历史复现保留
- `test_group.py::test_group_member_count_local_then_server_sync`：创建群并添加成员后，比较本地与服务端人数；若本地初始不一致则验证拉服后对齐，若未复现则按条件 `skip`。

— 暂缓实现
- 暂无（后续按业务优先级补充）。

— 待补充（建议后续）
- `getJoinedGroups` / `getJoinedGroupsFromServer`：本地/服务端群列表一致性。

— 维护要求
- 每次新增/调整/暂缓 Group 用例后，必须同步更新本文件。
- 模块回归通过后，按 `docs/agents/AGENTS.zh.md` 执行断言审查门禁。
