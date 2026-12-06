# Second-project validation procedure

Protocol version 0.1. Track the outcome in #51. Begin adoption once the owner records the licensing decision in #3, selects a second project and approves its intended permissions and resources. The integrated controller and supervised adapter must both meet their independent acceptance criteria. Record the exact commit used as the baseline before extraction.

## Extraction inventory

| Candidate | Keep in the shared baseline | Keep with SecondHandScout |
|---|---|---|
| MV3 starter | Minimal side panel, worker lifecycle smoke fixture and manifest asset validation | Amazon and marketplace host patterns, extraction logic, branding and ZIP data |
| Browser services | Optional host access wrapper with grant, denial, reload and delayed-request fixtures. Versioned storage migration with unknown-value and reset cases | Product keys, legacy formats and marketplace state |
| Adapter examples | Offline fixture adapter implementing the shared result contract | Retail site adapters, external endpoints and live credentials |
| Packaging and CI | Explicit runtime allowlist, deterministic ZIP, release input verification, clean-profile loading, read-only CI permissions and documented manual release approval | Store identifier, disclosures, product screenshots and dataset notices |
| Factory coordination | Generic ledger, atomic store, proposal evaluation, resource accounting and review records. Inject repository and workflow evidence policy at integration boundaries | Project issue taxonomy, required job names and baseline findings |
| Learning protocol | Versioned task record, metrics, lesson register and reviewer acceptance checklist | Historical SecondHandScout outcomes and confidential task data |

The portability regression copies the ledger, store, proposal, planning and accounting modules into a temporary directory and runs their tests there. It checks shared Python components for hidden repository dependencies. The MV3 scaffold, helpers and workflow remain extraction candidates.

## Reproduce from a clean checkout

1. The owner chooses the second project and an independent verifier. Record the source and target commits, protocol version, environment, authorized scope, baseline metrics, expected observations and rollback target. Keep the test offline except for approved dependency installation and read-only CI checks.
2. From a clean checkout containing the proposed shared baseline, build the minimal extension with a distinct name and project-owned assets. Verify its manifest, optional permissions, storage migration, packaging determinism, and installation in an isolated Chromium profile. Run the mock adapter and exercise a granted and a denied permission. Seed the isolated profile with synthetic data before migration and keep that same profile for rollback. Record artifact checksums and CI evidence pinned to the tested revision.
3. In a disposable branch, remove a manifest-referenced packaged asset and confirm packaging fails for the expected missing file. Restore the file and repeat. Exercise one worker cancellation or timeout and confirm the claim remains held until the independent verifier observes termination and records the recovery.
4. Execute a comparable scoped task using the existing protocol and a second task of similar complexity using the proposed baseline. Record accepted outcomes, substantive correction count, active rework time, elapsed lead time and escaped defects during the same observation window. Report resource measurements where available and identify unknowns, sample size and confounders.
5. Have the independent verifier reproduce both the pass and deliberate failure from clean checkouts. Post a sanitized summary in #51 with revisions and links cleared for public sharing. Keep full task records and restricted artifacts private. Propose adoption in a reviewed PR with a versioned inventory, recorded license terms and explicit rollback target. Roll back to the prior baseline against the same migrated profile, apply any documented recovery step, and verify that the prior version can read the expected seeded data. Use opt-in updates and keep the second-project scope restricted to approved capabilities.

The procedure and portability test are pre-adoption evidence. Actual second-project execution and reuse evidence require the selected project and the owner decision in #3. No telemetry is required.
