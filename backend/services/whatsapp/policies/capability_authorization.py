"""Capability authorization policy checking user linkage & WhatsApp capability scope."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from services.whatsapp.capabilities.registry import capability_registry


@dataclass
class AuthorizationDecision:
    allowed: bool
    reason: Optional[str] = None
    requires_account_link: bool = False


def authorize_capability_call(
    capability_name: str,
    *,
    linked_user_id: Optional[int],
) -> AuthorizationDecision:
    spec = capability_registry.get(capability_name)
    if spec is None:
        return AuthorizationDecision(allowed=False, reason="unknown_capability")
    if spec.requires_auth and not linked_user_id:
        return AuthorizationDecision(
            allowed=False,
            reason="account_link_required",
            requires_account_link=True,
        )
    return AuthorizationDecision(allowed=True)
