# Group Cases Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将 Group 模块用例按 `docs/agents/AGENTS.zh.md` 严格规范完成全量重构：按语义拆文件、强化成功/失败/事件断言、补齐多条异常用例。

**Architecture:** 采用“helpers + 语义分文件”的测试结构。公共构造/断言逻辑沉淀到 `group_helpers.py`，业务 case 分为 lifecycle、members、metadata 三类，并将异常独立到 `test_group_exceptions_*` 文件。事件验证采用“窗口收集 + 全量校验 + 逐条原始响应断言”策略，避免随机命中。

**Tech Stack:** Python 3.12, pytest, 当前仓库 `src/tools/assertions.py` / `src/tools/response_match.py`, WebSocket 测试夹具（`device_a/device_b/assert_api`）。

---

### Task 1: 固化 Group 模块规范入口

**Files:**
- Modify: `docs/agents/group/AGENTS.md`
- Modify: `docs/agents/group/CASES_TRACKER.zh.md`

- [ ] **Step 1: 写入“多回调必须全部出现、单回调主断言”规范（文档变更）**

```markdown
### 4.1 收集策略
- 多回调场景：期望事件必须全部出现（required_all_event_types）。
- 单回调场景：以 assert_api.assert_response_matches 作为成功主断言。
```

- [ ] **Step 2: 运行文档一致性检查（人工+grep）**

Run: `rg -n "required_any|ne\(None\)|assert_response_matches|全部出现" docs/agents/group/AGENTS.md docs/agents/AGENTS.zh.md`
Expected: 不再把 `required_any` 作为主策略；明确 `assert_response_matches` 与“全部出现”。

- [ ] **Step 3: 更新 Group 台账说明本轮重构策略**

```markdown
- 2026-04-28：启动 Group 全量重构，采用 lifecycle/members/metadata 拆分，异常独立文件，事件多回调按“全部出现”校验。
```

- [ ] **Step 4: Commit**

```bash
git add docs/agents/group/AGENTS.md docs/agents/group/CASES_TRACKER.zh.md docs/agents/AGENTS.zh.md
git commit -m "docs(group): define strict callback and file-split strategy"
```

### Task 2: 抽离公共 helper（不改语义）

**Files:**
- Create: `tests/group/group_helpers.py`
- Modify: `tests/group/test_group.py`
- Test: `tests/group/test_group.py`

- [ ] **Step 1: 写失败测试（导入 helper 后基础 case 仍可执行）**

```python
# tests/group/test_group.py
def test_group_create_group(...):
    # 仅保持现有行为，后续迁移后应继续通过
    ...
```

- [ ] **Step 2: 先跑现有基线用例（记录当前结果）**

Run: `pytest -q tests/group/test_group.py::test_group_create_group -s`
Expected: 在环境可用时 PASS；如失败，失败应与环境/登录相关而非语法错误。

- [ ] **Step 3: 新建 helper 并迁移通用函数**

```python
# tests/group/group_helpers.py
from __future__ import annotations
import time
from src import Cmd, GroupChangeEvent


def new_group_name(prefix: str = "auto_group") -> str:
    return f"{prefix}_{int(time.time() * 1000)}"


def event_type(evt: dict) -> str:
    v = evt.get("eventType")
    assert isinstance(v, str) and v
    return v

# 迁移并保留：
# - extract_group_id / member_count / member_list
# - assert_group_snapshot / assert_group_members_exact
# - collect_group_events / assert_group_event / assert_group_events
```

- [ ] **Step 4: 在旧文件改为从 helper 导入，删除重复实现**

```python
# tests/group/test_group.py
from tests.group.group_helpers import (
    new_group_name,
    collect_group_events,
    assert_group_events,
    assert_group_snapshot,
    ...
)
```

- [ ] **Step 5: 运行语法 + 单测验证迁移无回归**

Run: `python3 -m py_compile tests/group/group_helpers.py tests/group/test_group.py && pytest -q tests/group/test_group.py::test_group_add_remove_members -s`
Expected: 无语法错误；在环境可用时 case 行为与迁移前一致。

- [ ] **Step 6: Commit**

```bash
git add tests/group/group_helpers.py tests/group/test_group.py
git commit -m "refactor(group): extract shared helpers for group cases"
```

### Task 3: 拆分 lifecycle 正常用例

**Files:**
- Create: `tests/group/test_group_lifecycle.py`
- Modify: `tests/group/test_group.py`
- Test: `tests/group/test_group_lifecycle.py`

- [ ] **Step 1: 写迁移后失败预期（新文件导入未完成前）**

```python
# tests/group/test_group_lifecycle.py
pytestmark = [pytest.mark.client, pytest.mark.group]


def test_group_create_group(...):
    raise NotImplementedError
```

- [ ] **Step 2: 运行单测确认失败点可预期**

Run: `pytest -q tests/group/test_group_lifecycle.py::test_group_create_group -s`
Expected: FAIL with `NotImplementedError`。

- [ ] **Step 3: 实现 lifecycle 正常用例（从旧文件迁移）**

```python
# tests/group/test_group_lifecycle.py
from tests.group.group_helpers import (
    new_group_name,
    create_group,
    destroy_group,
    assert_group_snapshot,
)


def test_group_create_group(...):
    ...


def test_group_get_group(...):
    ...


def test_group_get_group_from_server(...):
    ...
```

- [ ] **Step 4: 从 `test_group.py` 删除已迁移的 lifecycle 正常用例**

```python
# tests/group/test_group.py
# 删除：test_group_create_group / test_group_get_group / test_group_get_group_from_server
```

- [ ] **Step 5: 运行生命周期文件回归**

Run: `pytest -q tests/group/test_group_lifecycle.py -s`
Expected: 环境可用时通过；若失败应为环境阻塞（登录/账号）而非断言结构错误。

- [ ] **Step 6: Commit**

```bash
git add tests/group/test_group_lifecycle.py tests/group/test_group.py
git commit -m "refactor(group): split lifecycle normal cases"
```

### Task 4: 拆分 members 正常用例并收紧多回调“全部出现”

**Files:**
- Create: `tests/group/test_group_members.py`
- Modify: `tests/group/group_helpers.py`
- Modify: `tests/group/test_group.py`
- Test: `tests/group/test_group_members.py`

- [ ] **Step 1: 写失败测试（多回调必须全部出现）**

```python
# tests/group/test_group_members.py

def test_group_add_remove_members(...):
    # 预期 helper 使用 required_all_event_types
    ...
```

- [ ] **Step 2: 运行单测观察当前不满足点**

Run: `pytest -q tests/group/test_group_members.py::test_group_add_remove_members -s`
Expected: 初始失败点应集中在事件收集策略或导入未完成。

- [ ] **Step 3: 调整 helper：去除 required_any 主路径，强制 required_all**

```python
# tests/group/group_helpers.py

def collect_group_events(..., required_all_event_types: set[str] | None = None, ...):
    required_all = set(required_all_event_types or set())
    # 不再以 required_any 作为通过条件
```

- [ ] **Step 4: 实现 members 正常用例并断言回调全量出现**

```python
# tests/group/test_group_members.py

expected_add_events = {
    "onGroupInvitationReceived",
    "onGroupAutoAcceptInvitation",
    "onAutoAcceptInvitationFromGroup",
    "onAllowListRemovedFromGroup",
    "onMemberJoinedFromGroup",
}
events = collect_group_events(
    device_b,
    expected_event_types=expected_add_events,
    group_id=group_id,
    required_all_event_types=expected_add_events,
    timeout=10.0,
)
assert_group_events(...)
```

- [ ] **Step 5: 运行成员文件回归**

Run: `pytest -q tests/group/test_group_members.py -s`
Expected: 环境可用时通过；失败时应输出缺失事件集合而非随机通过。

- [ ] **Step 6: Commit**

```bash
git add tests/group/test_group_members.py tests/group/group_helpers.py tests/group/test_group.py
git commit -m "refactor(group): split members cases and enforce all-callback assertions"
```

### Task 5: 新增 metadata 正常用例

**Files:**
- Create: `tests/group/test_group_metadata.py`
- Modify: `src/sdk_api/cmd_keys.py`（仅当缺少 cmd 枚举时）
- Test: `tests/group/test_group_metadata.py`

- [ ] **Step 1: 写失败测试（subject/description 更新链路）**

```python
# tests/group/test_group_metadata.py

def test_group_update_subject(...):
    resp = device_a.call("GroupManager", Cmd.updateGroupSubject.value, info={...})
    assert_api.assert_response_matches(resp, expected={...}, ignore_keys={"sequence"})
```

- [ ] **Step 2: 跑单测确认失败并记录返回结构**

Run: `CASES_DISCOVER=1 WS_DEBUG=1 pytest -q tests/group/test_group_metadata.py::test_group_update_subject -s`
Expected: 打印实际返回用于冻结 `result` 与错误码。

- [ ] **Step 3: 实现 metadata 正常链路与双读一致性断言**

```python
# tests/group/test_group_metadata.py

resp_local = device_a.call("GroupManager", Cmd.getGroupWithId.value, info={"groupId": group_id})
resp_server = device_a.call("GroupManager", Cmd.getGroupSpecificationFromServer.value, info={"groupId": group_id, "fetchMembers": False})
# 冻结 name/desc/owner/groupId 等关键字段
```

- [ ] **Step 4: 严格回归 metadata 文件**

Run: `pytest -q tests/group/test_group_metadata.py -s`
Expected: 环境可用时通过。

- [ ] **Step 5: Commit**

```bash
git add tests/group/test_group_metadata.py src/sdk_api/cmd_keys.py
git commit -m "test(group): add metadata normal cases with strict snapshot assertions"
```

### Task 6: lifecycle 异常用例文件

**Files:**
- Create: `tests/group/test_group_exceptions_lifecycle.py`
- Test: `tests/group/test_group_exceptions_lifecycle.py`

- [ ] **Step 1: 写首批异常用例（空值/不存在）**

```python
# tests/group/test_group_exceptions_lifecycle.py

def test_group_destroy_nonexistent_group(device_a, assert_api):
    resp = device_a.call("GroupManager", Cmd.destroyGroup.value, info={"groupId": "nonexistent_group_123"})
    assert_api.assert_error(resp, code=500, description="Group does not exist")
```

- [ ] **Step 2: discovery 冻结稳定错误**

Run: `CASES_DISCOVER=1 WS_DEBUG=1 pytest -q tests/group/test_group_exceptions_lifecycle.py -s`
Expected: 获取每条异常真实 `code/description`。

- [ ] **Step 3: strict 收紧异常断言**

```python
# 用 discovery 实际值替换示例值
assert_api.assert_error(resp, code=<frozen_code>, description="<frozen_desc>")
```

- [ ] **Step 4: strict 回归**

Run: `pytest -q tests/group/test_group_exceptions_lifecycle.py -s`
Expected: 环境可用时通过。

- [ ] **Step 5: Commit**

```bash
git add tests/group/test_group_exceptions_lifecycle.py
git commit -m "test(group): add strict lifecycle exception cases"
```

### Task 7: members 异常用例文件

**Files:**
- Create: `tests/group/test_group_exceptions_members.py`
- Test: `tests/group/test_group_exceptions_members.py`

- [ ] **Step 1: 写异常用例（空 members/不存在用户/无权限）**

```python
# tests/group/test_group_exceptions_members.py

def test_group_add_members_empty_members(device_a, assert_api, group_id):
    resp = device_a.call("GroupManager", Cmd.addMembers.value, info={"groupId": group_id, "members": []})
    assert_api.assert_error(resp, code=110, description="members can not be null")
```

- [ ] **Step 2: discovery 冻结稳定错误**

Run: `CASES_DISCOVER=1 WS_DEBUG=1 pytest -q tests/group/test_group_exceptions_members.py -s`
Expected: 输出每条异常真实错误。

- [ ] **Step 3: strict 收紧并区分端差异（必要时）**

```python
# 如存在稳定端差异，显式分支，不使用宽松断言
if platform == "ios":
    assert_api.assert_error(resp, code=..., description="...")
else:
    assert_api.assert_error(resp, code=..., description="...")
```

- [ ] **Step 4: strict 回归**

Run: `pytest -q tests/group/test_group_exceptions_members.py -s`
Expected: 环境可用时通过。

- [ ] **Step 5: Commit**

```bash
git add tests/group/test_group_exceptions_members.py
git commit -m "test(group): add strict members exception cases"
```

### Task 8: metadata 异常用例文件

**Files:**
- Create: `tests/group/test_group_exceptions_metadata.py`
- Test: `tests/group/test_group_exceptions_metadata.py`

- [ ] **Step 1: 写异常用例（空值/超长/无权限）**

```python
# tests/group/test_group_exceptions_metadata.py

def test_group_update_subject_empty(device_a, assert_api, group_id):
    resp = device_a.call("GroupManager", Cmd.updateGroupSubject.value, info={"groupId": group_id, "subject": ""})
    assert_api.assert_error(resp, code=110, description="subject can not be null")
```

- [ ] **Step 2: discovery 冻结稳定错误**

Run: `CASES_DISCOVER=1 WS_DEBUG=1 pytest -q tests/group/test_group_exceptions_metadata.py -s`
Expected: 输出真实错误码与文案。

- [ ] **Step 3: strict 收紧并补齐边界值常量**

```python
SUBJECT_TOO_LONG = "s" * 1025
DESC_TOO_LONG = "d" * 4097
```

- [ ] **Step 4: strict 回归**

Run: `pytest -q tests/group/test_group_exceptions_metadata.py -s`
Expected: 环境可用时通过。

- [ ] **Step 5: Commit**

```bash
git add tests/group/test_group_exceptions_metadata.py
git commit -m "test(group): add strict metadata exception cases"
```

### Task 9: 清理旧入口文件并完成模块回归

**Files:**
- Modify: `tests/group/test_group.py`
- Test: `tests/group/`

- [ ] **Step 1: 清理 `test_group.py`（仅保留必要兼容或删除迁移后重复 case）**

```python
# 删除重复用例，避免同语义多文件重复执行
```

- [ ] **Step 2: 运行 group 模块全量回归**

Run: `pytest -q tests/group -s`
Expected: 环境可用时通过；若失败需区分环境阻塞 vs 断言缺陷。

- [ ] **Step 3: 更新 CASES_TRACKER 台账**

```markdown
- 已完成：lifecycle/members/metadata 正常+异常拆分。
- 暂缓：仅记录确属环境依赖或端未支持能力。
```

- [ ] **Step 4: Commit**

```bash
git add tests/group/test_group.py docs/agents/group/CASES_TRACKER.zh.md
git commit -m "refactor(group): finalize split files and module regression"
```

### Task 10: 变更影响回归与最终验收

**Files:**
- Test: `tests/group/*.py`
- Optional Test: `tests/`

- [ ] **Step 1: 运行受影响文件回归（严格）**

Run: `pytest -q tests/group/test_group_lifecycle.py tests/group/test_group_members.py tests/group/test_group_metadata.py -s`
Expected: 环境可用时全部通过。

- [ ] **Step 2: 运行异常文件回归（严格）**

Run: `pytest -q tests/group/test_group_exceptions_lifecycle.py tests/group/test_group_exceptions_members.py tests/group/test_group_exceptions_metadata.py -s`
Expected: 环境可用时全部通过。

- [ ] **Step 3:（仅用户明确要求）运行全量回归**

Run: `pytest -q tests -s`
Expected: 输出全量结果并标注非本次改动的环境类阻塞。

- [ ] **Step 4: 最终提交**

```bash
git add tests/group docs/agents/group/CASES_TRACKER.zh.md
git commit -m "test(group): full strict refactor with split normal/exception suites"
```

## Plan Self-Review

- Spec coverage: 已覆盖文件拆分、断言基线、事件全量回调策略、正常/异常矩阵、回归与台账更新。
- Placeholder scan: 无 `TODO/TBD/implement later`。
- Type consistency: 统一使用 `assert_api.assert_response_matches` 与 `assert_api.assert_error(code, description)`；事件策略统一为“多回调 required_all + 单回调主断言”。

