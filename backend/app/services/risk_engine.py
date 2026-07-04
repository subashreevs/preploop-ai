from app.models.enums import ActionStatus, ActionType, RiskLevel

# Risk tier mapping per the spec's approval system: low actions never reach this
# table (they never become ProposedAction rows in the first place), medium
# actions need approval before becoming "executed", high actions need explicit
# approval and are never auto-executed.
ACTION_RISK_LEVELS: dict[ActionType, RiskLevel] = {
    ActionType.thank_you_draft: RiskLevel.medium,
    ActionType.follow_up_draft: RiskLevel.medium,
    ActionType.create_reminder: RiskLevel.medium,
    ActionType.mark_followup_scheduled: RiskLevel.medium,
    ActionType.send_email: RiskLevel.high,
    ActionType.modify_calendar: RiskLevel.high,
    ActionType.archive_delete: RiskLevel.high,
    ActionType.send_availability: RiskLevel.high,
    ActionType.invite_attendees: RiskLevel.high,
}

# Status transitions allowed by the approval queue state machine.
ALLOWED_TRANSITIONS: dict[ActionStatus, set[ActionStatus]] = {
    ActionStatus.pending: {ActionStatus.approved, ActionStatus.rejected, ActionStatus.edited},
    ActionStatus.edited: {ActionStatus.approved, ActionStatus.rejected},
    ActionStatus.approved: {ActionStatus.executed, ActionStatus.failed},
    ActionStatus.rejected: set(),
    ActionStatus.executed: set(),
    ActionStatus.failed: set(),
}


def risk_level_for(action_type: ActionType) -> RiskLevel:
    return ACTION_RISK_LEVELS[action_type]


def can_transition(current: ActionStatus, target: ActionStatus) -> bool:
    return target in ALLOWED_TRANSITIONS.get(current, set())


def can_execute(status: ActionStatus) -> bool:
    """Every risk tier - medium or high - must pass through 'approved' before execution."""
    return status == ActionStatus.approved
