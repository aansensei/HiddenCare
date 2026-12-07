"""What the app and the documents say about the models must match the code and the saved results."""

from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression

from hiddencare.models import build_pipeline
from src.html_components import render_masthead_html

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def test_the_primary_model_is_described_as_the_logistic_regression_the_code_builds():
    assert isinstance(build_pipeline().steps[-1][1], LogisticRegression)
    assert "logistic regression models comparing" in render_masthead_html()
    assert "gradient-boosted models comparing" not in render_masthead_html()
    readme = read("hiddencare/README.md")
    assert "Trains LightGBM" not in readme and "gradient-boosted decision trees" not in readme
    assert "gradient-boosted model files" not in read("outputs/README.md")


def test_no_text_claims_a_gain_in_every_architecture_while_one_shows_none():
    table = pd.read_csv(ROOT / "outputs/tables/robustness_model_comparison.csv")
    assert (table["net_case_gain"] == 0).any()
    for path in ("src/html_components.py", "hiddencare/README.md", "reports/fellowship_statement_draft.md"):
        text = read(path)
        for claim in ("algorithm-agnostic", "consistently preserves", "consistent positive net benefit",
                      "rather than algorithm choice"):
            assert claim not in text, (path, claim)


def test_the_stated_case_counts_are_the_saved_ones():
    table = pd.read_csv(ROOT / "outputs/tables/robustness_model_comparison.csv").set_index("architecture")
    assert (table.loc["Random Forest", "model_a_cases"], table.loc["Random Forest", "model_b_cases"]) == (60, 61)
    assert (table.loc["Gradient Boosting", "model_a_cases"], table.loc["Gradient Boosting", "model_b_cases"]) == (59, 59)
    assert "1 more with random forest and none with gradient boosting" in read("src/html_components.py")
