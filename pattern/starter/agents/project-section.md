<!-- director-project -->
## This project's Director settings

Project-owned: written once at install; updates never replace it. Pattern files take this project's values from the lines below; change a value here, never in a pattern file. Project rules that add to a pattern file go in `.director/LOCAL.md`, under a heading naming that file; list LOCAL.md under "Read before named work". The roster may move to a file such as `.director/ROSTER.md`; name that file here. If the roster moves to a file, keep one line per role's domain here.

- Check command: `python3 .director/startup_check.py`
- Update check: `python3 .director/update_check.py --root .director check --receipt .director/install.json`
- Learning command: `python3 .director/canonical_learning.py`
- Read before your first reply: nothing yet.
- Read before named work (write each as: file, before which work): nothing yet.
- Request store: the bundled store, with the card and manuals named above.
- Role files: `.director/roles/<role>.md`; read its selection and authority part before dispatch, and name the file in the brief.

| Role | Use when | Suggested start | Limits |
|---|---|---|---|
| `general-worker` | Bounded work, including small but slow tasks, that no maintained role covers | strong, high (lighter when the staffing card allows) | Never silently replaces a maintained role |
| `sub-director` (scoped child Director) | Long, multi-round, evaluation-heavy or multi-worker work | strong, high | Owns its own sub-request and workers; the Project Director keeps acceptance |
<!-- /director-project -->
