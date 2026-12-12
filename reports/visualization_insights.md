# Visualization Insights

## Dataset snapshot

The dashboard uses 54,966 cleaned admission records dated from 2019-05-08
through 2024-05-07. Each record is treated as an admission; the dataset does
not provide a verified unique-patient identifier.

## Observed patterns

- **Admission volume:** The four complete calendar years contain 11,172
  admissions in 2020, 10,816 in 2021, 10,915 in 2022, and 10,936 in 2023.
  The highest observed month is August 2020 (1,003 records). May 2019 and May
  2024 are partial months, so month-to-month comparisons at the boundaries
  are not like-for-like.
- **Patient mix:** The 61–89 age group is largest (20,172 records, 36.70%).
  Recorded gender counts are nearly even: 27,496 male and 27,470 female.
- **Conditions:** Arthritis has the largest condition count (9,218; 16.77%);
  Asthma has the smallest (9,095; 16.55%). Counts are closely distributed.
- **Test results:** 18,437 records are marked Abnormal (33.54%). This is a
  recorded-result share, not a population prevalence or a clinical outcome
  measure.
- **Length of stay:** The overall mean is 15.50 days and the median is 15.
  Mean stay by admission type ranges from 15.40 days (Urgent) to 15.58 days
  (Emergency), a small unadjusted difference.
- **Billing:** The overall mean billed amount is 25,594.63 in unspecified
  source units. Mean billing by condition ranges from 25,205.92 (Cancer) to
  25,859.22 (Obesity). There are 106 missing billing values after cleaning.

## Interpretation limits

These are descriptive summaries, not causal findings. Currency, case mix,
service intensity, payment adjustments, and clinical outcomes are unavailable.
Hospital and doctor labels are highly distinct in this dataset and their
record counts are not performance measures. Differences should not be used to
rank care quality or infer treatment effectiveness.
