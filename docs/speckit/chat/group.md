# Chat: 群聊（Group Chat）测试模型

> **与 `tests/spec/CASES_SPEC.md` 的区别：** 该文件是**全模块**用例规范（Fixture、断言、拓扑、Chat JSON、发现模式等）。本文件只记**群聊领域**的入参与场景清单，供 Speckit/规划时快速对照；写代码时以 `CASES_SPEC.md` 为准。

## 入参
- `chatType=1`，`to` 为群 ID；其余与单聊一致

## 关键事件
- `onMessagesReceived`（群成员）
- 群读回执：`onGroupMessageRead` 或 `onReadAckForGroupMessageUpdated`（按端实现对齐）

## 用例清单
- 发群消息 → 群成员收到
- 群消息读回执 → 收到对应事件（若后端打开）
- 异常：发往不存在群、非法分页拉取历史等
> 提示：speckit 文档已退役（仅供参考）。唯一权威规范：`docs/agents/AGENTS.zh.md`。
