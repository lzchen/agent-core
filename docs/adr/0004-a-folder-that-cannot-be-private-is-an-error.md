# ADR-0004: A folder that can't be made private is an error

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

An app's local folder is created readable by the user only. Until now, a failure to set that
permission was ignored: the app carried on with a folder others might read, and said nothing.
That is a guarantee that fails silently, which the working principles rule out.

## Decision

`paths._private` sets the permission only when it is not already right, and lets a failure to
set it stop the app with the system's own error, which names the folder.

## Consequences

- A folder is either private or not used. Version 0.2.0 changes behavior for a project that
  moves to it: on a disk that refuses the permission (some external or network disks, or a folder
  owned by another account) the app now stops where it used to carry on. The fix is to keep the
  folder somewhere that supports permissions.
- A folder that is already private costs one check and no write.
- Where the system has no such permissions and setting them does not fail, nothing changes; that
  case is listed under Known gaps in `ARCHITECTURE.md`.
