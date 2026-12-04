---
name: 'krova-python SDK layout and gotchas'
description: 'How the hand-written layer binds to the generated client, and traps hit while adding P0 to P5'
metadata:
  type: project
  modified: 2026-12-04
---

Hand-written modules in krova/ (cubes, domains, tcp_mappings, snapshots, backups, imports, webhooks, catalog) call generated request builders through krova/_http.py Transport.call, which owns the status check. parity.json (repo root) binds openapi.json to the Python methods and kwargs and tests/test_parity.py enforces it, so a new spec field needs a manifest entry. The spec marks Domain.proxyProtocol and wildcardCertState as nullable enums, but the generated model cannot hold null and the API sends it, so krova/domains.py patches the parse and builds bodies as plain JSON (JsonBody). openapi-pending.json lists spec pointers the snapshot may carry ahead of the live API and must be emptied after krova-cloud deploys. In Docker use --user with the host uid and UV_CACHE_DIR under the worktree (.pytest_cache/uv, ignored) so uv can write; a named volume is root-owned and fails.
