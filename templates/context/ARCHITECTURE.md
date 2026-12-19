# Architecture

> **Current-state only (< 200 lines).** Update or replace stale lines in place when modules, schemas, or boundaries change. Never append changelogs or temporary bug notes (rationale belongs in `docs/adr/`; bugs and planned work belong in `docs/specs/`).

## Module boundaries

Describe top-level modules, dependency direction, and entry points.

## Data flow

1. Input / source boundary
2. Core domain / business logic
3. Output / persistence boundary

## Storage and external contracts

List active schemas, tables, APIs, and local state paths.

## Runtime constraints and test layout

- Supported runtime versions and key environment requirements.
- Test directories and standard verification entry points.
