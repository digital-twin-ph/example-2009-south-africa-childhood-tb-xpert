# Xpert MTB/RIF in young children, near Cape Town, South Africa, 2009–2012

A Fieldwork worked example, for teaching: a diagnostic accuracy study. Children under four years old, HIV negative,
were admitted with suspected tuberculosis during a TB vaccine trial (MVA85A) near Cape Town from 2009 to 2012. In each
admission, two induced sputum samples and two gastric washings were taken. Each sample had smear microscopy,
mycobacterial culture (MGIT) and the Xpert MTB/RIF assay. Here Xpert on each kind of sample is read against culture,
using the data the study's authors published on Dryad.

| File | What it holds |
| --- | --- |
| `data/xpert-children-admissions.csv` | 1,214 admission episodes, 15 columns: the workbook's sheet, no value changed |
| `data/xpert-children-admissions_dictionary.csv` | Each column described: the codebook's descriptions, and where the file differs from the codebook, with counts |
| `source/Diagnostic accuracy_minimalist dataset_2nd revision.xlsx` | The workbook as Dryad publishes it |
| `source/README_for_Diagnostic accuracy_minimalist dataset_2nd revision.docx` | The authors' codebook |
| `fieldwork-project.json.gz` | The Fieldwork project, three workflows (below) |
| `manual.json` | The steps that build the project from an empty canvas, as the Manual tab shows them |
| `scripts/convert.py` | Writes the CSV and the dictionary from the workbook, changing no value |
| `NOTICE.txt`, `provenance.json` | Where the data come from, their terms, and what was done |

**Terms.** The data are CC0, as Dryad publishes them. `LICENSE` (CC0) covers this repository's own files too.

## What the file says that its codebook does not

These are recorded in the dictionary. No value is changed.

- **The results are words, not the codebook's codes.** The codebook gives 0, 1, .m, .c and .n. The file writes
  "negative for mtb", "mtb positive", "contaminated", "mott", "missing", and for Xpert "no mtb", "mtb present",
  "invalid", "missing".
- **One column is written differently from the other three.** `Xpert_GW_1` holds "-ve" 1,150, ".m" 47, ".i" 13 and
  "+ve" 4. The rules read both spellings.
- **The file has a row per admission, not per child.** The identifier column's header is
  "nonymised study_Identification_Number", its first letter missing. Its 1,214 values are all different, so nothing
  in the file links one child's admissions. The paper counts 1,020 children.
- **Which of `Arm` 0 (601) and 1 (613) is placebo is not stated.**
- **The codebook describes columns the file does not have:** dates of birth, admission and randomisation, and sex.
  The file is the "minimalist" dataset.

## The study's definitions

The paper reads each admission episode, not each sample. The workflows apply its definitions as rules.

- **Tuberculosis by culture (the reference):** positive if any of the four cultures grew *M. tuberculosis*;
  negative only if all four were negative. Otherwise, with a culture missing, contaminated or growing other
  mycobacteria (MOTT), it is not complete.
- **Xpert on one kind of sample:** positive if either of its two samples was positive; negative only if both were
  negative. Otherwise not complete.

An episode not complete on the test or the reference is in neither table: 291 for induced sputum and 293 for gastric
washing.

**Enrolment is declared as children came** in Study design (DA1.1). So
the predictive values are reported with the rest. They hold only where tuberculosis is as common as it was here, about
3 in 100 complete episodes.

## The workflows

**1. What happened to every specimen?** Descriptive statistics of the 12 results over all 1,214 admissions. The dictionary's
descriptions are accepted first, so each result is counted by value. For example, the first induced sputum culture
was contaminated in 45 admissions, grew MOTT in 22 and grew *M. tuberculosis* in 17. The first gastric washing's
Xpert was missing in 47, mostly from a reagent stock-out, as the codebook says.

**2. How well does Xpert find tuberculosis in induced sputum and in gastric washings?** Xpert on two samples of each
kind, against culture of all four:

| Sample | a | b | c | d | Sensitivity, % (95% interval) | Specificity, % (95% interval) | LR+ (95% interval) | LR− (95% interval) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Induced sputum | 8 | 0 | 22 | 893 | 26.7 (12.3 to 45.9) | 100 (100 to 100) | none: no false positives | 0.73 (0.59 to 0.91) |
| Gastric washing | 7 | 5 | 24 | 885 | 22.6 (9.6 to 41.1) | 99.4 (98.7 to 99.8) | 40.19 (13.51 to 119.59) | 0.78 (0.64 to 0.94) |

| Sample | Positive predictive value, % (95% interval) | Negative predictive value, % (95% interval) |
| --- | --- | --- |
| Induced sputum | 100 (63.1 to 100) | 97.6 (96.4 to 98.4) |
| Gastric washing | 58.3 (27.7 to 84.8) | 97.4 (96.1 to 98.2) |

a: Xpert positive, culture positive; b: Xpert positive, culture negative; c: Xpert negative, culture positive;
d: Xpert negative, culture negative.

The counts are the paper's: 8 of 30 and 7 of 31 for sensitivity, 893 of 893 and 885 of 890 for specificity.

**Where the intervals differ from the paper's.** The paper gives Wilson score intervals throughout. Fieldwork gives an
exact (Clopper-Pearson) interval where the denominator is under 300, so the sensitivities read 12.3 to 45.9 and 9.6
to 41.1 here, against the paper's 14.2 to 44.4 and 11.4 to 39.8. Where every observation is in the numerator,
Fieldwork reports 100 to 100; the paper gives 99.6 to 100 for 893 of 893.

**How the figures were checked.** Every count above was counted again in Python from
`data/xpert-children-admissions.csv`, the intervals computed with statsmodels, and the from-scratch test in Fieldwork
checks each one. The Validation Lab checks the intervals and likelihood ratios against scipy and statsmodels
(check 70).

**3. Does gastric washing find more than induced sputum, in the same admissions?** Each admission gave both kinds of
sample, so Two-by-two compares them as pairs, declared "done on the same subjects". An admission positive on one and
negative on the other is what tells the two apart, and McNemar's test reads those pairs:

| Admissions | Pairs | Both positive | Induced sputum only | Gastric washing only | Both negative | McNemar p | Exact p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Culture positive (sensitivity) | 30 | 3 | 5 | 3 | 19 | 0.48 | 0.73 |
| Culture negative (specificity) | 870 | 0 | 0 | 5 | 865 | 0.025 | 0.063 |
| Every admission with both Xpert results | 1,102 | 3 | 5 | 9 | 1,085 | 0.29 | 0.42 |

**Where this differs from the paper.** The paper compares the sensitivities (p = 0.711) and specificities (p = 0.025)
by a two-sample test of proportions: both p values come out exactly from 8 of 30 against 7 of 31, and 893 of 893
against 885 of 890. That test treats the two samples as if they came from different children. Read as pairs, the
sensitivities give p = 0.48 (McNemar) on 30 admissions with both results, and the specificities 0.025, or 0.063 by the
exact test.

## Not in this example

**The yield of each kind of sample, culture or Xpert.** The paper counts an admission positive on induced sputum where
either culture or either Xpert run was, and negative where all four were: 19 of 1,028 for induced sputum and 33 of
1,017 for gastric washing. Read as pairs against culture, that comparison would be read against itself, so it is not
built. Of the 901 admissions complete on both, 9 were positive on induced sputum alone and 17 on gastric washing alone.

## Limits

- **The rules give the study's definitions as the paper states them.** They have not been checked against the authors'
  own code.
- **A child admitted more than once counts once for each admission**, as in the paper. The file cannot say which
  admissions are the same child's.

## Sources

- Bunyasi EW, Tameris M, Geldenhuys H, Schmidt B-M, Luabeya AKK, Mulenga H, Scriba TJ, Hanekom WA, Mahomed H,
  McShane H, Hatherill M. Data from: Evaluation of Xpert® MTB/RIF assay in induced sputum and gastric lavage samples
  from young children with suspected tuberculosis from the MVA85A TB vaccine trial. Dryad, 2016.
  doi:10.5061/dryad.tt29d. CC0. Also on Zenodo, record 4932393.
- The same authors. PLoS ONE 2015, e0141623. doi:10.1371/journal.pone.0141623. Open.
