# TODO

Parking lot for pattern-level ideas. Day-to-day work and the front-burner
checklist live in INDEX.md - this file is only for cross-cutting notes.

## Mirror-drift guard for vendored + curated content (2026-12-03)

Pattern source: MausBot keeps a mirror file (SOUL.md) of stored state,
hashes what it writes, and detects out-of-band edits instead of silently
overwriting them. Two surfaces here already mirror other state with no
drift check:

- `jev/` is vendored at pinned upstream commits (jevgrep `9971e04`,
  hermes-jev-skills `8316358` - see jev/README.md). Before any re-vendor
  or refresh, diff the vendored tree against the pinned state so local
  edits are adopted deliberately, never clobbered by a blind copy.
- `INDEX.md`'s "Content map" mirrors the repo's structure. After any
  reorganisation its sections and paths can go stale with no error. A
  small verify script comparing INDEX.md's listed paths against the
  filesystem would catch it - ChurchAfrica already runs this class of
  check (`scripts/ci/check-env-registry.mjs`).
