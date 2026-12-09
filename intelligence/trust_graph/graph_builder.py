
from typing import Any


class TrustGraph:
    """Build a lightweight relationship graph for an internship offer."""

    def __init__(self):
        self.nodes = {}
        self.edges = []

    def add_node(
        self,
        node_id: str,
        node_type: str,
        label: str,
    ):
        if not node_id:
            return

        self.nodes[node_id] = {
            "id": node_id,
            "type": node_type,
            "label": label,
        }

    def add_edge(
        self,
        source: str,
        target: str,
        relationship: str,
    ):
        if source not in self.nodes or target not in self.nodes:
            return

        edge = {
            "source": source,
            "target": target,
            "relationship": relationship,
        }

        if edge not in self.edges:
            self.edges.append(edge)

    def build(
        self,
        company_name: str = "",
        recruiter_name: str = "",
        recruiter_email: str = "",
        website_url: str = "",
        offer_text: str = "",
    ) -> dict[str, Any]:

        self.nodes = {}
        self.edges = []

        company_id = None
        recruiter_id = None
        domain_id = None

        if company_name:
            company_id = f"company:{company_name.lower()}"

            self.add_node(
                company_id,
                "company",
                company_name,
            )

        if recruiter_name:
            recruiter_id = f"recruiter:{recruiter_name.lower()}"

            self.add_node(
                recruiter_id,
                "recruiter",
                recruiter_name,
            )

        if recruiter_email and "@" in recruiter_email:
            email_domain = recruiter_email.rsplit("@", 1)[1].lower()

            domain_id = f"domain:{email_domain}"

            self.add_node(
                domain_id,
                "email_domain",
                email_domain,
            )

            if recruiter_id:
                self.add_edge(
                    recruiter_id,
                    domain_id,
                    "uses_email_domain",
                )

        if website_url:
            from urllib.parse import urlparse

            parsed = urlparse(
                website_url if "://" in website_url
                else f"https://{website_url}"
            )

            website_domain = parsed.hostname

            if website_domain:
                website_domain = website_domain.lower().removeprefix("www.")

                website_id = f"domain:{website_domain}"

                self.add_node(
                    website_id,
                    "website_domain",
                    website_domain,
                )

                if company_id:
                    self.add_edge(
                        company_id,
                        website_id,
                        "uses_website_domain",
                    )

        if company_id and recruiter_id:
            self.add_edge(
                recruiter_id,
                company_id,
                "claims_to_recruit_for",
            )

        if offer_text:
            offer_id = "offer:current"

            self.add_node(
                offer_id,
                "offer",
                "Internship Offer",
            )

            if company_id:
                self.add_edge(
                    offer_id,
                    company_id,
                    "mentions_company",
                )

            if recruiter_id:
                self.add_edge(
                    offer_id,
                    recruiter_id,
                    "mentions_recruiter",
                )

        return {
            "module": "trust_graph",
            "status": "completed",
            "graph": {
                "nodes": list(self.nodes.values()),
                "edges": self.edges,
            },
            "statistics": {
                "node_count": len(self.nodes),
                "edge_count": len(self.edges),
            },
            "limitations": [
                "Relationships are derived only from supplied input.",
                "Connections do not establish identity or legitimacy.",
                "No external company or domain database is queried.",
            ],
        }


def build_trust_graph(**kwargs) -> dict[str, Any]:
    """Convenience function for creating an investigation graph."""

    graph = TrustGraph()
    return graph.build(**kwargs)
