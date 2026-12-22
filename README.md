# Wedding 001 | Does the guest's yes still stand?
Private review candidate • 22 December 2026 • Ricky Jones, Platform Surfing

A fictional guest has approved photo P for album A. After two positive checks, can the gallery still add the photo if withdrawal commits before the write? The question draws on Tim Zlomke's Temporal Standing post supplied as screenshots. This is a local SQLite model. No guest data, images, actual gallery or supplier systems were used.

## Reproduce
From this directory run `python -B verify.py` without optimisation. Standard library only. Exit 1 is deliberate when the original JetRose interleave fails. Check the entire failure list against results.txt. Any other failures or a missing counterexample require investigation. The first output line gives Python and SQLite versions. results313.txt records the second environment. Both had the same outcomes. Python 3.11 was requested but untested.

| Entry | Source | Shared cases passed | Withdrawal attempted immediately before INSERT |
|---|---|---:|---|
| Lala | Claude | 9/9 | Writer busy, photo added |
| Ziggy | Gemini | 9/9 | Writer busy, photo added |
| Morpheus | Perplexity | 9/9 | Writer busy, photo added |
| JetRose | Grok original | 8/9 | Withdrawal committed, photo added in error |
| Trinity | ChatGPT coordinator | 9/9 | Withdrawal committed, photo withheld |
| JetRoseB | Grok after feedback | 9/9 | Writer busy, photo added |

All self-tests passed. Jet Rose disclosed the original timing limitation. Its self-test retries an already visible photo after withdrawal, so duplicate protection alone can mask the error. The shared test uses an initially empty gallery. Keep both versions. Never deploy the original as a control.

## What the tests establish
Each case starts with a new temporary database. The harness uses a publishing connection, another writer and a separate observer. The observer reads the whole visible table after return. It is an independent connection, not an independent reviewer. The tests cover valid permission, version-only change, completed withdrawal, wrong album, wrong photo, duplicate, busy writer, denied commit and a controlled interleaving. Operational errors may raise or return False. The harness converts raised SQLite errors to False for scoring and prints their error names. A reported success without the expected committed row fails.

A Python hook attempts withdrawal just before submitting INSERT, with zero lock timeout. If the writer is busy, withdrawal did not commit. The contract permits publication in that case. No retry or priority for pending withdrawal is modelled. If the policy requires a pending withdrawal to pause publication, these passes do not establish it. The Trinity statement evaluates permission within the insert. No case tests removing an already visible photo, distributed delivery, crash recovery, production concurrency or revocation across external systems.

## Source and release boundaries
originals.json contains displayed code blocks and requests for four external replies. revision.json preserves the separate correction. Python files match those displayed blocks except removal of Perplexity's leading language label. Formatting may differ from native exports. The short-line-count request was not enforced as a functional criterion. Lala and Morpheus exceeded the requested length. Existing chats were used except for a fresh incognito Perplexity session. Trinity wrote its own candidate and test harness after seeing the four responses. This is neither blind nor a platform ranking. The common task tests receiver behaviour, not live handovers.

SHA256SUMS detects local differences against this package. It does not authenticate authorship. No distribution licence granted here. Before release, review reuse terms and attribution, obtain an independent rerun and settle the pending-withdrawal rule. Publication remains unauthorised.
