import pytest

from app.models.enums import ActionStatus, ActionType, RiskLevel
from app.services.risk_engine import can_execute, can_transition, risk_level_for


@pytest.mark.parametrize(
    "action_type,expected",
    [
        (ActionType.thank_you_draft, RiskLevel.medium),
        (ActionType.follow_up_draft, RiskLevel.medium),
        (ActionType.create_reminder, RiskLevel.medium),
        (ActionType.mark_followup_scheduled, RiskLevel.medium),
        (ActionType.send_email, RiskLevel.high),
        (ActionType.modify_calendar, RiskLevel.high),
        (ActionType.archive_delete, RiskLevel.high),
        (ActionType.send_availability, RiskLevel.high),
        (ActionType.invite_attendees, RiskLevel.high),
    ],
)
def test_risk_level_mapping(action_type, expected):
    assert risk_level_for(action_type) == expected


def test_pending_can_move_to_approved_rejected_or_edited():
    assert can_transition(ActionStatus.pending, ActionStatus.approved)
    assert can_transition(ActionStatus.pending, ActionStatus.rejected)
    assert can_transition(ActionStatus.pending, ActionStatus.edited)
    assert not can_transition(ActionStatus.pending, ActionStatus.executed)


def test_high_risk_action_cannot_skip_approval_to_execute():
    # No status can reach 'executed' except from 'approved' - this holds
    # regardless of risk level since risk level isn't tracked in the FSM,
    # only via risk_engine.can_execute gating on current status.
    assert not can_execute(ActionStatus.pending)
    assert not can_execute(ActionStatus.edited)
    assert can_execute(ActionStatus.approved)


def test_rejected_and_executed_are_terminal():
    assert not can_transition(ActionStatus.rejected, ActionStatus.approved)
    assert not can_transition(ActionStatus.executed, ActionStatus.pending)
