# Cyber Security

Defensive application and infrastructure security: the OWASP Top 10, injection and XSS, authentication, cryptography and signatures, tokens, logging and detection, hardening, cloud and supply chain, threat modeling and incident response.

- **Id:** `cyber-security` · **Archetype:** `role` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 29 nodes (16 lessons, 9 katas, 4 checkpoints), 7,350 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-java`, `dojo-linux`, `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/cyber-security/`](../../content/tracks/cyber-security/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Think like a defender: the CIA triad, risk, ethics, and your first defensive kata | 1 | 1 | none |
| P1 Fundamentals | The OWASP Top 10, injection, XSS, authentication and access control | 4 | 2 | 300 XP |
| P2 Intermediate | Cryptography that holds up: password storage, signatures, certificates and tokens | 3 | 2 | 350 XP |
| P3 Advanced | Detect and harden: security logging, server and web hardening, cloud and supply chain | 4 | 3 | 400 XP |
| P4 Mastery | Threat modeling, incident response and running a security program | 4 | 1 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Security Aware |
| Yellow Belt | 300 | Vulnerability Hunter |
| Green Belt | 800 | AppSec Craftsman |
| Purple Belt | 1500 | Cryptographic Guardian |
| Brown Belt | 2500 | Threat Modeling Architect |
| Black Belt | 5400 | SecOps & CISO Mind |
| Sensei | 6500 | Cyber Security Grandmaster |

## Sidequests

5: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Document access | 3 | `cyber-security:P1` | dojo-python |
| N2 | Secrets scanner | 4 | `cyber-security:P2, python:P1, linux:P1, git:P1` | dojo-linux, dojo-python |
| N3 | Fix a vulnerable web app | 4 | `cyber-security:P3` | dojo-python |
| N3 | Supply chain guard (portfolio) | 4 | `cyber-security:P3` | dojo-python |
| N4 | Incident kit | 5 | `cyber-security:P4` | dojo-python |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D074** Checkpoints 3 and 4 without new phases: a release gate and a post-incident review.
- **D082** The secrets scanner is Cyber Security N2, across two images (Python scanner, bash Git hook).

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
