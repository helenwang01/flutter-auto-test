# Chat: 单聊（Single Chat）测试模型

> 全局用例规范见 `tests/spec/CASES_SPEC.md`；本文件为单聊领域速查。

## 入参（与被测端对齐）
- Text 最小结构：
  - `from`, `to`, `chatType=0`, `direction=0`
  - `body: {type:0, content}`
  - 建议默认：`hasReadAck=false, needGroupAck=false, isThread=false, deliverOnlineOnly=false`

## 关键事件
- `onMessageSuccess`（A 端：`data.msgId` 临时；`data.msg.msgId` 服务端真实）
- `onMessagesReceived`（B 端）

## 断言要点
- A: `msg.convId == to`；B: `messages[i].convId == from`
- 最小忽略：时间类、`sequence/id`、`broadcast/onlineState`、偶发 `receiverList`
- 事件 envelope：`type="event"` + `eventType`

## 用例清单
- 发送并收到：A→B 文本，A 收 onMessageSuccess，B 收 onMessagesReceived
- 自发自收异常：A→A，不应产生有效成功回调（或错误按返回实际收敛）
- 翻译：`getMessage` 取整条 → `translateMessage`，校验 `body.translations`（目标语言按 `fetchSupportLanguages` 选择）
> 提示：speckit 文档已退役（仅供参考）。唯一权威规范：`docs/agents/AGENTS.zh.md`。
