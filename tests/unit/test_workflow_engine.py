"""Tests for the WorkflowRun aggregate state machine."""

import pytest

from nexus.domain.shared.entity import new_id
from nexus.domain.shared.errors import InvariantViolation
from nexus.domain.workflows.events import WorkflowRunFinished, WorkflowRunStarted
from nexus.domain.workflows.run import WorkflowRun
from nexus.domain.workflows.status import WorkflowStatus


def _new_run() -> WorkflowRun:
    return WorkflowRun.create(project_id=new_id(), graph_name="research")


def test_happy_path_succeeds() -> None:
    run = _new_run()
    assert run.status is WorkflowStatus.PENDING
    run.start()
    run.succeed()
    assert run.status is WorkflowStatus.SUCCEEDED


def test_fail_records_error() -> None:
    run = _new_run()
    run.start()
    run.fail("boom")
    assert run.status is WorkflowStatus.FAILED
    assert run.error == "boom"


def test_cannot_succeed_before_starting() -> None:
    run = _new_run()
    with pytest.raises(InvariantViolation):
        run.succeed()


def test_cannot_transition_from_terminal() -> None:
    run = _new_run()
    run.start()
    run.succeed()
    with pytest.raises(InvariantViolation):
        run.start()


def test_events_are_buffered_and_pulled() -> None:
    run = _new_run()
    run.start()
    run.succeed()
    events = run.pull_events()
    assert isinstance(events[0], WorkflowRunStarted)
    assert isinstance(events[1], WorkflowRunFinished)
    assert run.pull_events() == ()
