"""Documents and dashboard data match results/, links work, and wording is not causal."""
import json
import re

import pandas as pd
import pytest

from skillpay.paths import DOCS, RESULTS, ROOT
from skillpay.render import rendered

FRESH = rendered()


@pytest.mark.parametrize("path", FRESH, ids=lambda p: p.name)
def test_document_matches_results(path):
    assert path.read_text(encoding="utf-8") == FRESH[path], "Run: python -m skillpay.render"


@pytest.mark.parametrize("path", [*FRESH, ROOT / "DATA_LICENCES.md"], ids=lambda p: p.name)
def test_local_links_exist(path):
    text = path.read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text) + re.findall(r'src(?:set)?="([^"]+)"', text):
        if not link.startswith("http"):
            assert (path.parent / link).exists(), f"{path.name} links to missing {link}"


def test_memo_is_short():
    words = (DOCS / "executive_memo.md").read_text(encoding="utf-8").split()
    assert len(words) <= 350


def test_no_causal_wording():
    text = " ".join(p.read_text(encoding="utf-8") for p in [*FRESH, DOCS / "index.html", DOCS / "app.js"]).lower()
    for phrase in ("raises your salary", "increases your salary", "increases pay", "boosts pay", "will earn you", "pay premium"):
        assert phrase not in text, phrase


def test_dashboard_data_matches_results():
    text = (DOCS / "data.js").read_text(encoding="utf-8")
    data = json.loads(text[len("window.SKILLPAY="):].rstrip().rstrip(";"))
    gaps = pd.read_csv(RESULTS / "skill_gaps_by_group.csv")
    for r in gaps.sample(200, random_state=1).itertuples():
        shown = data["gaps"][f"{r.country}|{r.role}|{r.experience}"][r.skill_id]
        assert shown[7] == int(r.enough)
        assert shown[0] is None if pd.isna(r.gap) else abs(shown[0] - r.gap) < 1e-5
    demand = pd.read_csv(RESULTS / "demand_by_skill.csv")
    row = demand[(demand["country"] == "Germany") & (demand["role"] == "engineer") & (demand["skill_id"] == "aws")].iloc[0]
    assert abs(data["demand"]["Germany|engineer"]["aws"] - row["share"]) < 1e-5
