import math
import unittest
from datetime import date

import numpy as np

from core import converters, finance, gpa, health, matrix, programmer, stats
from core.safe_eval import CalcError, evaluate, format_number


class TestEval(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(evaluate("2+3*4"), 14)
        self.assertEqual(evaluate("2^10"), 1024)
        self.assertEqual(evaluate("(1+2)(3+4)"), 21)
        self.assertAlmostEqual(evaluate("2π"), 2 * math.pi)
        self.assertAlmostEqual(evaluate("√9"), 3)
        self.assertEqual(evaluate("5!"), 120)
        self.assertAlmostEqual(evaluate("50%"), 0.5)
        self.assertEqual(evaluate("7 % 3"), 1)
        self.assertEqual(evaluate("1e3"), 1000)

    def test_trig_modes(self):
        self.assertAlmostEqual(evaluate("sin(30)", angle="DEG"), 0.5)
        self.assertAlmostEqual(evaluate("sin(pi/2)", angle="RAD"), 1)
        self.assertAlmostEqual(evaluate("asin(1)", angle="DEG"), 90)
        with self.assertRaises(CalcError):
            evaluate("tan(90)", angle="DEG")

    def test_variables(self):
        self.assertEqual(evaluate("3x+1", {"x": 2}), 7)
        self.assertAlmostEqual(evaluate("2ans", {"ans": 4.5}), 9)

    def test_errors(self):
        for bad in ("1/0", "sqrt(-1)", "2+", "foo(1)", "__import__('os')", "ln(0)", "(-8)^0.5"):
            with self.assertRaises(CalcError, msg=bad):
                evaluate(bad)

    def test_functions(self):
        self.assertEqual(evaluate("nCr(5,2)"), 10)
        self.assertEqual(evaluate("nPr(5,2)"), 20)
        self.assertEqual(evaluate("gcd(12,18)"), 6)
        self.assertAlmostEqual(evaluate("log(1000)"), 3)
        self.assertAlmostEqual(evaluate("sin(180)", angle="DEG") + 1, 1)

    def test_format(self):
        self.assertEqual(format_number(0.1 + 0.2), "0.3")
        self.assertEqual(format_number(4.0), "4")
        self.assertEqual(format_number(10 ** 20), "1.000000000000e+20")


class TestProgrammer(unittest.TestCase):
    def test_eval(self):
        self.assertEqual(programmer.prog_eval("FF AND 0F", 16, 32), 0x0F)
        self.assertEqual(programmer.prog_eval("1010 XOR 0110", 2, 8), 0b1100)
        self.assertEqual(programmer.prog_eval("1 << 4", 10, 32), 16)
        self.assertEqual(programmer.prog_eval("NOT 0", 10, 8), 255)
        self.assertEqual(programmer.prog_eval("5 - 10", 10, 8), 251)
        self.assertEqual(programmer.prog_eval("17 + 1", 8, 16), 16)
        self.assertEqual(programmer.prog_eval("0xFF + 1", 10, 16), 256)
        with self.assertRaises(CalcError):
            programmer.prog_eval("1F", 10, 32)
        with self.assertRaises(CalcError):
            programmer.prog_eval("8", 8, 32)

    def test_format(self):
        d, signed = programmer.format_all(255, 8)
        self.assertEqual(d["HEX"], "FF"); self.assertEqual(d["BIN"], "11111111")
        self.assertEqual(d["OCT"], "377"); self.assertEqual(signed, -1)
        self.assertEqual(programmer.group_bits(10, 8), "0000 1010")


class TestMatrix(unittest.TestCase):
    def test_ops(self):
        A = matrix.parse_matrix("1 2\n3 4")
        self.assertIn("-2", matrix.matrix_operation("det(A)", A))
        inv = matrix.matrix_operation("inverse(A)", A)
        self.assertIn("-2", inv); self.assertIn("0.5", inv)
        self.assertEqual(matrix.matrix_operation("rank(A)", A), "rank(A) = 2")
        with self.assertRaises(CalcError):
            matrix.matrix_operation("inverse(A)", matrix.parse_matrix("1 2\n2 4"))
        with self.assertRaises(CalcError):
            matrix.parse_matrix("1 2\n3")

    def test_system(self):
        A, b, names = matrix.parse_equations("2x + 3y = 8\nx - y = -1")
        self.assertEqual(names, ["x", "y"])
        out = matrix.solve_system(A, b, names)
        self.assertIn("x = 1", out); self.assertIn("y = 2", out)
        A, b, n = matrix.parse_equations("x + y = 2\n2x + 2y = 5")
        self.assertIn("No solution", matrix.solve_system(A, b, n))
        A, b, n = matrix.parse_equations("x + y = 2\n2x + 2y = 4")
        self.assertIn("Infinitely", matrix.solve_system(A, b, n))

    def test_roots(self):
        out = matrix.polynomial_roots([1, -3, 2])
        self.assertIn("= 2", out); self.assertIn("= 1", out)
        self.assertIn("i", matrix.polynomial_roots([1, 0, 1]))


class TestStats(unittest.TestCase):
    def test_describe(self):
        d = dict(stats.describe([2, 4, 4, 4, 5, 5, 7, 9]))
        self.assertEqual(d["Mean"], 5); self.assertEqual(d["Median"], 4.5)
        self.assertEqual(d["Mode"], "4"); self.assertAlmostEqual(d["Std. dev. (population)"], 2)

    def test_regression(self):
        r = stats.regression([1, 2, 3, 4], [2, 4, 6, 8])
        self.assertAlmostEqual(r["slope"], 2); self.assertAlmostEqual(r["r2"], 1)


class TestGpaFinanceHealth(unittest.TestCase):
    def test_gpa(self):
        g, cr, _ = gpa.semester_gpa([(3, "A"), (3, "B"), (4, "C+")], "Ethiopia (4.0)")
        self.assertAlmostEqual(g, (12 + 9 + 10) / 10); self.assertEqual(cr, 10)
        c, total = gpa.cumulative(3.0, 60, 4.0, 20)
        self.assertAlmostEqual(c, 3.25); self.assertEqual(total, 80)

    def test_finance(self):
        self.assertAlmostEqual(finance.loan_payment(100000, 5, 30), 536.82, places=2)
        rows = finance.amortization(100000, 5, 30)
        self.assertEqual(len(rows), 360); self.assertAlmostEqual(rows[-1][4], 0, places=2)
        faster = finance.amortization(100000, 5, 30, extra=200)
        self.assertLess(len(faster), 360)
        c = finance.compound(1000, 10, 2, 1)
        self.assertAlmostEqual(c["final"], 1210)
        m = finance.mortgage(300000, 60000, 6, 30, 1.2, 1200)
        self.assertAlmostEqual(m["principal_interest"], 1438.92, places=2)

    def test_health(self):
        b = health.bmi(70, 1.75); self.assertAlmostEqual(b, 22.86, places=2)
        self.assertEqual(health.bmi_category(b), "Normal weight")
        self.assertAlmostEqual(health.bmr("male", 70, 175, 25), 1673.75)
        a = health.age_from(date(2000, 1, 31), date(2024, 3, 1))
        self.assertEqual((a["years"], a["months"]), (24, 1))
        a = health.age_from(date(2000, 5, 15), date(2024, 5, 15))
        self.assertEqual((a["years"], a["months"], a["days"]), (24, 0, 0))


class TestConverters(unittest.TestCase):
    def test_units(self):
        self.assertAlmostEqual(converters.convert("Length", 1, "Mile", "Kilometer"), 1.609344)
        self.assertAlmostEqual(converters.convert("Temperature", 100, "Celsius", "Fahrenheit"), 212)
        self.assertAlmostEqual(converters.convert("Temperature", 0, "Celsius", "Kelvin"), 273.15)
        self.assertAlmostEqual(converters.convert("Data", 1, "Gigabyte (GB)", "Megabyte (MB)"), 1000)

    def test_ethiopian(self):
        self.assertEqual(converters.gregorian_to_ethiopian(date(2024, 9, 11)), (2017, 1, 1))
        self.assertEqual(converters.gregorian_to_ethiopian(date(2023, 9, 12)), (2016, 1, 1))
        self.assertEqual(converters.gregorian_to_ethiopian(date(2024, 1, 7)), (2016, 4, 28))
        self.assertEqual(converters.ethiopian_to_gregorian(2017, 1, 1), date(2024, 9, 11))
        d = date(1900, 1, 1)
        while d < date(2100, 1, 1):
            y, m, dd = converters.gregorian_to_ethiopian(d)
            self.assertEqual(converters.ethiopian_to_gregorian(y, m, dd), d)
            d = converters.add_days(d, 7)

    def test_dates(self):
        self.assertEqual(converters.date_difference(date(2024, 1, 31), date(2024, 3, 1))[3], 30)
        self.assertEqual(converters.add_days(date(2024, 2, 28), 2), date(2024, 3, 1))


if __name__ == "__main__":
    unittest.main()
