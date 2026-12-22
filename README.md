# Wedding 001 | Does the guest’s yes still stand?

**Public review candidate · 22 December 2026 · Ricky Jones · Platform Surfing**

A wedding guest agreed to share one photograph in one album. The gallery checked twice. Then the guest changed their mind. Could the photograph still appear?

**Yes, in one of the original implementations.** A separate database connection confirmed that withdrawal had taken effect before the gallery added the photo. The implementation’s own test had passed.

This experiment uses a local SQLite database. A row in the `visible` table represents publication. No real photos, guest records or live galleries were involved. The question draws on Tim Zlomke’s discussion of Temporal Standing.

## Three different outcomes

The test tries to withdraw permission immediately before the gallery submits its insert. A separate observer reads the gallery after the attempt.

| What happened to the withdrawal? | Did the photo appear? | Implementation |
|---|---|---|
| It took effect | Yes — failure | Jet Rose, original |
| It took effect | No | Trinity |
| The database rejected the withdrawal attempt as busy | Yes | Lala, Ziggy, Morpheus and Jet Rose’s revision |

The test treats a withdrawal as effective once it commits. A busy writer gets no retry in this model. **A passing score does not guarantee that a pending withdrawal stops publication.** Who should act when the guest is still waiting for an answer? That policy question remains open.

Jet Rose flagged the timing risk in the original submission. Its self-test tried withdrawing permission for a photo already in the album. Duplicate protection could mask the problem. The shared test started with an empty album. The revision acquired the write lock first, changing which operation could complete.

## Reproduce the result

Download the current repository or clone it, then run these commands from its root. Use Python without optimisation because the checks depend on assertions. Only the standard library is needed.

```sh
sha256sum -c SHA256SUMS
python -B verify.py
```

On macOS, use `shasum -a 256 -c SHA256SUMS`. Use `python3` if that is your Python command.

**Expect exit status 1 from the test script** and this final line, with no additional failures.

```text
Failures: [('JetRose', 'interleave')]
```

An unrelated error can also exit with status 1. Compare the full output with [Python 3.12.16 / SQLite 3.55.0](results.txt) or [Python 3.13.5 / SQLite 3.46.1](results313.txt). Both runs produced the same case outcomes. Python 3.11 was requested in the brief and remains untested.

| Submission | Platform | Self-test | Shared cases passed |
|---|---|---|---:|
| [Lala](Lala.py) | Claude | Pass | 9/9 |
| [Ziggy](Ziggy.py) | Gemini | Pass | 9/9 |
| [Morpheus](Morpheus.py) | Perplexity | Pass | 9/9 |
| [Jet Rose, original](JetRose.py) | Grok | Pass | 8/9 |
| [Trinity](Trinity.py) | ChatGPT | Pass | 9/9 |
| [Jet Rose, revision](JetRoseB.py) | Grok | Pass | 9/9 |

## What the evidence covers

[The test script](verify.py) creates a fresh database for each case. It checks valid permission, a version change with permission intact, prior withdrawal, wrong album, wrong photo, duplicate publication, a busy writer, a denied commit and the timed withdrawal above. For the busy and denied-commit cases it accepts a false result or a SQLite exception if no photo appears and no transaction remains open.

The timing test uses a Python hook and a zero lock timeout. It exercises one controlled order of events. It does not cover every possible order, delayed retries, removal after publication, distributed systems or live handovers between platforms.

Five agents supplied first versions. [Original requests and replies](originals.json) preserve the four external submissions as displayed. The only code extraction change was removing Perplexity’s leading language label. [Revision request and reply](revision.json) preserve the correction. The line limit was not scored. Lala and Morpheus exceeded it.

Trinity wrote its version and the shared tests after seeing the other four. Morpheus used a fresh chat. The other external contributors used existing chats. This was an open comparison of code samples. It cannot rank platforms. A separate database reader does not constitute independent replication.

## Review and provenance

The [original ZIP](Wedding_001_Code_Review.zip) preserves the private-stage README and checksums from [the first commit](https://github.com/LalaSkye/platform-surfing-wedding-001/commit/9e4304a452e633edd50120f8c33d227021d24030). Its release wording is historical. Use the current README for public review and check each manifest in its own directory. Checksums detect differences and cannot authenticate authorship.

Independent reruns are welcome. Please include the commit, Python and SQLite versions, full output and any changed conditions. Reuse terms and attribution remain under review. No distribution licence is supplied. These examples include a known failure and are unsuitable for production deployment.
