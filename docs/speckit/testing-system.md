# Flutter IM SDK 自动化测试体系（Testing System）

本项目的自动化测试遵循“发现 → 冻结 → 严格”的闭环，并以最小忽略集确保长期稳定断言。

## 1. 目录结构

speckit/
- speckit.specify（系统 Prompt 与硬性准则）
- speckit.clarify（待确认问题与白名单）
- speckit.plan（技术方案）
- speckit.tasks（任务拆解）
- speckit.implement（执行指令汇总）
- testing-system.md（本文档）
- chat/
  - single.md（单聊测试模型）
  - group.md（群聊测试模型）
- contact/
  - friend.md（好友测试模型）

## 2. 硬性准则（Must）
- 仅两种断言：`assert_api.assert_response_matches` 与 `assert_api.assert_error`。
- 成功体必须断言 `result` 全结构；不得忽略 `result`。
- 最小忽略集：`sequence/id`、所有时间类、`broadcast/onlineState`、偶发 `receiverList`；翻译 `targetLanguages/deliverOnlineOnly` 临时忽略，稳定后收紧。
- 事件断言必须精确匹配 `eventType`（非嗅探模式）。
- convId 语义：A onMessageSuccess → `msg.convId == to`；B onMessagesReceived → `messages[i].convId == from`。
- 调试仅限 WS 层（`WS_DEBUG/WS_RELAX`），用例中不出现调试分支。

## 3. 工作流（Discovery → Strict）
1) 发现：`CASES_DISCOVER=1 WS_DEBUG=1 pytest -q tests/test_chat.py::test_xxx -s`
2) 冻结：将实际稳定字段写入 `expected`；仅动态字段进 `ignore_keys`。
3) 严格：关闭 `CASES_DISCOVER` 再跑，必须全量匹配通过。

## 4. 前置与幂等
- 用户、登录、加好友等前置由 `tests/conftest.py` 统一处理。
- 用例不改被测端，只改本仓库。

## 5. 运行指令
- 单例发现：`CASES_DISCOVER=1 WS_DEBUG=1 pytest -q tests/test_chat.py::test_chat_send_and_received -s`
- 全量（排除已知 bug）：`pytest -q tests/test_chat.py -s -k 'not test_chat_translate_message_nonexistent_message'`

## 6. 依赖升级
- 4.19.1 一键：`cd im_flutter_sdk && HY_CHAT_VERSION=4.19.1 ./scripts/update_hyphenate.sh all --build`
- 详见 `tests/spec/DEPS_SPEC.md`
> 提示：speckit 文档已退役（仅供参考）。唯一权威规范：`docs/agents/AGENTS.zh.md`。
