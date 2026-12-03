import unittest
from parser import Parser


class ParserTests(unittest.TestCase):
    def test_values(self):
        self.assertEqual(Parser("12 'text' ({ 1, ({ 'x', 2 }), ({}) })").parse(), [12, 'text', [1, ['x', 2], []]])

    def test_comments(self):
        self.assertEqual(Parser("/# a\nb #/ '/# text #/'").parse(), ['/# text #/'])

    def test_constants(self):
        self.assertEqual(Parser("(def _a 5); (def b ?(_a + 2)); ?(b + 3)").parse(), [10])

    def test_len(self):
        self.assertEqual(Parser("(def a ({1, 2})); ?(len(a) + len('abc'))").parse(), [5])

    def test_nested(self):
        self.assertEqual(Parser("({ ?(len(({1, 2})) + (3 + 4)), ?(len('')) })").parse(), [[9, 0]])

    def test_errors(self):
        for source in ['0', '01', '-1', '12abc', "'abc", '/# abc', '({1 2})', '({1,})', '(def A 1);', '(def a1 2);', '(def a 2)', '?(unknown)', '?(len(1))', "?('a' + 1)", '?(1 - 2)', '(def a 1); (def a 2);']:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    Parser(source).parse()


if __name__ == '__main__':
    unittest.main()
