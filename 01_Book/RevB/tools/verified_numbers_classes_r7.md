# Deviating verified_numbers rows, Parts I, II, III and V (BACKLOG 147)

Lane B, 2026-11-02, Round 7. Read against the chapter sources. "printed" in these rows is the value of the source that the row checks (Revision A, or a published paper for the new Parts II and III), not necessarily what Revision B prints. No row is a Revision B error.

Classes: **record** = the row's id is not cited in the Revision B text (the value is not reprinted; the row records what the source got wrong); **corrected** = cited, deviation over 5 %, Revision B prints the recomputed value or boxes the source value as an erratum; **rounding** = cited, within 5 %, Revision B prints the recomputed value to its own precision or the source's loose wording. Suggested status: record and corrected → "source value, corrected in RevB" (for Part V the Revision A rows are those whose "where" is a Revision A section 8.x–10.x); rounding → "ok (rounding)".

| Part | Class | Count | Ids |
| --- | --- | --- | --- |
| I | record | 12 | I-T2.2-0.2x, I-2.30b, I-2.44, I-2.45, I-T2.7-mineral, I-T2.7-PAOlow, I-T2.7-PAOhigh, I-T2.7-PGlow, I-T2.7-PGhigh, I-3.19, I-3.39a, I-3.39b |
| I | corrected | 4 | I-1.03, I-2.05b, I-2.13b, I-2.43 |
| I | rounding | 6 | I-1.27, I-2.07, I-2.30, I-2.41, I-2.51, I-3.31 |
| II | record | 22 | II-6.11, II-6.15, II-6.18, II-5.10, II-5.11, II-5.14, II-5.15, II-5.41, II-7.21, II-7.22, II-7.23, II-7.24, II-7.25, II-7.26, II-7.40, II-7.5-duplex-peened 1%, II-7.60, II-4.12, II-4.22, II-4.23, II-4.41, II-4.45 |
| II | rounding | 1 | II-5.94 |
| III | corrected | 2 | III-9.39, III-10.06 |
| III | rounding | 3 | III-9.38, III-10.05, III-10.10 |
| V | record | 31 | V-15.71, V-15.72, V-16.07, V-16.10, V-16.26, V-16.28, V-16.36, V-16.41, V-16.42, V-16.55, V-16.58, V-16.63, V-16.65, V-16.67, V-16.69, V-16.72, V-16.73, V-17.09, V-17.10, V-17.45, V-17.46, V-17.56, V-17.64, V-17.88, V-17.89, V-15.141, V-16.93, V-16.113, V-16.116, V-16.121, V-17.103 |
| V | corrected | 12 | V-15.05, V-15.74, V-16.46, V-17.20, V-17.21, V-17.40, V-17.60, V-17.61, V-17.62, V-17.63, V-17.65, V-17.68 |
| V | rounding | 24 | V-15.67, V-15.68, V-15.80, V-16.03, V-16.11, V-17.22, V-17.23, V-17.39, V-17.66, V-17.71, V-17.72, V-17.81, V-17.90, V-15.109, V-15.129, V-16.126, V-16.123, V-16.124, V-16.117, V-17.98, V-17.99, V-17.105, V-17.112, V-17.113 |

Part V pattern: rows with "where" matching `^(8|9|10)\.` are Revision A checks (ch15–17 rebuilt from Revision A ch 8–10). Part I keeps Revision A's chapter numbers (1–3), so no "where" pattern separates Revision A rows there; use the id list. Parts II and III have no Revision A source: their deviating rows check published papers (errata boxes) or rounding.

Caveat: a few "record" ids are Revision B's own rows behind `\pend` values (cited by value, not by id): II-4.41, II-4.45 (S03 v0.3.1, 3.3 % and +2.4 %), II-5.41, V-15.141. Their deviations are rounding of the printed value (under 2 %); classify them "ok (rounding)". verified_numbers.csv predates the Round 6 rows (II-4.40–4.50, II-5.90–5.94, IV-11.95–11.102, IV-14.120–127, V-15.128–143, V-17.140–141); rerun after this round.
