# Review plan

The signed report binds this plan to commit `4e6cf6fa2fa763ac8cd38db9e22a51a7630728a2`.
Static candidates require owner review. No repository is certified by this run.

1. Confirm the authorized commit, data retention, exclusions and unscanned runtime configuration.
2. Review these assignments against the numbered candidates in `report.json`.
   - **Identity** (1 candidate, starting at #1). Inventory signers and verifiers. Test ML-DSA interoperability, size limits and staged dual verification.
3. Review `impact.json` for affected callers and missing language coverage. Add compatibility tests.
4. Pilot one reversible change on a branch. Exercise existing formats, rejection cases and rollback.
5. Compare inventories and deployment evidence. A human owner approves exceptions and any rollout.
