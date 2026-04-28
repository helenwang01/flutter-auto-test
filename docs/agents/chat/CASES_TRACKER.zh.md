# Chat 模块 Case 台账（精简版）

> 只记录：有问题 API、暂缓实现、`skip` 原因。  
> 不记录：正常稳定且已通过的常规 case。

## 1) 暂缓实现（按策略不纳入当前 strict 批次）

- `updateChatMessage`：`message` 对象入参，暂缓。
- `importMessages`：`message` 对象入参，暂缓。
- `modifyMessage`：端差异影响稳定性，暂缓。
- `downloadAttachment` / `downloadThumbnail`：`message` 对象入参，暂缓。
- `downloadMessageAttachmentInCombine` / `downloadMessageThumbnailInCombine`：`message` 对象入参，暂缓。
- `downloadAndParseCombineMessage`：`message` 对象入参，暂缓。
- `translateMessage`：`message` 对象入参，暂缓。
- `ackGroupMessageRead` / `asyncFetchGroupAcks`：群组语义，暂缓。
- `getThreadConversation`：thread 语义，暂缓。
- `resendMessage`：依赖失败消息前置构造，暂缓。
- `searchChatMsgFromDB`：历史存在 `MissingPlugin` 风险，暂缓。
- `fetchSupportLanguages`：`result` 为超长语言列表（当前 137 项），近期执行多次出现登录偶发超时，先保留非空断言，待环境稳定后一次性冻结为 strict 断言。

## 2) 已标记 skip 的 case（当前端非被测端语义）

- `tests/chat/test_chat_crud.py`
  - `test_chat_download_attachment_invalid_id_response`
  - `test_chat_download_thumbnail_invalid_id_response`
  - 原因：`message` 对象入参 + `MissingPlugin` 风险，按规则暂缓。

- `tests/chat/test_chat_s2_server_ops.py`
  - `test_chat_remove_messages_from_server_with_msg_ids_missing_msg_ids`
  - `test_chat_remove_messages_from_server_with_msg_ids_missing_conv_id`
  - `test_chat_remove_messages_from_server_with_ts_missing_timestamp`
  - `test_chat_remove_messages_from_server_with_ts_missing_conv_id`
  - `test_chat_report_message_missing_tag`
  - `test_chat_report_message_missing_reason`
  - 原因：必填缺失类在当前端可能返回 `MissingPluginException`（非被测端语义），按规则暂缓并 `skip`。

## 3) 已知“异常入参但非错误”语义（避免误写 assert_error）

- `getConversationsFromServerWithCursor`：`pageSize=0/-1` 返回成功结构（`result.cursor/list`）。
- `fetchConversationsFromServerWithPage`：`pageNum=0` 或 `pageSize=0` 返回成功结构（`result` 为 `list`）。
- `getPinnedConversationsFromServerWithCursor`：`pageSize=0/-1` 返回成功结构（`result.cursor/list`）。
- `deleteRemoteConversation`：`conversationType=2` 在当前端返回成功语义（`result=None`）。

## 4) 已冻结错误语义（需保持 strict）

- `deleteRemoteConversation.empty_conv_id` → `303 / "field channel cannot be null or empty"`
- `removeMessagesFromServerWithMsgIds.empty_msg_ids` → `110 / "Invalid parameter"`
- `removeMessagesFromServerWithTs.timestamp_zero` → `110 / "Invalid parameter"`
- `reportMessage.invalid_msg_id` → `500 / "message id is invalid"`
- `ackMessageRead.invalid_msg_id` → `500 / "Message is invalid"`

## 5) 维护规则

- 每次新增/调整/暂缓后仅更新本文件中的“问题项/暂缓/skip”。
- 不在此记录正常稳定 case。
- 每次改动后默认只回归本次修改的 case/文件，不做无必要全量回归。
