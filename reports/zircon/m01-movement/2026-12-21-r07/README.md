# Zircon M01 movement follow-up r07

- Date: 2026-12-21 JST
- Module: M01 only
- Client: ordinary `QaAlpha`, PC default EI retro UI
- Source: `qa/m01-resume-20261220` at the already published M01 client fix baseline
- Result: `BLOCKED` for the newly attempted T-03/T-05 paths

## Scope

This run resumed from the saved healthy disposable snapshot. It used a fresh loopback ServerCore instance, a disposable Users.db, a separate Xvfb display, and ordinary EI UI input. The first four single direction probes all produced real position updates, so window focus and keyboard delivery were working.

The second hexastone route was rebuilt from the new live position and executed one key at a time. It reached the market edge and then stopped at a moving cow and building geometry. Waiting for the object to move produced an attack and health event but did not make the NPC reachable. No stone dialog, charge, cancellation, or map transition was claimed.

A separate T-03 candidate used the previously untested `0 → 02` source region at `(779,698)`. Independent map routing and paced EI input produced real movement around the market. The character repeatedly stopped at the restaurant and meat stall area. No second map change, gate event, or destination map frame occurred, so this remains a precondition block rather than a teleport defect.

The same session also ran a distinct 110 step route from the saved position `(441,400)` to the first Bichon hexastone at `(379,445)`. A real default EI left click produced the stone NPC dialog with five fee choices. Pressing Escape returned to the world with no currency or map change. The first paid transfer already has an independent verified record; the second stone in the border city was not reached in this run.

## Evidence boundary

The complete screenshots, client and server logs, route files, process identity proof, and cleanup proof remain in the local QA artifact directory. No credentials, databases, raw logs, or unreviewed screenshots are included in this report. The report worktree retains this local update only. The previously rejected privacy scan remains a stop condition; this run did not attempt a bypass or a new push.

M01 remains `IN_PROGRESS`; no M02 work was started.
