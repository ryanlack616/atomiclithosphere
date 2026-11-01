import unittest

from formula_engine import elemental_wt_pct, molar_mass, oxide_wt_pct, parse_formula


class FormulaEngineTests(unittest.TestCase):
    def test_ascii_and_unicode_hydration_are_equivalent(self):
        ascii_formula = parse_formula("CaSO4.2H2O")
        unicode_formula = parse_formula("CaSO4·2H2O")
        self.assertEqual(ascii_formula, unicode_formula)
        self.assertAlmostEqual(molar_mass(ascii_formula), 172.164, places=3)

    def test_solid_solution_shares_group_multiplier(self):
        composition = parse_formula("(Mg,Fe)2SiO4")
        self.assertEqual(composition["Mg"], 1)
        self.assertEqual(composition["Fe"], 1)
        self.assertEqual(composition["Si"], 1)
        self.assertEqual(composition["O"], 4)

    def test_carbonate_reporting_includes_carbon_dioxide(self):
        oxides = oxide_wt_pct(parse_formula("CaCO3"))
        self.assertIn("CaO", oxides)
        self.assertIn("CO2", oxides)
        self.assertAlmostEqual(sum(oxides.values()), 100, places=2)

    def test_oxide_reporting_is_normalized(self):
        for formula in ("Fe3O4", "FeS2", "Ca5(PO4)3(F,Cl,OH)"):
            oxides = oxide_wt_pct(parse_formula(formula))
            self.assertAlmostEqual(sum(oxides.values()), 100, places=2, msg=formula)

    def test_invalid_formula_is_empty(self):
        self.assertEqual(parse_formula("not a formula"), {})
        self.assertEqual(elemental_wt_pct({}), {})


if __name__ == "__main__":
    unittest.main()
