"""Group lifecycle 异常用例（strict）。"""
from __future__ import annotations

import pytest

from src import Cmd
from src.tools.response_match import ne


pytestmark = [pytest.mark.client, pytest.mark.group]


_NONEXISTENT_GROUP_ID = "nonexistent_group_999999"


def test_group_create_group_empty_name(device_a, assert_api, user_a):
    resp = device_a.call(
        "GroupManager",
        Cmd.createGroup.value,
        info={
            "groupName": "",
            "desc": "auto-test group",
            "inviteMembers": [],
            "inviteReason": "auto-case",
            "options": {
                "style": 0,
                "maxCount": 200,
                "inviteNeedConfirm": False,
                "ext": "auto-ext",
            },
        },
    )
    assert_api.assert_response_matches(
        resp,
        expected={
            "manager": "GroupManager",
            "cmd": Cmd.createGroup.value,
            "device": "deviceA",
            "result": {
                "owner": user_a,
                "ext": "auto-ext",
                "permissionType": 2,
                "isAllMemberMuted": False,
                "adminList": [],
                "avatarUrl": "",
                "groupId": ne(""),
                "memberCount": 1,
                "isMemberOnly": True,
                "muteList": [],
                "isMemberAllowToInvite": False,
                "messageBlocked": False,
                "memberList": [],
                "blockList": [],
                "name": "",
                "maxUserCount": 200,
                "isDisabled": False,
                "desc": "auto-test group",
                "announcement": "",
            },
        },
        ignore_keys={"sequence"},
    )
    gid = ((resp.get("result") or {}).get("groupId")) if isinstance(resp.get("result"), dict) else None
    assert isinstance(gid, str) and gid, f"createGroup 空群名返回应包含可销毁的 groupId: {resp}"
    # 清理由该异常场景产生的群，避免污染环境
    resp_destroy = device_a.call("GroupManager", Cmd.destroyGroup.value, info={"groupId": gid})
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


def test_group_destroy_group_nonexistent(device_a, assert_api):
    resp = device_a.call("GroupManager", Cmd.destroyGroup.value, info={"groupId": _NONEXISTENT_GROUP_ID})
    assert_api.assert_error(resp, code=600, description="do not find this group")


def test_group_destroy_group_empty_group_id(device_a, assert_api):
    resp = device_a.call("GroupManager", Cmd.destroyGroup.value, info={"groupId": ""})
    assert_api.assert_error(resp, code=600, description="Group ID is invalid")


def test_group_get_group_with_id_nonexistent(device_a, assert_api):
    resp = device_a.call("GroupManager", Cmd.getGroupWithId.value, info={"groupId": _NONEXISTENT_GROUP_ID})
    assert_api.assert_response_matches(
        resp,
        expected={
            "manager": "GroupManager",
            "cmd": Cmd.getGroupWithId.value,
            "device": "deviceA",
            "result": None,
        },
        ignore_keys={"sequence"},
    )


def test_group_get_group_from_server_nonexistent(device_a, assert_api):
    resp = device_a.call(
        "GroupManager",
        Cmd.getGroupSpecificationFromServer.value,
        info={"groupId": _NONEXISTENT_GROUP_ID, "fetchMembers": True},
    )
    assert_api.assert_error(resp, code=600, description="do not find this group")
