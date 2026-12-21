"""Background startup runner and state-machine driver mixin for CreoStartup (DEV-142)."""

from __future__ import annotations

import hashlib
import os
import subprocess
from pathlib import Path


def _cs():
    from creo_mechdog import creo_startup

    return creo_startup


class CreoStartupRunnerMixin:
    """Lifecycle runner methods split out of :class:`creo_mechdog.creo_startup.CreoStartup`."""

    def _run(self, retry: bool, force_new_session: bool = False) -> None:
        try:
            settings = _cs().Settings.load()
            self._directory = self._target_directory(settings)
            # BUG-139: total budget is configurable; preparation and connection are
            # accounted separately inside _drive but both capped by this deadline.
            deadline = (
                self._attempt_started
                if self._attempt_started is not None
                else _cs().time.monotonic()
            ) + settings.total_budget
            self._attempt_deadline = deadline
            while not self._stop.is_set():
                try:
                    with _cs().coordination_lock(self._directory):
                        state_path = self._directory / "state.json"
                        try:
                            shared = _cs().read_startup_state(state_path, _cs().bridge.read_json)
                        except _cs().StartupStateError as exc:
                            if not self._restore_preboot_history(settings, exc, deadline):
                                self._recheck_untrusted_state(settings, exc)
                                return
                            shared = _cs().read_startup_state(state_path, _cs().bridge.read_json)
                        if self._shared_satisfies_attempt(shared):
                            with self._mutex:
                                self._state = {**shared, "coordinated": True}
                            return
                        self._drive(settings, retry, deadline, force_new_session=force_new_session)
                    return
                except _cs().CoordinatorBusy:
                    state_path = self._directory / "state.json"
                    if state_path.is_file():
                        try:
                            shared = _cs().read_startup_state(state_path, _cs().bridge.read_json)
                        except _cs().StartupStateError as exc:
                            # The active coordinator might be reconciling this
                            # history. Only its lock holder may back up/replace it.
                            self._publish(
                                "checking",
                                "Waiting for the shared coordinator before reconciling unreadable startup history",
                                shared=False,
                                coordination_error=exc.payload,
                            )
                            if _cs().time.monotonic() >= deadline:
                                self._publish(
                                    "timeout",
                                    "Shared startup coordinator remained busy; preserve history and retry after it finishes",
                                    shared=False,
                                )
                                return
                            self._stop.wait(0.5)
                            continue
                        with self._mutex:
                            # A pre-retry ready snapshot cannot satisfy a new check.
                            # Otherwise polling can see ready, then regress to building.
                            if shared.get(
                                "state"
                            ) in _cs().ACTIVE or self._shared_satisfies_attempt(shared):
                                self._state = {**shared, "coordinated": True}
                            else:
                                self._state.update(
                                    state="checking",
                                    connected=False,
                                    message="Waiting for the shared coordinator; previous ready has not verified this retry",
                                    coordinated=True,
                                )
                        if self._shared_satisfies_attempt(shared):
                            return
                    if _cs().time.monotonic() >= deadline:
                        self._publish(
                            "timeout",
                            "Timed out waiting for the shared startup coordinator; inspect startup status before retrying",
                            shared=False,
                        )
                        return
                    self._stop.wait(0.5)
        except _cs().StartupStateError as exc:
            self._recheck_untrusted_state(settings, exc)
        except _cs().CoordinatorLockError as exc:
            # A lock access error is neither channel contention nor a
            # configuration verdict; classify it explicitly instead of letting
            # it fall into the generic configuration_error branch (BUG-057).
            _cs().LOG.warning("Startup coordination lock access failed")
            self._publish(
                "lock_error",
                "The startup coordination lock could not be opened; this is a "
                "lock access error (check directory permissions and antivirus "
                "locks), not a configuration error. Retry after the lock "
                "becomes accessible; existing Creo and startup history were preserved",
                shared=False,
                coordination_error=exc.payload,
            )
        except subprocess.TimeoutExpired as exc:
            self._publish(
                "timeout",
                "Native build/preparation subprocess exceeded its budget; inspect build logs and retry after preparation has returned. No Creo process was closed.",
                subprocess_budget_seconds=exc.timeout,
                shared=False,
            )
        except _cs().panel_session_guard.PanelSessionLocked as exc:
            _cs().LOG.warning("Creo startup blocked by resident panel guard")
            self._publish_panel_lock(exc)
        except Exception as exc:
            # Exceptions may carry local paths; never echo raw launch environment,
            # configured session IDs, process command lines or PSF/license text.
            _cs().LOG.warning("Creo startup failed (%s)", type(exc).__name__)
            message = (
                str(exc)
                if isinstance(exc, ValueError)
                else f"Startup preparation failed ({type(exc).__name__}); check installation/configuration and build logs"
            )
            self._publish("configuration_error", message, shared=False)
        finally:
            # Deadlines bound this attempt, not a later explicit live probe.
            with self._mutex:
                self._attempt_deadline = None
                self._phase_deadline = None
                self._state.pop("phase_deadline_monotonic", None)
                if (
                    self._state.get("state") not in _cs().ACTIVE
                    and self._state.get("state") != "ready"
                ):
                    self._state["retry_allowed"] = True

    def _target_directory(self, settings: _cs().Settings) -> Path:
        if self._directory_override:
            return self._directory_override
        local = os.environ.get("LOCALAPPDATA")
        if not local:
            raise ValueError("LOCALAPPDATA is required for startup coordination")
        target = f"{_cs().windows_session()}\0{os.path.normcase(str(settings.executable))}\0{os.path.normcase(str(settings.psf))}"
        return (
            Path(local)
            / "MCP_CREO_MechDog/startup"
            / hashlib.sha256(target.encode()).hexdigest()[:24]
        )

    def _recheck_untrusted_state(
        self, settings: _cs().Settings, error: _cs().StartupStateError
    ) -> None:
        """Only inspect/reconnect; unreadable history cannot authorize a new launch."""
        details = {
            "coordination_error": error.payload,
            "launch_state_known": False,
            "automatic_launch_allowed": False,
            "launch_reserved": True,
        }
        try:
            current = _cs().inventory(settings)
        except (OSError, RuntimeError) as exc:
            self._publish(
                "selection_required",
                f"Existing-session inventory failed ({type(exc).__name__}); preserve startup history and inspect Creo manually",
                shared=False,
                **details,
            )
            return
        if (
            current["uncertain"]
            or any(not p["matches"] for p in current["processes"])
            or (not current["processes"] and not settings.selected)
        ):
            self._publish(
                "selection_required", error.payload["recovery_required"], shared=False, **details
            )
            return
        self._publish(
            "waiting_for_connection",
            "Checking the existing session without replacing unknown startup history",
            shared=False,
            **details,
        )
        deadline = min(
            self._attempt_deadline or float("inf"), _cs().time.monotonic() + settings.timeout
        )
        self._phase_deadline = deadline
        native = None
        try:
            while not self._stop.is_set() and _cs().time.monotonic() < deadline:
                try:
                    native = _cs().bridge.session_status(
                        connect_timeout_seconds=settings.probe_timeout,
                        build_worker=False,
                        deadline=deadline,
                    )
                except _cs().bridge.ToolkitBusy as exc:
                    self._publish(
                        "waiting_for_connection",
                        "Waiting for the occupying Toolkit operation before checking the existing session; unknown startup history is preserved",
                        shared=False,
                        busy=exc.payload,
                        **details,
                    )
                    self._stop.wait(0.25)
                    continue
                if native.get("connection_state") == "probe_timeout":
                    self._publish(
                        "waiting_for_connection",
                        "Existing-session probe timed out; retrying within its connection budget without replacing unknown startup history",
                        shared=False,
                        native=native,
                        **details,
                    )
                    self._stop.wait(0.25)
                    continue
                break
        except _cs().panel_session_guard.PanelSessionLocked as exc:
            self._publish_panel_lock(exc)
            return
        except (RuntimeError, OSError) as exc:
            self._publish(
                "selection_required",
                f"Existing-session probe failed ({type(exc).__name__}); preserve startup history and inspect Creo before retrying",
                shared=False,
                **details,
            )
            return
        if native is None:
            if not self._stop.is_set():
                self._publish(
                    "timeout",
                    "Existing-session recheck exceeded its connection budget; inspect the occupying operation and preserve unknown startup history",
                    shared=False,
                    native=native,
                    **details,
                )
            return
        if native.get("connected"):
            self._publish(
                "ready",
                "Existing Toolkit connection verified; startup history remains untrusted and automatic replacement is disabled",
                shared=False,
                native=native,
                verified_at=_cs().bridge.now(),
                **details,
            )
        else:
            self._publish(
                "selection_required",
                error.payload["recovery_required"],
                shared=False,
                native=native,
                **details,
            )

    def _restore_preboot_history(
        self, settings: _cs().Settings, error: _cs().StartupStateError, deadline: float
    ) -> bool:
        """Reconcile only a dead previous boot's launch history, under its lock."""

        def blocked(reason: str) -> bool:
            error.payload["automatic_recovery"] = {
                "status": "blocked",
                "reason": reason,
                "boot_query_budget_seconds": _cs().BOOT_QUERY_BUDGET_SECONDS,
            }
            return False

        if not settings.auto_start or settings.selected:
            return blocked("Automatic startup is disabled or an explicit session is selected")
        current = _cs().inventory(settings)
        if current["uncertain"] or current["processes"]:
            return blocked(
                "An existing or uncertain session must be verified without replacing history"
            )
        self._publish(
            "checking",
            "Verifying whether unreadable startup history predates this Windows boot",
            shared=False,
            coordination_error=error.payload,
        )
        # This phase shares the original preparation/total budget; no reset.
        recovery_deadline = min(deadline, _cs().time.monotonic() + _cs().PREPARATION_BUDGET)
        self._phase_deadline = recovery_deadline
        boot = _cs().boot_info()
        if boot is None:
            return blocked("OS boot time could not be independently verified")
        evidence = None
        while not self._stop.is_set() and _cs().time.monotonic() < recovery_deadline:
            try:
                with _cs().bridge.toolkit_lock(operation="startup_history_recovery"):
                    current = _cs().inventory(settings)
                    if current["uncertain"] or current["processes"]:
                        return blocked("A session appeared while acquiring the recovery locks")
                    evidence = _cs().archive_preboot_state(self._directory / "state.json", boot)
                    # Archive and replacement are durable before any GUI launch.
                    # Only startup bookkeeping is reset; jobs/models are untouched.
                    self._publish(
                        "checking",
                        "Previous-boot startup history was archived; checking configured Creo startup",
                        launch_reserved=False,
                        launch_attempt=0,
                        launch_state_known=True,
                        automatic_launch_allowed=True,
                        coordination_error=None,
                        startup_recovery=evidence,
                    )
                    return True
            except _cs().bridge.ToolkitBusy as exc:
                self._publish(
                    "waiting_for_channel",
                    "Waiting for the Toolkit owner before reconciling previous-boot startup history",
                    shared=False,
                    busy=exc.payload,
                    coordination_error=error.payload,
                )
                self._stop.wait(0.25)
            except (_cs().StartupStateError, OSError) as exc:
                if evidence is not None:
                    with self._mutex:
                        self._state["startup_recovery"] = {
                            **evidence,
                            "status": "archived_replacement_failed",
                        }
                reason = (
                    str(exc)
                    if isinstance(exc, _cs().StartupStateError)
                    else (f"Backup or durable startup-state write failed ({type(exc).__name__})")
                )
                return blocked(reason)
        return blocked("Startup-history reconciliation exceeded its budget or was stopped")

    def _drive(
        self,
        settings: _cs().Settings,
        retry: bool,
        deadline: float,
        *,
        force_new_session: bool = False,
    ) -> None:
        state_path = self._directory / "state.json"
        previous = _cs().read_startup_state(state_path, _cs().bridge.read_json)
        self._publish(
            "checking",
            "Inspecting existing Creo processes",
            auto_start_enabled=settings.auto_start,
            selected_session_configured=settings.selected,
            launch_reserved=previous.get("launch_reserved", False),
            launch_attempt=previous.get("launch_attempt", 0),
            coordination_error=None,
            launch_state_known=True,
            automatic_launch_allowed=settings.auto_start,
        )
        initial = _cs().inventory(settings)
        if initial["uncertain"] or any(not p["matches"] for p in initial["processes"]):
            self._publish(
                "selection_required",
                "Creo process identity is uncertain or belongs to another installation; select/close it manually before retrying",
            )
            return
        if not settings.auto_start and not initial["processes"] and not settings.selected:
            self._publish(
                "disabled", "Automatic startup is disabled; open Creo manually and request retry"
            )
            return
        self._publish(
            "waiting_for_channel",
            "Waiting for the single Toolkit channel before native preparation",
            auto_start_enabled=settings.auto_start,
        )
        # Existing build_native has its own bounded subprocess timeouts. This
        # preparation is background work; no MCP handshake is held up by it.
        preparation_deadline = min(
            deadline,
            self._phase_deadline
            if self._phase_deadline is not None
            else _cs().time.monotonic() + _cs().PREPARATION_BUDGET,
        )
        self._phase_deadline = preparation_deadline
        while not self._stop.is_set():
            if _cs().time.monotonic() >= preparation_deadline:
                self._publish(
                    "timeout",
                    "Native preparation budget expired; inspect the occupying operation/build logs before retrying",
                )
                return
            try:
                with _cs().bridge.toolkit_lock(operation="startup_build"):
                    self._publish(
                        "building_worker",
                        "Building/verifying the native worker",
                        preparation_budget_seconds=_cs().PREPARATION_BUDGET,
                    )
                    _cs().bridge.build_native()
                break
            except _cs().bridge.ToolkitBusy as exc:
                self._publish(
                    "waiting_for_channel",
                    "Toolkit is busy with an existing task; waiting without launching Creo",
                    busy=exc.payload,
                )
                if _cs().time.monotonic() >= preparation_deadline:
                    self._publish(
                        "timeout",
                        "Native preparation stayed busy; finish the existing task and retry",
                    )
                    return
                self._stop.wait(0.5)
        if self._stop.is_set():
            return
        if _cs().time.monotonic() >= preparation_deadline:
            self._publish(
                "timeout",
                "Native preparation exceeded its budget; the build returned, but no connection was verified. Inspect build logs and retry.",
            )
            return
        total_deadline = deadline
        # Connection gets its configured share, never a fresh total retry budget.
        deadline = min(total_deadline, _cs().time.monotonic() + settings.timeout)
        self._phase_deadline = deadline
        launched = False
        process = None
        # G (FEAT-072/141/001): identity of the Creo this call just launched, so a
        # follow-up -36 can name the session to prefer instead of only listing
        # processes the caller cannot tell apart. ``pre_launch_pids`` is the
        # inventory taken just before the launch; a process outside it that
        # appears afterwards is the fresh session.
        launched_process: dict | None = None
        pre_launch_pids: set | None = None
        attempt = previous.get("launch_attempt", 0)
        # BUG-139: surface the connection phase as soon as native build returns so
        # observers no longer see a stale "building_worker" during the connect loop.
        self._publish(
            "connecting",
            "Native worker built; probing the Toolkit channel for an existing session",
            launch_reserved=previous.get("launch_reserved", False),
            launch_attempt=attempt,
        )
        last_native = None
        last_observed = {}
        verified_native = None
        probe_attempts = 0
        consecutive_lookup_failures = 0
        last_lookup_failure = None
        while not self._stop.is_set() and _cs().time.monotonic() < deadline:
            current = _cs().inventory(settings)
            if current["uncertain"] or any(not p["matches"] for p in current["processes"]):
                self._publish(
                    "selection_required", "Cannot safely identify the existing Creo startup target"
                )
                return
            try:
                if not current["processes"] and not settings.selected and not launched:
                    # A cold Toolkit probe can create nmsd inside the MCP host's
                    # cleanup Job. Let the desktop launcher start Creo and its
                    # name service first; only a later real probe can mark ready.
                    native = {
                        "connected": False,
                        "connection_state": "no_session",
                        "basis": "no Creo process in this Windows session; Toolkit not yet probed",
                    }
                else:
                    self._publish(
                        "waiting_for_connection",
                        "Probing the single Toolkit channel for an existing session",
                        launch_attempt=attempt,
                        probe="session_status",
                        native=last_native or {},
                        creo_process_snapshot=last_observed,
                        probe_attempts=probe_attempts,
                        diagnosis="session_not_ready"
                        if _cs()._session_not_found(last_native)
                        else None,
                    )
                    native = _cs().bridge.session_status(
                        connect_timeout_seconds=settings.probe_timeout,
                        build_worker=False,
                        deadline=deadline,
                    )
                    probe_attempts += 1
            except _cs().bridge.ToolkitBusy as exc:
                self._publish(
                    "waiting_for_connection",
                    "The single Toolkit channel is busy; this startup probe waits "
                    "without queueing a second channel or launching another Creo",
                    busy=exc.payload,
                    launch_attempt=attempt,
                    native=last_native or {},
                    creo_process_snapshot=last_observed,
                    probe_attempts=probe_attempts,
                    diagnosis="session_not_ready"
                    if _cs()._session_not_found(last_native)
                    else None,
                )
                self._stop.wait(max(0.0, min(0.5, deadline - _cs().time.monotonic())))
                continue
            except _cs().panel_session_guard.PanelSessionLocked:
                raise
            except RuntimeError:
                self._publish(
                    "waiting_for_connection",
                    "Native worker is busy or unavailable; startup will not be duplicated",
                    launch_attempt=attempt,
                    native=last_native or {},
                    creo_process_snapshot=last_observed,
                    probe_attempts=probe_attempts,
                    diagnosis="session_not_ready"
                    if _cs()._session_not_found(last_native)
                    else None,
                )
                self._stop.wait(max(0.0, min(0.5, deadline - _cs().time.monotonic())))
                continue
            last_native = native
            if _cs()._session_not_found(native):
                consecutive_lookup_failures += 1
                last_lookup_failure = native
            elif native.get("connection_state") != "probe_timeout":
                consecutive_lookup_failures = 0
                last_lookup_failure = None
            if native.get("connected"):
                # Land the success after the loop so a probe that succeeds right
                # before the connect deadline still publishes ready (BUG-139).
                verified_native = native
                break
            if native.get("connection_state") == "probe_timeout" and not (
                force_new_session and not launched and not settings.selected
            ):
                self._publish(
                    "waiting_for_connection",
                    "Toolkit connection probe timed out; retrying within the connection budget without launching another Creo",
                    native=native,
                    launch_attempt=attempt,
                    probe_attempts=probe_attempts,
                )
                if _cs().time.monotonic() >= deadline:
                    break
                self._stop.wait(max(0.0, min(0.5, deadline - _cs().time.monotonic())))
                continue
            if native.get("connection_state") == "worker_unavailable":
                self._publish("timeout", native["message"], native=native)
                return
            if native.get("connection_state") == "ambiguous":
                # FEAT-001 (0.19.3 feedback): the old text sent callers to edit
                # config.json, but no tool could enumerate the session ids and a
                # running service never re-read them on its own. Say what
                # actually recovers, in the order that works without a restart.
                # FEAT-072 adds the two steps that no longer need one: the
                # candidate list in this response and an explicit selection.
                # G (FEAT-141/001): after force_new_session this call knows which
                # processes existed before its own launch; a process outside that
                # set is the fresh session, and the two recovery steps (select the
                # new session / close the preserved old ones) are named explicitly
                # so they cannot contradict each other.
                if launched_process is None and launched and pre_launch_pids is not None:
                    try:
                        after = _cs().inventory(settings)
                    except (OSError, RuntimeError):
                        after = None
                    fresh = [
                        p
                        for p in (after or {}).get("processes") or []
                        if isinstance(p, dict) and p.get("pid") not in pre_launch_pids
                    ]
                    if fresh:
                        # BUG-325: On Windows a single Creo launch spawns both
                        # parametric.exe and xtop.exe (2 processes), so requiring
                        # len(fresh) == 1 dropped launched_process to None. Prefer
                        # the xtop process when present and list all fresh PIDs.
                        fresh_sorted = sorted(
                            fresh,
                            key=lambda p: (
                                0 if "xtop" in str(p.get("name", "")).lower() else 1,
                                int(p.get("pid") or 0),
                            ),
                        )
                        primary = fresh_sorted[0]
                        launched_process = {
                            "pid": primary.get("pid"),
                            "created_filetime": primary.get("created"),
                            "fresh_pids": [p.get("pid") for p in fresh_sorted],
                            "preexisting_pids": sorted(pre_launch_pids),
                            "source": "process_appeared_during_force_new_session_launch",
                        }
                fresh_note = ""
                if launched_process is not None:
                    fresh_note = (
                        f" This call just launched a fresh Creo session (pid="
                        f"{launched_process.get('pid')}); the preserved older "
                        "process(es) are what makes Toolkit report ambiguity, and none "
                        "of them was closed. Prefer the freshly launched session: it is "
                        "the newest entry of session_candidates. Read its session id in "
                        "Creo (Session Info) and select it with "
                        "creo_startup_status(retry=true, session_id=...), or close every "
                        "older Creo process listed in session_candidates and call "
                        "creo_startup_status(retry=true) again. Those two steps recover "
                        "the same state; do not combine them with a config.json edit."
                    )
                self._publish(
                    "selection_required",
                    "Multiple Creo sessions match and this service cannot tell them apart "
                    "(toolkit_code=-36). Fastest recovery: close every Creo instance but the one "
                    "you want (listed in session_candidates) and call "
                    "creo_startup_status(retry=true). Alternatively, if you know the session id "
                    "(Creo Session Info), select it with "
                    "creo_startup_status(retry=true, session_id=...); that applies to the "
                    "running service and needs no restart. A session id cannot be derived from a "
                    "Windows PID, so this service cannot choose a session programmatically. "
                    "Or set creo_session_id in config.json and restart the MCP service: editing "
                    "config.json alone does not change the running service. An unknown id is "
                    "never replaced by another session and no Creo is closed" + fresh_note,
                    native=native,
                    launched_process=launched_process,
                )
                return
            if settings.selected:
                self._publish(
                    "selection_required",
                    "The selected Creo session is unavailable or did not match "
                    f"(source: {_cs().session_choice.describe(_cs().bridge.config())['source']}); no "
                    "replacement session was launched and no other session was connected",
                    native=native,
                )
                return
            # Re-snapshot after the probe: another startup could have appeared
            # while Toolkit was checking the name server.
            current = _cs().inventory(settings)
            if current["uncertain"] or any(not p["matches"] for p in current["processes"]):
                self._publish(
                    "selection_required",
                    "Creo process identity changed during connection detection",
                )
                return
            # BUG-170 / BUG-244: allow an explicit force_new_session=true launch even
            # when an existing Creo process is running but unreachable (-4 / no_session
            # / not_found_or_unreadable) or hung (probe_timeout / connection_failed
            # such as -38 PRO_TK_COMM_ERROR). Existing Creo processes are preserved
            # and never closed automatically.
            allow_forced_launch = (
                force_new_session
                and bool(current["processes"])
                and native.get("connection_state")
                in ("no_session", "not_found_or_unreadable", "probe_timeout", "connection_failed")
            )
            if _cs().time.monotonic() >= deadline:
                break
            if (not current["processes"] or allow_forced_launch) and not launched:
                if not settings.auto_start:
                    self._publish(
                        "disabled",
                        "Automatic startup is disabled; open Creo manually and retry",
                        native=native,
                    )
                    return
                with self._mutex:
                    retry_authorized = (retry and self._retry_for_attempt is None) or (
                        self._retry_requested
                        and self._retry_for_attempt is not None
                        and self._retry_for_attempt >= attempt
                    )
                if previous.get("launch_reserved") and not retry_authorized:
                    self._publish(
                        "timeout",
                        "A previous startup attempt has no confirmed outcome; explicit retry is required after checking Creo",
                        native=native,
                        launch_reserved=True,
                        launch_attempt=attempt,
                    )
                    return
                if not allow_forced_launch and native.get("connection_state") not in (
                    "no_session",
                    "not_found_or_unreadable",
                ):
                    detail = native.get("toolkit_hint") or "inspect the native code before retrying"
                    self._publish(
                        "launch_failed",
                        f"Toolkit connection failed for a reason other than an absent session: {detail}",
                        native=native,
                    )
                    return
                if not settings.executable.is_file() or not settings.psf.is_file():
                    self._publish(
                        "configuration_error",
                        "Configured Creo executable or startup PSF is missing",
                    )
                    return
                attempt += 1
                # Persist the reservation BEFORE creating a process. If this
                # leader dies in that gap, a successor cannot blindly relaunch.
                self._publish(
                    "starting",
                    (
                        "Launching a fresh Creo session alongside unreachable existing Creo "
                        "process(es) per explicit force_new_session=true (existing processes "
                        "preserved). If the next probe instead reports selection_required "
                        "(toolkit_code=-36), the preserved old process(es) are still "
                        "registered and this service cannot tell the sessions apart: select "
                        "the freshly launched session (it is the newest session_candidates "
                        "entry; read its id in Creo Session Info and pass session_id=...) or "
                        "close the older processes listed there and retry. Neither step "
                        "closes Creo automatically."
                        if allow_forced_launch
                        else "Launching configured Creo with its PSF"
                    ),
                    launch_reserved=True,
                    launch_attempt=attempt,
                    forced_new_session=allow_forced_launch,
                )
                directory = _cs().bridge.ROOT / "build/creo_session"
                directory.mkdir(parents=True, exist_ok=True)
                pre_launch_pids = {
                    p.get("pid") for p in (current.get("processes") or []) if isinstance(p, dict)
                }
                try:
                    process = _cs().launch_creo(settings, directory)
                except (OSError, RuntimeError) as exc:
                    reason = (
                        str(exc)
                        if isinstance(exc, RuntimeError)
                        else f"Windows launch error {getattr(exc, 'winerror', None)}; check executable/PSF and desktop permissions"
                    )
                    self._publish(
                        "launch_failed",
                        f"Creo launch failed: {reason}",
                        launch_reserved=True,
                        launch_attempt=attempt,
                    )
                    return
                launched = True
                # BUG-247: when a fresh Creo process is launched mid-loop (after
                # probing an existing or exiting session consumed most of
                # settings.timeout), grant the newly launched process a
                # post-launch connection budget up to settings.timeout while
                # still honouring total_deadline.
                deadline = min(
                    total_deadline, max(deadline, _cs().time.monotonic() + settings.timeout)
                )
                self._phase_deadline = deadline
            if process is not None and process.poll() not in (None, 0) and not current["processes"]:
                self._publish(
                    "launch_failed",
                    f"Creo launcher exited {process.returncode}; inspect startup.log and any startup dialog",
                    launch_reserved=True,
                    launch_attempt=attempt,
                )
                return
            observed = _cs().process_snapshot(settings, current)
            last_observed = observed
            waiting_for_registration = bool(current["processes"]) and _cs()._session_not_found(
                native
            )
            self._publish(
                "waiting_for_connection",
                (
                    "Toolkit could not find or read the Creo session yet; rechecking within the startup budget. "
                    if waiting_for_registration
                    else "Toolkit has not confirmed readiness. "
                    + _cs().connection_guidance(observed)
                ),
                native=native,
                creo_process_snapshot=observed,
                launch_reserved=launched or previous.get("launch_reserved", False),
                launch_attempt=attempt,
                probe_attempts=probe_attempts,
                diagnosis="session_not_ready" if waiting_for_registration else None,
            )
            self._stop.wait(max(0.0, min(0.5, deadline - _cs().time.monotonic())))
        # A probe that returned connected right before the deadline still wins:
        # the success decision lives outside the loop (BUG-139).
        if verified_native is not None:
            self._last_connected_monotonic = _cs().time.monotonic()
            self._publish(
                "ready",
                "Toolkit connection verified; modeling is available",
                native=verified_native,
                verified_at=_cs().bridge.now(),
                launched_by_coordinator=launched,
                launch_reserved=False,
                launch_attempt=attempt,
                probe_attempts=probe_attempts,
            )
            return
        if not self._stop.is_set():
            toolkit_code = (last_native or {}).get("toolkit_code")
            final_snapshot = _cs().process_snapshot(settings)
            stale = (
                _cs()._stale_session_diagnosis(last_lookup_failure, final_snapshot)
                if consecutive_lookup_failures >= 2 and not launched
                else None
            )
            if stale is not None:
                self._publish(
                    "timeout",
                    "Existing Creo process is unreachable from this worker "
                    "after repeated probes (PRO_TK_E_NOT_FOUND). "
                    "Close the existing Creo window(s) and call "
                    "creo_startup_status(retry=true), or pass "
                    "creo_startup_status(retry=true, force_new_session=true) to launch a fresh "
                    "session. Existing Creo processes were preserved",
                    native=last_native,
                    creo_process_snapshot=final_snapshot,
                    stale_session_detected=True,
                    diagnosis=stale["diagnosis"],
                    next_steps=stale["next_steps"],
                    launch_reserved=launched or previous.get("launch_reserved", False),
                    launch_attempt=attempt,
                    probe_attempts=probe_attempts,
                    last_lookup_failure=last_lookup_failure,
                )
            else:
                self._publish(
                    "timeout",
                    "Toolkit did not become ready within the startup budget; "
                    f"last toolkit_code={toolkit_code!r}, connect_timeout_seconds={settings.probe_timeout}. "
                    "Inspect Creo dialogs/environment, then request retry. Existing Creo processes were preserved",
                    native=last_native,
                    creo_process_snapshot=final_snapshot,
                    launch_reserved=launched or previous.get("launch_reserved", False),
                    launch_attempt=attempt,
                    probe_attempts=probe_attempts,
                )
