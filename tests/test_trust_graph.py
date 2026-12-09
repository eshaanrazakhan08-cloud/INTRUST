
from intelligence.trust_graph import build_trust_graph


def test_trust_graph_builds_nodes_and_edges():
    result = build_trust_graph(
        company_name="Google",
        recruiter_name="John",
        recruiter_email="john@google.com",
        website_url="https://google.com",
        offer_text="Google internship offer from John",
    )

    assert result["module"] == "trust_graph"
    assert result["status"] == "completed"
    assert result["statistics"]["node_count"] == 4
    assert result["statistics"]["edge_count"] == 5


def test_trust_graph_without_optional_details():
    result = build_trust_graph(company_name="Google")

    assert result["statistics"]["node_count"] == 1
    assert result["statistics"]["edge_count"] == 0


def test_trust_graph_empty_input():
    result = build_trust_graph()

    assert result["statistics"]["node_count"] == 0
    assert result["statistics"]["edge_count"] == 0


def test_trust_graph_detects_domain_relationship():
    result = build_trust_graph(
        recruiter_name="John",
        recruiter_email="john@gmail.com",
    )

    edges = result["graph"]["edges"]

    assert any(
        edge["relationship"] == "uses_email_domain"
        for edge in edges
    )
