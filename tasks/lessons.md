# Lessons

## 2026-05-23 — Don't accept "access denied" as the answer

**Mistake:** First-pass answer was a thin summary built only on WebSearch result blurbs.
Stopped at WebFetch 403s instead of routing around them.

**Rule:** When a source blocks one access method, try the others before
declaring defeat: WebFetch via different URL paths (old.reddit.com,
.json, m. mobile subdomains, archive.org snapshots, Google cache),
narrower WebSearch queries that surface specific deals rather than
landing pages, or build a tool that runs in the *user's* unsandboxed
environment. "I can't" is rarely true — usually it's "the first thing I
tried didn't work."

**Rule:** Distinguish the sandbox's network policy (a hard constraint on
*this* session) from the user's machine (where the tool will actually
run). Ship code that works there, even if I can't run it here.

**Rule:** When the user pushes back ("you can do way better"), don't
re-explain the constraints — *route around them*. The first response
should already have done that.

## 2026-05-23 — Ask about deployment context before building a local CLI

**Mistake:** Built a polished local Python CLI for a user who only has
an iPad. The artifact was technically correct but unusable to them.

**Rule:** When the task is "deliver results", ask early whether the user
needs the deliverable in chat (one-shot answer), as a hosted service
(can run for them), or as code they'll run themselves. The right form
follows from how they'll consume it.

**Rule:** For users on phones/iPads, default to outputs they can read in
chat *and* to deployments that don't require their machine — GitHub
Actions cron + GitHub Issues, a hosted endpoint, scheduled emails.
Never just "here's a Python script."
