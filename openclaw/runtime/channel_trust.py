"""Channel trust validation for OpenClaw/Sara.

Validates that incoming messages originate from trusted channels
and enforces per-channel policies (DM, group, allowlists).
"""

from __future__ import annotations

from typing import Any

from openclaw.runtime.config import channels_config, load_config
from openclaw.runtime import audit


TRUSTED_LOCAL_CALLERS = {"local:lofy"}


def validate_channel(channel: str, *, caller: str = "",
                     session: str = "") -> dict[str, Any]:
    """Validate that a channel+caller pair is trusted."""
    if not channel:
        channel = "local"

    # Local channels are always trusted for the owner
    if channel == "local" and caller in TRUSTED_LOCAL_CALLERS:
        return {"trusted": True, "channel": channel, "caller": caller,
                "policy": "owner_local"}

    if channel == "local":
        owner_list = load_config().get("commands", {}).get("ownerAllowFrom", [])
        if caller in owner_list:
            return {"trusted": True, "channel": channel, "caller": caller,
                    "policy": "owner_allowlist"}

    channels = channels_config()
    channel_type = channel.split(":")[0] if ":" in channel else channel
    config = channels.get(channel_type, {})

    if not config.get("enabled", False):
        audit.record_denial(tool="channel_trust", reason="channel_disabled",
                            caller=caller, channel=channel)
        return {"trusted": False, "channel": channel, "caller": caller,
                "reason": "channel_not_enabled"}

    allow_from = config.get("allowFrom", [])
    if allow_from and caller not in allow_from:
        audit.record_denial(tool="channel_trust", reason="caller_not_in_allowlist",
                            caller=caller, channel=channel)
        return {"trusted": False, "channel": channel, "caller": caller,
                "reason": "caller_not_in_channel_allowlist"}

    dm_policy = config.get("dmPolicy", "disabled")
    group_policy = config.get("groupPolicy", "disabled")

    return {"trusted": True, "channel": channel, "caller": caller,
            "dm_policy": dm_policy, "group_policy": group_policy}


def is_owner(caller: str) -> bool:
    owner_list = load_config().get("commands", {}).get("ownerAllowFrom", [])
    return caller in owner_list or caller in TRUSTED_LOCAL_CALLERS
