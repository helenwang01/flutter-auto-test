from __future__ import annotations

import time

from src import Cmd, GroupChangeEvent


def new_group_name(prefix: str = "auto_group") -> str:
    return f"{prefix}_{int(time.time() * 1000)}"


def extract_group_id(resp: dict) -> str:
    result = resp.get("result")
    if isinstance(result, dict):
        gid = result.get("groupId")
        if isinstance(gid, str) and gid:
            return gid
    return ""


def member_count(resp: dict) -> int:
    result = resp.get("result") or {}
    value = result.get("memberCount")
    if isinstance(value, int):
        return value
    members = result.get("memberList")
    if isinstance(members, list):
        return len(members)
    return 0


def member_list(resp: dict) -> list[str]:
    result = resp.get("result") or {}
    members = result.get("memberList")
    if not isinstance(members, list):
        return []
    return [x for x in members if isinstance(x, str)]


def assert_group_members_exact(resp: dict, expected_members: list[str], *, err_prefix: str) -> None:
    actual = member_list(resp)
    assert sorted(actual) == sorted(expected_members), (
        f"{err_prefix}成员列表不一致: expected={sorted(expected_members)}, actual={sorted(actual)}, resp={resp}"
    )


def event_type(evt: dict) -> str:
    v = evt.get("eventType")
    assert isinstance(v, str) and v, f"群组回调 eventType 非法: {evt}"
    return v


def collect_group_events(
    device,
    *,
    expected_event_types: set[str],
    group_id: str | None = None,
    allow_missing_group_id: bool = False,
    required_all_event_types: set[str] | None = None,
    timeout: float = 10.0,
    idle_grace_window: float = 0.8,
) -> list[dict]:
    required_all = set(required_all_event_types or set())
    for required_type in required_all:
        assert required_type in expected_event_types, (
            f"required 事件必须包含在 expected_event_types 中: required={required_type}, "
            f"expected={sorted(expected_event_types)}"
        )

    deadline = time.monotonic() + timeout
    matched: list[dict] = []
    matched_types: set[str] = set()
    seen_event_types: list[str] = []
    last_matched_at = 0.0

    def _requirements_satisfied() -> bool:
        return (not required_all) or required_all.issubset(matched_types)

    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            if matched and _requirements_satisfied():
                return matched
            raise AssertionError(
                "群组回调未满足期望: "
                f"required_all={sorted(required_all)}, matched={sorted(matched_types)}, "
                f"expected={sorted(expected_event_types)}, seen={seen_event_types}"
            )

        if matched and _requirements_satisfied() and (time.monotonic() - last_matched_at) >= idle_grace_window:
            return matched

        evt = device.receive_message(timeout=min(remaining, 1.0))
        items: list[dict] = []
        if isinstance(evt, dict):
            items = [evt]
        elif isinstance(evt, list):
            items = [x for x in evt if isinstance(x, dict)]
        if not items:
            continue

        now = time.monotonic()
        for item in items:
            if item.get("type") != "event":
                continue
            evt_type = item.get("eventType")
            if not isinstance(evt_type, str):
                continue
            seen_event_types.append(evt_type)
            if evt_type not in expected_event_types:
                continue

            if group_id is not None:
                data = item.get("data")
                if not isinstance(data, dict):
                    continue
                actual_gid = data.get("groupId")
                if actual_gid is None:
                    if not allow_missing_group_id:
                        continue
                elif actual_gid != group_id:
                    continue

            matched.append(item)
            matched_types.add(evt_type)
            last_matched_at = now


def _assert_any_non_empty_str_field(
    data: dict,
    field_candidates: tuple[str, ...],
    *,
    field_label: str,
    evt: dict,
    expected_value: str | None = None,
) -> None:
    for key in field_candidates:
        if key not in data:
            continue
        value = data.get(key)
        if isinstance(value, str) and value:
            if expected_value is not None:
                assert value == expected_value, (
                    f"{field_label} 字段值不匹配: expected={expected_value}, actual={value}, evt={evt}"
                )
            return
    raise AssertionError(
        f"群组回调 data 缺少有效 {field_label} 字段，候选={field_candidates}, data={data}, evt={evt}"
    )


def _assert_if_present_non_empty_str_field(
    data: dict,
    field_candidates: tuple[str, ...],
    *,
    field_label: str,
    evt: dict,
) -> None:
    exists = False
    for key in field_candidates:
        if key not in data:
            continue
        exists = True
        value = data.get(key)
        if isinstance(value, str) and value:
            return
    if exists:
        raise AssertionError(
            f"群组回调 data 的 {field_label} 字段存在但值无效，候选={field_candidates}, data={data}, evt={evt}"
        )


def _assert_any_str_field(
    data: dict,
    field_candidates: tuple[str, ...],
    *,
    field_label: str,
    evt: dict,
) -> None:
    for key in field_candidates:
        if key not in data:
            continue
        value = data.get(key)
        if isinstance(value, str):
            return
    raise AssertionError(
        f"群组回调 data 缺少有效 {field_label} 字符串字段，候选={field_candidates}, data={data}, evt={evt}"
    )


def _assert_list_field_contains_user(
    data: dict,
    field_candidates: tuple[str, ...],
    *,
    field_label: str,
    expected_member: str | None,
    evt: dict,
) -> None:
    for key in field_candidates:
        if key not in data:
            continue
        value = data.get(key)
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            if expected_member is not None:
                assert expected_member in value, (
                    f"{field_label} 不包含预期成员: expected_member={expected_member}, actual={value}, evt={evt}"
                )
            return
    raise AssertionError(
        f"群组回调 data 缺少有效 {field_label} 列表字段，候选={field_candidates}, data={data}, evt={evt}"
    )


def _assert_member_field(data: dict, *, expected_member: str | None, evt: dict) -> None:
    member_keys = ("member", "userId", "username")
    member_list_keys = ("members", "userIds", "users")
    for key in member_keys:
        if key not in data:
            continue
        value = data.get(key)
        if isinstance(value, str) and value:
            if expected_member is not None:
                assert value == expected_member, (
                    f"member 字段值不匹配: expected={expected_member}, actual={value}, evt={evt}"
                )
            return
    for key in member_list_keys:
        if key not in data:
            continue
        value = data.get(key)
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            if expected_member is not None:
                assert expected_member in value, (
                    f"members 字段不包含预期成员: expected_member={expected_member}, actual={value}, evt={evt}"
                )
            return
    raise AssertionError(f"群组回调 data 缺少成员字段(member/members)，data={data}, evt={evt}")


def assert_group_event_data_fields(
    *,
    event_type_value: str,
    data: dict,
    expected_inviter: str | None,
    expected_member: str | None,
    evt: dict,
) -> None:
    invitation_events = {
        GroupChangeEvent.ON_INVITATION_RECEIVED.value,
        GroupChangeEvent.ON_AUTO_ACCEPT_INVITATION.value,
        "onAutoAcceptInvitationFromGroup",
    }
    if event_type_value in invitation_events:
        _assert_any_non_empty_str_field(
            data,
            ("inviter", "from", "operator"),
            field_label="inviter",
            expected_value=expected_inviter,
            evt=evt,
        )
        _assert_if_present_non_empty_str_field(
            data,
            ("groupName", "name"),
            field_label="groupName",
            evt=evt,
        )
        return

    if event_type_value == "onMemberJoinedFromGroup":
        _assert_member_field(data, expected_member=expected_member, evt=evt)
        return

    if event_type_value == "onAllowListRemovedFromGroup":
        _assert_list_field_contains_user(
            data,
            ("members", "whitelist", "allowList"),
            field_label="allowList",
            expected_member=expected_member,
            evt=evt,
        )
        return

    removed_events = {
        GroupChangeEvent.ON_USER_REMOVED.value,
        "onUserRemovedFromGroup",
        "onLeaveFromGroup",
    }
    if event_type_value in removed_events:
        _assert_any_non_empty_str_field(
            data,
            ("groupName", "name"),
            field_label="groupName",
            evt=evt,
        )
        return

    if event_type_value == GroupChangeEvent.ON_GROUP_DESTROYED.value:
        _assert_any_str_field(
            data,
            ("groupName", "name"),
            field_label="groupName",
            evt=evt,
        )


def assert_group_event(
    assert_api,
    evt: dict,
    *,
    event_type_value: str,
    group_id: str,
    allow_missing_group_id: bool = False,
    expected_inviter: str | None = None,
    expected_member: str | None = None,
) -> None:
    assert_api.assert_response_matches(
        evt,
        expected={
            "type": "event",
            "eventType": event_type_value,
        },
        ignore_keys={"timestamp", "sequence", "data"},
    )
    assert "data" in evt, f"群组回调缺少 data 字段: {evt}"
    data = evt.get("data")
    assert isinstance(data, dict), f"群组回调 data 不是 dict: {evt}"
    if not allow_missing_group_id or "groupId" in data:
        assert data.get("groupId") == group_id, f"群组回调 groupId 不匹配: expected={group_id}, actual={evt}"
    assert_group_event_data_fields(
        event_type_value=event_type_value,
        data=data,
        expected_inviter=expected_inviter,
        expected_member=expected_member,
        evt=evt,
    )


def assert_group_events(
    assert_api,
    events: list[dict],
    *,
    expected_event_types: set[str],
    group_id: str,
    allow_missing_group_id: bool = False,
    required_all_event_types: set[str] | None = None,
    expected_inviter: str | None = None,
    expected_member: str | None = None,
) -> None:
    assert events, "群组回调列表为空"
    required_all = set(required_all_event_types or set())
    seen_types: set[str] = set()

    for evt in events:
        evt_type = event_type(evt)
        assert evt_type in expected_event_types, (
            f"群组回调事件类型不在 expected 中: eventType={evt_type}, expected={sorted(expected_event_types)}, evt={evt}"
        )
        assert_group_event(
            assert_api,
            evt,
            event_type_value=evt_type,
            group_id=group_id,
            allow_missing_group_id=allow_missing_group_id,
            expected_inviter=expected_inviter,
            expected_member=expected_member,
        )
        seen_types.add(evt_type)

    if required_all:
        missing = required_all - seen_types
        assert not missing, (
            f"群组回调缺少必选事件: missing={sorted(missing)}, seen={sorted(seen_types)}, "
            f"required_all={sorted(required_all)}"
        )


def assert_group_snapshot(
    assert_api,
    resp: dict,
    *,
    cmd: str,
    group_id: str,
    group_name: str,
    owner: str,
    expected_desc: str = "auto-test group",
    member_count_value: int | None = None,
    member_list_value: list[str] | None = None,
    is_member_allow_to_invite: bool = False,
    device: str = "deviceA",
) -> None:
    expected_result = {
        "groupId": group_id,
        "name": group_name,
        "owner": owner,
        "desc": expected_desc,
        "ext": "auto-ext",
        "announcement": "",
        "avatarUrl": "",
        "maxUserCount": 200,
        "adminList": [],
        "blockList": [],
        "muteList": [],
        "isDisabled": False,
        "isAllMemberMuted": False,
        "permissionType": 2,
        "isMemberOnly": True,
        "isMemberAllowToInvite": is_member_allow_to_invite,
        "messageBlocked": False,
    }
    # 最小忽略：固定保留 sequence；对端侧可能漂移的辅助字段按不确定字段处理
    ignore_keys = {"sequence", "noticeEnable"}
    if member_count_value is None:
        ignore_keys.add("memberCount")
    else:
        expected_result["memberCount"] = member_count_value
    if member_list_value is None:
        ignore_keys.add("memberList")
    else:
        expected_result["memberList"] = member_list_value

    assert_api.assert_response_matches(
        resp,
        expected={
            "manager": "GroupManager",
            "cmd": cmd,
            "device": device,
            "result": expected_result,
        },
        ignore_keys=ignore_keys,
    )


def create_group(
    device_a,
    assert_api,
    *,
    owner: str,
    group_name: str,
    invite_members: list[str],
    style: int = 0,
):
    resp_create = device_a.call(
        "GroupManager",
        Cmd.createGroup.value,
        info={
            "groupName": group_name,
            "desc": "auto-test group",
            "inviteMembers": invite_members,
            "inviteReason": "auto-case",
            "options": {
                "style": style,
                "maxCount": 200,
                "inviteNeedConfirm": False,
                "ext": "auto-ext",
            },
        },
    )
    gid = extract_group_id(resp_create)
    assert gid, f"createGroup 返回中未获取到 groupId: {resp_create}"
    assert_group_snapshot(
        assert_api,
        resp_create,
        cmd=Cmd.createGroup.value,
        group_id=gid,
        group_name=group_name,
        owner=owner,
        member_count_value=1 + len(invite_members),
        is_member_allow_to_invite=(style == 1),
    )
    return gid, resp_create


def destroy_group(device_a, assert_api, group_id: str, *, device_b=None):
    resp_destroy = device_a.call("GroupManager", Cmd.destroyGroup.value, info={"groupId": group_id})
    assert_api.assert_response_matches(
        resp_destroy,
        expected={
            "manager": "GroupManager",
            "cmd": Cmd.destroyGroup.value,
            "device": "deviceA",
            "result": True,
        },
        ignore_keys={"sequence"},
    )
    if device_b is not None:
        expected = {GroupChangeEvent.ON_GROUP_DESTROYED.value}
        events = collect_group_events(
            device_b,
            expected_event_types=expected,
            group_id=group_id,
            required_all_event_types=expected,
            timeout=10.0,
        )
        assert_group_events(
            assert_api,
            events,
            expected_event_types=expected,
            group_id=group_id,
            required_all_event_types=expected,
        )
