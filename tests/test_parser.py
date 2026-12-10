import unittest
from src.parser import Parser


class ParserTests(unittest.TestCase):
    def test_values(self):
        source = "12 'text' ({ 1, ({ 'x', 2 }), ({}) })"
        expected = [12, 'text', [1, ['x', 2], []]]
        self.assertEqual(Parser(source).parse(), expected)

    def test_comments(self):
        source = "/# a\nb #/ '/# text #/'"
        self.assertEqual(Parser(source).parse(), ['/# text #/'])

    def test_constants(self):
        source = '(def _a 5); (def b ?(_a + 2)); ?(b + 3)'
        self.assertEqual(Parser(source).parse(), [10])

    def test_len(self):
        source = "(def a ({1, 2})); ?(len(a) + len('abc'))"
        self.assertEqual(Parser(source).parse(), [5])

    def test_nested(self):
        source = "({ ?(len(({1, 2})) + (3 + 4)), ?(len('')) })"
        self.assertEqual(Parser(source).parse(), [[9, 0]])

    def test_errors(self):
        invalid_sources = (
            '0',
            '01',
            '-1',
            '12abc',
            "'abc",
            '/# abc',
            '({1 2})',
            '({1,})',
            '(def A 1);',
            '(def a1 2);',
            '(def a 2)',
            '?(unknown)',
            '?(len(1))',
            "?('a' + 1)",
            '?(1 - 2)',
            '(def a 1); (def a 2);',
        )
        for source in invalid_sources:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    Parser(source).parse()


if __name__ == '__main__':
    unittest.main()
