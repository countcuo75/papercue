import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.schemas.models import (  # noqa: E402
    DiagramExplainRequest,
    MindmapNodeInput,
    MindmapSuggestRequest,
    MindmapSuggestedNode,
    TermExplainRequest,
)
from app.services.diagram_agent import DiagramAgent  # noqa: E402
from app.services.mindmap_agent import MindmapAgent  # noqa: E402
from app.services.term_agent import TermAgent  # noqa: E402


class TestPaperCueT4ToT6(unittest.TestCase):
    def test_diagram_agent_filters_invalid_bbox(self) -> None:
        agent = DiagramAgent()
        req = DiagramExplainRequest(
            request_id="d-1",
            figure_label="Figure 2",
            image_base64="dGVzdA==",
        )
        res = agent.explain(
            req,
            raw_regions=[
                {
                    "label": "Bad Region",
                    "norm_bbox": [0.9, 0.2, 0.5, 0.8],
                    "role_summary": "invalid x0 > x1",
                },
                {
                    "label": "Attention Block",
                    "norm_bbox": [0.1, 0.2, 0.6, 0.5],
                    "role_summary": "computes scaled dot-product attention",
                    "io_spec": "[B,L,d] -> [B,L,d]",
                },
            ],
        )
        self.assertEqual(len(res.regions), 1)
        self.assertEqual(res.regions[0].label, "Attention Block")
        self.assertEqual(len(res.playback_narration), 1)

    def test_term_agent_three_layers_and_prereq_dedupe(self) -> None:
        agent = TermAgent()
        res = agent.explain(
            TermExplainRequest(
                request_id="t-1",
                term="Layer Normalization",
                context_sentence="We apply layer normalization before attention.",
                paper_domain="nlp",
                user_level="UNDERGRAD",
                known_prereqs=["linear_algebra"],
            )
        )
        self.assertEqual(res.canonical_key, "layer_normalization")
        self.assertLessEqual(len(res.intuition_text), 80)
        self.assertNotIn("linear_algebra", res.prereq_tags)
        self.assertIn("probability", res.prereq_tags)

    def test_mindmap_cross_paper_and_no_false_link(self) -> None:
        agent = MindmapAgent()
        req = MindmapSuggestRequest(
            request_id="m-1",
            paper_id="p-new",
            new_note_text="Scaled attention avoids vanishing softmax gradients",
            anchor_type="FORMULA",
            source_page=4,
            other_paper_nodes=[
                MindmapNodeInput(
                    node_id="n1",
                    dimension="METHOD",
                    title="Additive Attention Mechanism",
                    summary="Early attention scoring for seq2seq",
                ),
                MindmapNodeInput(
                    node_id="n2",
                    dimension="METHOD",
                    title="Photosynthesis Catalyst",
                    summary="Botanical chlorophyll kinetics",
                ),
            ],
        )
        res = agent.suggest(req)
        self.assertEqual(res.nodes[0].dimension, "ASSUMPTION_MATH")
        self.assertEqual(len(res.edges), 1)
        self.assertEqual(res.edges[0].to_title, "Additive Attention Mechanism")
        self.assertTrue(res.edges[0].is_cross_paper)

    def test_mindmap_markdown_and_opml_exports(self) -> None:
        agent = MindmapAgent()
        nodes = [
            MindmapSuggestedNode(
                dimension="PROBLEM",
                title="Long sequence bottleneck",
                summary="RNN struggles with parallel training",
                source_page=1,
            ),
            MindmapSuggestedNode(
                dimension="METHOD",
                title="Self-Attention",
                summary="Replaces recurrence with pairwise dot products",
                source_page=3,
            ),
        ]
        md = agent.export_markdown("Attention Paper", nodes)
        self.assertIn("# Attention Paper", md)
        self.assertIn("[p.3]", md)

        opml_xml = agent.export_opml("Attention Paper", nodes)
        root = ET.fromstring(opml_xml)
        self.assertEqual(root.tag, "opml")
        self.assertEqual(root.attrib["version"], "2.0")


if __name__ == "__main__":
    unittest.main()
