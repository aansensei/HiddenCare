---
title: "HiddenCare: Algorithmic Triage & Health Equity Lab"
emoji: 🩺
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 5.16.0
app_file: app.py
pinned: true
license: mit
short_description: Proxy outcome bias in screening triage (CDC NHANES)
---

<div align="center">

# HiddenCare

**When Training Labels Change Who Gets Screened: Temporal Evaluation of Diagnosis-Based Versus Biomarker-Augmented Labels for Diabetes Screening in NHANES**

[![Live Interactive Lab](https://img.shields.io/badge/Live%20Platform-aansensei.dev-teal)](https://aansensei.dev/hiddencare/)
[![Hugging Face Space](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Spaces-blue)](https://huggingface.co/spaces/aansensei/HiddenCare)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

<a href="https://aansensei.dev/hiddencare/"><img src="assets/screenshots/main-view.png" alt="Opening screen of the HiddenCare app. The headline reads: HiddenCare compares two ways of choosing who gets screened for diabetes when a clinic cannot test everyone. Below it are four short notes on the data, the models, the simulator and the audits." width="860"></a>

</div>

## The main finding

With the same 939 tests, a model trained on diagnosis **or** a blood test (HbA1c) found **55 of 116** undiagnosed diabetes cases, and a model trained on diagnosis alone found **53**. The gain is small, and its survey-weighted 95% interval includes zero, but the choice of label did change who was tested: **61 people** in each queue were not in the other one.

## Why it matters

Many screening models learn from past diagnoses. A person who is sick but rarely sees a doctor has no diagnosis, so the model learns to treat them as healthy. HiddenCare measures what happens when a lab result is added to the training label, using public health survey data from the CDC (**NHANES 2017 to 2023, N = 12,459 adults**).

**Contents:** [Study design](#study-design) · [Results](#results-with-a-20-test-budget) · [The 61 people who change](#the-61-people-who-change) · [Insurance audit](#insurance-audit) · [Other models](#other-models) · [Economics](#health-economics) · [Poster](#research-poster) · [Run it](#run-it-yourself) · [Cite](#how-to-cite)

## Study design

![Two logistic regression models, one trained on diagnosis labels and one on diagnosis or HbA1c, each pick 939 of 4,698 undiagnosed adults to test. The two queues share 878 people and differ by 61.](assets/diagrams/study-design.svg)

| Part | Details |
| :--- | :--- |
| **Training data** | 7,761 adults, 2017 to March 2020. All scaling, imputation and tuning use only this group. |
| **Test data** | 4,698 adults, August 2021 to August 2023, who reported no diabetes diagnosis. Lab results show 116 of them with HbA1c &ge; 6.5%. |
| **Model A** | Logistic regression trained on self-reported doctor diagnosis (`DIQ010 == 1`). |
| **Model B** | The same model trained on diagnosis **or** HbA1c &ge; 6.5%. |
| **Inputs** | Age, gender, BMI and waist circumference. |
| **Never used as inputs** | HbA1c, income ratio (PIR) and health insurance. They only define outcomes and subgroups. |

## Results with a 20% test budget

Each model ranks the same 4,698 adults, and the top 939 are offered a test.

![The screening simulator set to a 20% budget. Random choice finds 23.2 of 116 cases, Model A finds 53 and Model B finds 55.](assets/screenshots/simulator.png)

*The screening simulator. The slider changes the test budget from 5% to 50%, and the results update with it. 20% is the main setting of the study.*

| Screening model | Cases found | Sensitivity | Survey-weighted sensitivity (95% CI) | Survey-weighted PPV (95% CI) | Tests per case (NNS) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Random allocation** | 23.2 / 116 | 20.00% | 20.00% | 2.05% | 40.5 |
| **Model A** (diagnosis) | 53 / 116 | 45.69% | 40.08% [28.9%, 51.2%] | 5.79% [3.6%, 8.0%] | 17.7 |
| **Model B** (diagnosis or HbA1c) | 55 / 116 | 47.41% | 42.47% [28.4%, 56.5%] | 6.02% [3.4%, 8.6%] | 17.1 |
| **Difference** | **+2 cases** | **+1.72 pp** | **+2.38 pp** [paired CI: -1.77, +6.53] | **+0.22 pp** | **-0.6 tests** |

<details>
<summary><b>How the confidence intervals are computed</b></summary>

<br>

* **Survey design:** standard errors use the CDC phlebotomy weights (`WTPH2YR`) and Taylor Series Linearization ($df = 15$), which account for the clustered sampling of the survey (masked PSUs and strata).
* **Paired comparison:** both models score the same 116 cases. They agree on 112 and differ on 4, so their errors move together. This strong positive covariance cuts the variance of the difference by about 95%:

$$\text{Var}(\Delta) = \text{Var}(\text{Sens}_B) + \text{Var}(\text{Sens}_A) - 2\text{Cov}(\text{Sens}_A, \text{Sens}_B)$$

* **Standard error of the difference:** 8.41 pp if the models are treated as independent, 1.95 pp when paired.
* **Paired 95% interval:** -1.77 pp to +6.53 pp ($df = 15$). It includes zero.

</details>

## The 61 people who change

The two models agree on **878 of 939 people** (93.5%). The rest of each queue is 61 people that the other model leaves out.

| Group | People | Cases found | Share with HbA1c &ge; 6.5% |
| :--- | :--- | :--- | :--- |
| **Chosen by both models** | 878 | 52 | 5.92% |
| **Chosen only by Model A** | 61 | 1 | 1.64% |
| **Chosen only by Model B** | 61 | 3 | **4.92%** (3.0&times; Model A only) |
| **Chosen by neither** | 3,698 | 60 | 1.62% |

![The margin inspector in the app, showing the three cases that only Model B selects, with their age, body measures, insurance, rank under each model and HbA1c.](assets/screenshots/margin-inspector.png)

*The margin inspector. It lists the people who enter or leave the queue and their rank under each model. These are public NHANES survey records with no names.*

## Insurance audit

Both models find a much smaller share of the cases among uninsured adults than among insured adults.

![Bar chart of sensitivity at a 20% budget. Uninsured adults: 15.4% for Model A and 23.1% for Model B. Insured adults: 50.0% for Model A and 51.0% for Model B.](assets/screenshots/insurance-audit.png)

| Group | Adults | Cases | Model A found | Model B found | Change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Insured** | 4,268 | 102 | 51 (50.0%) | 52 (51.0%) | +1 case (+1.0 pp) |
| **Uninsured** | 422 | 13 | 2 (15.4%) | 3 (23.1%) | +1 case (+7.7 pp) |
| **Not recorded** | 8 | 1 | 0 (0.0%) | 0 (0.0%) | 0 cases (0.0 pp) |
| **Total** | 4,698 | 116 | 53 (45.7%) | 55 (47.4%) | +2 cases (+1.72 pp) |

> **Small numbers:** the uninsured group has only 13 cases, so one extra case moves the rate a lot. This result does not show that the gap is solved.

## Other models

The same test with two tree-based models, at the same 20% budget:

| Model type | Model A found | Model B found | Change | People swapped |
| :--- | :--- | :--- | :--- | :--- |
| **Logistic regression (primary)** | 53 / 116 (45.7%) | 55 / 116 (47.4%) | **+2 cases** | 61 |
| **Random forest** | 60 / 116 (51.7%) | 61 / 116 (52.6%) | **+1 case** | 77 |
| **HistGradientBoosting** | 59 / 116 (50.9%) | 59 / 116 (50.9%) | **0** | 132 |

Compared with logistic regression, random forest finds 7 more cases for Model A and 6 more for Model B. HistGradientBoosting finds 6 more for Model A and 4 more for Model B. Logistic regression stays the primary model because its risk score is easy to read and check, and it follows the approach of the American Diabetes Association (ADA) Prediabetes Risk Test.

## Health economics

* **Net Monetary Benefit (NMB):** at the 20% budget, with a test cost of \$25 and a value of \$8,500 for each case found early, Model B comes out **+\$36,186 per 10,000 undiagnosed adults** ahead of Model A. Both models use the same number of tests, so this figure rests on only 2 extra cases. The 95% interval for the difference in sensitivity includes zero, so it is not a proven gain.
* **Decision Curve Analysis (DCA):** the curve does not favor Model B. Its net benefit is positive only up to a risk threshold of about 0.025, and above that testing no one is better. Model B is also below Model A at every threshold from 0.02 to 0.15.

## Research poster

The full study on one 36 &times; 24 inch page: [PDF](reports/poster.pdf) · [PNG](reports/poster.png) · [HTML](reports/poster.html)

More detail: [research brief](reports/brief.md) · [protocol](reports/protocol.md) · [data sources](reports/sources.md) · [result tables](outputs/tables)

## Run it yourself

You need Python 3.10 or higher.

```bash
pip install -r requirements.txt
python app.py
```

Then open `http://localhost:3000`. To run the tests:

```bash
python -m pytest -v tests/
```

## How to cite

```text
Nguyen, C. T. A. (2026). When training labels change who gets screened: Temporal evaluation of diagnosis-based versus biomarker-augmented labels in NHANES [Research Poster & Interactive Lab]. University of Wisconsin, Madison. https://aansensei.dev/hiddencare/
```

<details>
<summary><b>BibTeX</b></summary>

```bibtex
@misc{nguyen2026hiddencare,
  author = {Cao Thien An Nguyen},
  title = {When Training Labels Change Who Gets Screened: Temporal Evaluation of Diagnosis-Based Versus Biomarker-Augmented Labels in NHANES},
  year = {2026},
  month = {November},
  howpublished = {Research Poster and Interactive Epidemiological Laboratory},
  institution = {University of Wisconsin-Madison},
  url = {https://aansensei.dev/hiddencare/}
}
```

</details>

## Author

**Cao Thien An Nguyen** (Cao Thiên Ân Nguyễn &bull; aansensei)  
University of Wisconsin, Madison (B.S. Economics & Data Science)  
Population Health Sciences & Algorithmic Epidemiology

## License and data

* **License:** MIT License. Open academic and policy research.
* **Data:** National Center for Health Statistics (NCHS), Centers for Disease Control and Prevention (CDC). Continuous NHANES 2017 to 2023. This independent academic analysis is neither endorsed nor certified by the CDC or NCHS.
* **Use:** this is a research study. It is not a diagnosis tool.
