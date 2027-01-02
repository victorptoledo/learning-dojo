# D088 Which certifications get a mock exam

- **Status:** accepted
- **Date:** 2026-12-18
- **Area:** content

## Context

[D085](D085-certification-mock-exams.md) added four Microsoft exams (AI-900, AI-901, AZ-900, DP-900) for one learner. Microsoft retired AI-900 on 2026-06-30 in favour of AI-901, and the dojo's tracks cover AWS, Kubernetes, Git and security, which had no exam. A survey on 2026-12-18 compared current certifications with the 30 tracks.

## Decision

- An exam is added when the certification is entry level, multiple choice, has public domain weights, and overlaps a track of the dojo.
- The catalogue is: AI-901, AZ-900, DP-900 (Microsoft), CLF-C02 and AIF-C01 (AWS), KCNA (Linux Foundation / CNCF), GH-900 (GitHub) and Security+ V8 SY0-801 (CompTIA).
- An exam is removed when its vendor retires the certification. AI-900 is removed.
- `pass_score` is the official pass mark on the 0 to 1000 scale: 700 where the vendor uses 700 of 1000, 750 for KCNA (75%), 813 for Security+ (750 on a 100 to 900 scale). Where the guide gives a weight range, the weight is its midpoint. Where the vendor does not publish a question count, the count is an estimate written in the file's header.
- Questions stay single answer with four options. Multiple-response and performance-based items of the real exams are not reproduced.

## Consequences

- Eight banks with 688 questions. All are drafts until a person reviews them ([D086](D086-reviewed-means-human-reviewed.md)).
- The review of the existing banks on 2026-12-18 fixed wrong answer keys, renamed products (Microsoft Foundry, Microsoft Entra), rewrote the AI-901 Foundry domain, and evened the length of options so the longest one is not a hint.
- 2027-01-02: a check of the 688 questions against the official documentation corrected 48 of them (services closed to new customers, two defensible options, wrong explanations, old product names). The banks are still drafts.
- Study guides change: DP-900 gets a new guide on 2027-01-15. Each file's `source` points at the official page to check.

## Alternatives considered

- Associate and professional certifications (AWS SAA, CKA, AZ-104): their hands-on parts belong in katas, not in a multiple-choice bank.
- Keep AI-900 for people who still hold a voucher: it can no longer be taken, so its practice would mislead.
