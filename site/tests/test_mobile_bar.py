"""T-213 regression: the phone bar sits inside the footer, whose `.site-footer a { color: white }`
painted the bar's labels white on its white background. The bar's own rules must outrank it."""
import pathlib, re, unittest

CSS = (pathlib.Path(__file__).resolve().parents[1] / "assets/css/components.css").read_text(encoding="utf-8")


class MobileBarColours(unittest.TestCase):
    def test_item_rule_outranks_footer_links(self):
        self.assertIn(".site-footer a { color: var(--c-white); }", CSS)
        rule = re.search(r"\n  \.mobile-bar \.mobile-bar__item \{([^}]*)\}", CSS)
        self.assertIsNotNone(rule, "the item rule must be `.mobile-bar .mobile-bar__item` (2 classes > 1 class + 1 element)")
        self.assertIn("color: var(--c-navy-900)", rule.group(1))

    def test_no_bare_item_colour_rule_left(self):
        self.assertIsNone(re.search(r"^\s*\.mobile-bar__item[ :{]", CSS, re.M))


if __name__ == "__main__":
    unittest.main()
