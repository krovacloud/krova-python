"""The error types: how a failed response becomes a ``KrovaError``, how it prints, and the
helpers that keep text from a Cube from reaching a terminal as control characters."""

from __future__ import annotations

import datetime

import httpx
import pytest

from krova import (
    BillingRefusedError,
    CancelPendingError,
    CapacityFullError,
    CubeInErrorStateError,
    CycleEndedError,
    ExtendRefusedError,
    ForbiddenCubeScopedKeyError,
    InsufficientFundsError,
    KrovaError,
    MonthlyCubeNoDeleteError,
    NoPlanError,
    NoPoolError,
    PeriodEndedError,
    PoolFullError,
    PortWaitTimeout,
    ProcessError,
    RefusalError,
    RunJobError,
    RunTimeoutError,
    SshError,
    StoppedLimitError,
)
from krova.errors import (
    OutputLimitError,
    TerminationProtectedError,
    error_from_response,
    safe_text,
    termination_protected_from,
)

# error_from_response ----------------------------------------------------------------------------


def test_a_string_error_with_a_top_level_code():
    response = httpx.Response(409, json={"error": "Cube is paused.", "code": "cube_paused"})

    error = error_from_response(response)

    assert (error.status, error.message, error.code) == (409, "Cube is paused.", "cube_paused")
    assert error.body == {"error": "Cube is paused.", "code": "cube_paused"}


def test_a_top_level_code_that_is_not_text_is_dropped():
    error = error_from_response(httpx.Response(400, json={"error": "no", "code": 7}))

    assert (error.message, error.code) == ("no", None)


def test_a_nested_error_without_a_text_message_falls_back_to_the_reason_phrase():
    body = {"error": {"code": "bad", "message": 5}}

    error = error_from_response(httpx.Response(400, json=body))

    assert (error.message, error.code) == ("Bad Request", "bad")


def test_a_json_body_that_is_not_an_object_is_kept_and_the_reason_phrase_is_the_message():
    error = error_from_response(httpx.Response(500, json=["x"]))

    assert error.message == "Internal Server Error"
    assert error.code is None
    assert error.body == ["x"]


def test_an_empty_body_with_no_reason_phrase_names_the_status():
    """599 has no reason phrase in httpx, so the message cannot be empty."""
    error = error_from_response(httpx.Response(599, text=""))

    assert error.message == "Request failed with status 599"
    assert error.body is None


def test_the_error_code_header_wins_over_the_code_in_the_body():
    response = httpx.Response(
        400, json={"error": "no", "code": "from_body"}, headers={"x-error-code": "from_header"}
    )

    assert error_from_response(response).code == "from_header"


def test_the_request_id_and_headers_come_from_the_response():
    response = httpx.Response(
        429, json={"error": "slow"}, headers={"X-Request-Id": "req_1", "Retry-After": "3"}
    )

    error = error_from_response(response)

    assert error.request_id == "req_1"
    assert error.headers["retry-after"] == "3"


# KrovaError printing ----------------------------------------------------------------------------


def test_a_bare_error_prints_only_its_message():
    assert str(KrovaError("boom")) == "boom"


def test_an_error_prints_the_status_code_and_request_id_that_it_has():
    assert str(KrovaError("boom", status=500)) == "boom (status=500)"
    assert (
        str(KrovaError("boom", status=409, code="clash", request_id="req_9"))
        == "boom (status=409, code=clash, request_id=req_9)"
    )
    assert str(KrovaError("boom", request_id="req_9")) == "boom (request_id=req_9)"


def test_a_status_of_zero_is_still_printed():
    """``status`` is checked against None, not for truth."""
    assert str(KrovaError("boom", status=0)) == "boom (status=0)"


# TerminationProtectedError ----------------------------------------------------------------------


def _refusal(body: object) -> KrovaError:
    return KrovaError(
        "Protected.", status=409, code="termination_protected", request_id="req_2", body=body
    )


def test_the_cube_block_of_the_body_fills_the_typed_error():
    body = {
        "error": {
            "code": "termination_protected",
            "cube": {
                "id": "cub_9",
                "terminationProtectionChangedAt": "2026-12-01T00:00:00.000Z",
                "terminationProtectionChangedBy": "user:u1",
            },
        }
    }

    typed = termination_protected_from(_refusal(body), "cub_1")

    assert isinstance(typed, TerminationProtectedError)
    assert (typed.cube_id, typed.changed_at, typed.changed_by) == (
        "cub_9",
        "2026-12-01T00:00:00.000Z",
        "user:u1",
    )
    assert (typed.status, typed.code, typed.request_id) == (409, "termination_protected", "req_2")
    assert typed.body is body


def test_values_in_the_cube_block_that_are_not_text_are_ignored():
    body = {"error": {"cube": {"id": 5, "terminationProtectionChangedAt": 12}}}

    typed = termination_protected_from(_refusal(body), "cub_1")

    assert typed is not None
    assert (typed.cube_id, typed.changed_at, typed.changed_by) == ("cub_1", None, None)


@pytest.mark.parametrize("body", ["a string", None, {"error": "text"}, {"error": {"cube": "x"}}])
def test_a_body_of_another_shape_falls_back_to_the_id_passed(body: object):
    typed = termination_protected_from(_refusal(body), "cub_1")

    assert typed is not None
    assert (typed.cube_id, typed.changed_at, typed.changed_by) == ("cub_1", None, None)


@pytest.mark.parametrize(
    ("status", "code"),
    [(409, "other"), (409, None), (403, "termination_protected"), (None, "termination_protected")],
)
def test_only_a_409_with_the_termination_code_is_the_typed_error(status, code):
    error = KrovaError("no", status=status, code=code)

    assert termination_protected_from(error, "cub_1") is None


def test_the_typed_error_defaults_to_the_409_it_stands_for():
    typed = TerminationProtectedError("Protected.", cube_id="cub_1")

    assert (typed.status, typed.code) == (409, "termination_protected")
    assert isinstance(typed, KrovaError)


# the typed refusals of the Sandbox Pool and monthly Cube billing ---------------------------------

REFUSALS = [
    (409, "no_plan", NoPlanError, BillingRefusedError),
    (409, "no_pool", NoPoolError, BillingRefusedError),
    (409, "pool_full", PoolFullError, BillingRefusedError),
    (409, "capacity_full", CapacityFullError, BillingRefusedError),
    (409, "stopped_limit", StoppedLimitError, BillingRefusedError),
    (409, "insufficient_funds", InsufficientFundsError, BillingRefusedError),
    (409, "period_ended", PeriodEndedError, RefusalError),
    (409, "cycle_ended", CycleEndedError, RefusalError),
    (409, "cancel_pending", CancelPendingError, RefusalError),
    (409, "cube_in_error", CubeInErrorStateError, RefusalError),
    (409, "monthly_cube_no_delete", MonthlyCubeNoDeleteError, RefusalError),
    (403, "forbidden_cube_scoped_key", ForbiddenCubeScopedKeyError, RefusalError),
]


@pytest.mark.parametrize(("status", "code", "kind", "base"), REFUSALS)
def test_a_flat_refusal_becomes_its_typed_error(status, code, kind, base):
    response = httpx.Response(
        status, json={"error": "Refused.", "code": code}, headers={"x-request-id": "req_9"}
    )

    error = error_from_response(response)

    assert type(error) is kind
    assert isinstance(error, base) and isinstance(error, KrovaError)
    assert (error.status, error.code, error.message, error.request_id) == (
        status,
        code,
        "Refused.",
        "req_9",
    )


@pytest.mark.parametrize(("status", "code", "kind", "base"), REFUSALS)
def test_a_refusal_code_with_another_status_is_a_plain_error(status, code, kind, base):
    error = error_from_response(httpx.Response(418, json={"error": "No.", "code": code}))

    assert type(error) is KrovaError
    assert error.code == code


def test_the_refusal_type_is_chosen_by_the_error_code_header_too():
    response = httpx.Response(
        409, json={"error": "Full."}, headers={"x-error-code": "pool_full"}
    )

    assert type(error_from_response(response)) is PoolFullError


def test_details_are_every_field_beside_error_and_code():
    body = {"error": "Full.", "code": "capacity_full", "dimension": "disk", "extra": [1]}

    error = error_from_response(httpx.Response(409, json=body))

    assert error.details == {"dimension": "disk", "extra": [1]}
    assert error.dimension == "disk"


def test_details_are_empty_when_the_body_is_not_an_object():
    error = RefusalError("x", status=409, code="no_plan", body=["x"])

    assert error.details == {}


def test_a_pool_full_error_reads_the_resource_and_what_to_buy():
    body = {
        "error": "Pool full.",
        "code": "pool_full",
        "resource": "disk",
        "short": {"vcpus": 0, "ramGb": 0, "diskGb": 20},
        "pool": {"vcpus": 2, "ramGb": 4, "diskGb": 40},
        "used": {"vcpus": 1, "ramGb": 2, "diskGb": 40},
        "upsell": {"addDiskGb": 20, "monthlyCents": 100},
    }

    error = error_from_response(httpx.Response(409, json=body))

    assert error.resource == "disk"
    assert error.short == {"vcpus": 0, "ramGb": 0, "diskGb": 20}
    assert error.pool == {"vcpus": 2, "ramGb": 4, "diskGb": 40}
    assert error.used == {"vcpus": 1, "ramGb": 2, "diskGb": 40}
    assert error.upsell == {"addDiskGb": 20, "monthlyCents": 100}


def test_a_pool_full_error_at_the_largest_size_has_no_upsell_and_missing_fields_read_as_none():
    error = error_from_response(
        httpx.Response(409, json={"error": "Full.", "code": "pool_full", "upsell": None})
    )

    assert (error.resource, error.short, error.pool, error.used, error.upsell) == (None,) * 5


def test_a_stopped_limit_error_reads_the_limit_and_the_count():
    body = {"error": "Cap.", "code": "stopped_limit", "limit": 5, "current": 6}

    error = error_from_response(httpx.Response(409, json=body))

    assert (error.limit, error.current) == (5, 6)


def test_an_insufficient_funds_error_reads_the_price_and_the_shortfall():
    body = {"error": "No.", "code": "insufficient_funds", "priceUsd": 12, "shortfallUsd": 3.5}

    error = error_from_response(httpx.Response(409, json=body))

    assert (error.price_usd, error.shortfall_usd) == (12.0, 3.5)


def test_typed_fields_that_are_not_the_right_type_read_as_none():
    stopped = error_from_response(
        httpx.Response(409, json={"error": "x", "code": "stopped_limit", "limit": "5",
                                  "current": True})  # fmt: skip
    )
    funds = error_from_response(
        httpx.Response(409, json={"error": "x", "code": "insufficient_funds", "priceUsd": "12",
                                  "shortfallUsd": None})  # fmt: skip
    )
    capacity = error_from_response(
        httpx.Response(409, json={"error": "x", "code": "capacity_full", "dimension": 3})
    )

    assert (stopped.limit, stopped.current) == (None, None)
    assert (funds.price_usd, funds.shortfall_usd) == (None, None)
    assert capacity.dimension is None


def test_a_monthly_cube_no_delete_error_reads_the_cycle_end():
    body = {"error": "Cancel.", "code": "monthly_cube_no_delete", "cycleEndsAt": None}

    assert error_from_response(httpx.Response(409, json=body)).cycle_ends_at is None


def test_a_typed_refusal_prints_like_any_krova_error():
    error = error_from_response(httpx.Response(409, json={"error": "Full.", "code": "pool_full"}))

    assert str(error) == "Full. (status=409, code=pool_full)"


# the SDK's own errors ---------------------------------------------------------------------------


def test_an_error_the_sdk_raises_has_no_status():
    error = ExtendRefusedError("earlier", "would shorten", delete_at=datetime.datetime(2026, 1, 1))

    assert error.status is None
    assert (error.reason, error.delete_at) == ("earlier", datetime.datetime(2026, 1, 1))
    assert str(error) == "would shorten"


def test_run_job_error_defaults_say_the_cube_was_not_deleted_and_nothing_failed_to_delete():
    error = RunJobError("job failed")

    assert (error.cube_id, error.deleted, error.delete_error) == (None, False, None)


def test_process_error_carries_the_process_id():
    assert ProcessError("no process", process_id="p1").process_id == "p1"
    assert ProcessError("no process").process_id is None
    assert issubclass(ProcessError, SshError)


def test_output_limit_error_names_the_limit_and_the_stream():
    error = OutputLimitError("too much", limit=1024, stream="stderr")

    assert (error.limit, error.stream) == (1024, "stderr")
    assert isinstance(error, SshError)


def test_run_timeout_error_keeps_what_the_command_printed():
    error = RunTimeoutError("slow", timeout=2.5, stdout="out", stderr="err")

    assert (error.timeout, error.stdout, error.stderr) == (2.5, "out", "err")
    assert RunTimeoutError("slow", timeout=1.0).stdout == ""


def test_port_wait_timeout_defaults_to_a_wait_that_merely_ran_out():
    error = PortWaitTimeout("nothing listened", port=8080, timeout=30.0)

    assert (error.port, error.timeout) == (8080, 30.0)
    assert (error.process_id, error.exited) == (None, False)
    assert (error.exit_code, error.stderr) == (None, "")


# safe_text --------------------------------------------------------------------------------------


def test_safe_text_writes_control_characters_out_as_hex():
    assert safe_text("a\x1b[2Jb") == "a\\x1b[2Jb"
    assert safe_text("x\x00y\x7fz\x85") == "x\\x00y\\x7fz\\x85"


def test_safe_text_escapes_newline_and_tab_unless_lines_are_kept():
    assert safe_text("a\nb\tc") == "a\\x0ab\\x09c"
    assert safe_text("a\nb\tc", keep_lines=True) == "a\nb\tc"


def test_safe_text_keeps_other_control_characters_escaped_when_lines_are_kept():
    assert safe_text("a\x1bb\rc", keep_lines=True) == "a\\x1bb\\x0dc"


def test_safe_text_leaves_printable_and_non_ascii_text_alone():
    text = "naïve café 日本語 ~!"

    assert safe_text(text) == text
