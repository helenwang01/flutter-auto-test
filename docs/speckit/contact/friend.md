# Contact: 好友（Friend）测试模型

## 目标
- 建立/解除好友关系、黑名单等；作为消息场景的前置依赖

## 用例清单（与 tests/test_contact.py 对齐）
- 添加好友（A→B），B 接收邀请事件；B 接受；A/B 列表校验
- 删除好友、拉黑/取消拉黑
- 异常：不存在用户、重复添加、参数非法

## 断言风格
- 仅 `assert_response_matches` 与 `assert_error`
- 事件严格匹配 `eventType`
> 提示：speckit 文档已退役（仅供参考）。唯一权威规范：`docs/agents/AGENTS.zh.md`。
