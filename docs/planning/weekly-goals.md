# Weekly Goal Tracking

Bachelor thesis planning: Sept 1, 2026 – Dec 31, 2026 (17 weeks).
Fill in each week's goal one week at a time, then check off daily progress.

## REVISED SCHEDULE (from Oct 28, 2026)

Superseded by scope change: Prof. Albrecht added suspicious review detection as a
new required component (RQ4), and M5 (complete draft incl. results +
dashboard) is due around Nov 23-27. The daily-task weeks below (originally
through Dec 31) are out of date from this point forward — the GitHub project
board's Status field now uses these date-based buckets instead. Weeks 1-2
and the early part of Weeks 6-7 (sentiment model selection through
validation, Oct 6-9) are complete; the rest of the original plan is
replaced by this:

- **Week of Oct 28 — Step 1: Finish sentiment validation**
  - Ground-truth sample (200 reviews, stratified, blind labeling)
  - Compare RoBERTa vs nlptown vs human labels (accuracy, F1, confusion matrices)
  - Rating vs text sentiment mismatch, full dataset (feeds RQ3)
  - 512-token truncation share, documented as a limitation
  - Sentiment distribution plots + code cleanup (carried over from the old Oct 13-15 tasks)
- **Week of Nov 2 — Step 2: Topic modeling**
  - LDA vs NMF vs BERTopic, coherence-based k selection, topic naming, topic×sentiment join
  - Decision recorded in `docs/decisions/topic_model.md`
- **Week of Nov 9 — Step 3: Suspicious review detection (NEW, RQ4)**
  - Behavioral + linguistic features, Isolation Forest (unsupervised), near-duplicate detection
  - Manual validation sample, precision check, KPI impact (with/without flagged reviews)
  - Decision recorded in `docs/decisions/suspicious_review_detection.md`
- **Week of Nov 16 — Steps 4-5: Data model + Power BI dashboard**
  - Star schema export (fact + dimension tables), dashboard page planning
- **Week of Nov 23 — Chapter 4 + M5 submission**

Research questions as of this revision:
- RQ1: Which NLP techniques are suitable for extracting sentiment and thematic patterns from short customer reviews?
- RQ2: How can the extracted NLP results be modeled and visualized within a BI dashboard to support marketing and product-related decision-making?
- RQ3: To what extent does integrating textual customer sentiment enhance the interpretability of traditional business KPIs?
- RQ4 (NEW): To what extent can unsupervised anomaly detection identify potentially fake reviews, and how does excluding them affect sentiment-based KPIs?

---

## Original daily-task plan (Sept 1 - Oct 9, completed portion; rest superseded above)

## Week 1 (Sept 1 - 6, 2026)

**Weekly goal:** Dataset downloaded, filtered to hair-care products, and explored

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 2 (Sept 8 - 13, 2026)

**Weekly goal:** Preprocessing pipeline built and tested

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 3 (Sept 15 - 21, 2026)

**Weekly goal:** Background/Related Work section drafted

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 4 (Sept 22 - 28, 2026)

**Weekly goal:** Background/Related Work section drafted

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 5 (Sept 29 - Oct 5, 2026)

**Weekly goal:** Introduction drafted, full outline finalized — M4 sent to supervisor

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 6 (Oct 6 - 12, 2026)

**Weekly goal:** Sentiment analysis implemented and evaluated

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 7 (Oct 13 - 19, 2026)

**Weekly goal:** Sentiment analysis implemented and evaluated

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 8 (Oct 20 - 26, 2026)

**Weekly goal:** Topic modeling implemented, dashboard build started

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 9 (Oct 27 - Nov 2, 2026)

**Weekly goal:** Topic modeling implemented, dashboard build started

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 10 (Nov 3 - 9, 2026)

**Weekly goal:** Dashboard finished, Main section results written

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 11 (Nov 10 - 16, 2026)

**Weekly goal:** Discussion written, Main section polished

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 12 (Nov 17 - 23, 2026)

**Weekly goal:** Conclusion written, full draft assembled — M5 sent to supervisor

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 13 (Nov 24 - 30, 2026)

**Weekly goal:** Supervisor feedback integrated

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 14 (Dec 1 - 7, 2026)

**Weekly goal:** Supervisor feedback integrated

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 15 (Dec 8 - 14, 2026)

**Weekly goal:** Citations, figures, formatting pass

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 16 (Dec 15 - 21, 2026)

**Weekly goal:** Proofreading passes 1 and 2

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Week 17 (Dec 22 - 28, 2026)

**Weekly goal:** Final polish, printed copy arranged

- [ ] Mon:
- [ ] Tue:
- [ ] Wed:
- [ ] Thu:
- [ ] Fri:
- [ ] Sat:
- [ ] Sun: Rest

## Dec 29 - 31, 2026

**Weekly goal:** Final digital submission (PDF to Felix + both supervisors) — due Dec 31

- [ ] Tue:
- [ ] Wed:
- [ ] Thu: Final submission sent
