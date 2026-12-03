# Copy3 Host Entry Gateway — executable prototype

This package implements the entry gate for a temporary host workspace. It is
rooted at the single POINT-0/GOLDEN reference and does not create another root.

## Two distinct entry routes

**Public proposal route:** anyone may submit an ordinary proposal PR to the public
Copy3 intake lane. No prior owner admission or Message 1/Message 2 exchange is
required merely to propose an idea. A public PR grants no membership in PL/RAHM,
no private-repository access, no secrets, and no authority to alter canonical
architecture. Palang Yaar performs first-pass triage of every new PR/head SHA.

**Assigned host-work route:** the two-message gateway below applies when a
specific external host is being asked to perform bounded work in its own Copy3
fork. Message 1 declares identity/capabilities only; Message 2 is issued only
after the owner reviews and accepts the exact mission scope. The assigned host
still returns only a Copy3 PR proposal.

## Enforced flow

1. Message 1 is an identity/capability receipt only; work-started must be false.
2. Identity remains DECLARED_NOT_AUTHENTICATED. A chat declaration is never
   upgraded to provider/model authentication.
3. Message 2 is rejected until the Message 1 receipt is accepted by the dispatcher.
4. Message 2 binds one task to the exact public Copy3 repository, snapshot,
   isolated host branch and explicit writable paths.
5. Work is rejected before Message 2 and outside the mission's exact path list.
6. Completion requires a full Git SHA, passing test records and exact read-back.
7. Mission closure is followed by explicit host revocation by an operator other than the host.
8. Recovery is blocked until revocation and requires the same root, snapshot and evidenced commit SHA.
9. The returned receipt includes a SHA-256-linked event chain for tamper detection.

## Run

~~~bash
python -m unittest discover -s workspace/tests -p 'test_*.py' -v
~~~

## Honest security boundary

This is an executable local workflow gate, not a deployed authentication
service, provider attestation, GitHub permission boundary, signed owner approval
or cryptographic proof of GPT-6 identity. The event chain is SHA-256 linked but
unsigned. Actual isolation still depends on GitHub repository/fork permissions
and owner-controlled access. No secrets or private credentials belong here.

The tests simulate a host with a declared provider/model identity and no exposed
session identifier. They do not claim Copy1/Copy2/Core/RAHM negative access was
independently probed. Exit/recovery tests exercise the local state machine only;
they do not revoke a real GitHub token or prove a second independent AI host resumed.


## Exact-SHA CI

The isolated `host-gateway-exact-sha.yml` workflow checks out the PR event head SHA,
asserts `git rev-parse HEAD` equals that SHA, runs the full lifecycle unittest
discovery suite, and uploads a JSON receipt plus test log. A successful workflow
proves the code tests at that commit; it does not prove provider identity, real
credential revocation, or an independent second-host handoff.
