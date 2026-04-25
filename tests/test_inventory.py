from tests.data.corpus import SENTENCE_TEMPLATES, conflicting_surfaces, inventory_counts


def test_case_inventory_reaches_target_size() -> None:
    counts = inventory_counts()

    assert counts["simple"] >= 140
    assert counts["compound"] >= 320
    assert counts["sentence_examples"] >= 100
    assert counts["negative"] >= 80
    assert counts["total"] >= 755


def test_total_assertion_budget_stays_above_release_threshold() -> None:
    assert inventory_counts()["total"] >= 755


def test_surface_forms_do_not_conflict() -> None:
    assert conflicting_surfaces() == {}


def test_sentence_templates_cover_cardinal_and_ordinal_examples() -> None:
    covered_kinds = {template.case_kind for template in SENTENCE_TEMPLATES}
    sentence_example_count = sum(len(template.examples) for template in SENTENCE_TEMPLATES)

    assert {"cardinal", "ordinal"} <= covered_kinds
    assert sentence_example_count >= 100
