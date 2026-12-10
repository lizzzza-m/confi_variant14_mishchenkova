import re


class Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.constants = {}

    def error(self, message):
        line = self.text.count('\n', 0, self.pos) + 1
        column = self.pos - self.text.rfind('\n', 0, self.pos)
        raise ValueError(f'Строка {line}, столбец {column}: {message}')

    def skip(self):
        while self.pos < len(self.text):
            if self.text[self.pos].isspace():
                self.pos += 1
            elif self.text.startswith('/#', self.pos):
                end = self.text.find('#/', self.pos + 2)
                if end == -1:
                    self.error('Комментарий не закрыт')
                self.pos = end + 2
            else:
                break

    def take(self, token):
        self.skip()
        if self.text.startswith(token, self.pos):
            self.pos += len(token)
            return True
        return False

    def expect(self, token):
        if not self.take(token):
            self.error(f'Ожидалось {token}')

    def match(self, pattern):
        self.skip()
        match = re.match(pattern, self.text[self.pos:])
        if match:
            self.pos += len(match.group())
            return match.group()
        return None

    def value(self):
        self.skip()
        if self.take('({'):
            items = []
            if not self.take('})'):
                items.append(self.value())
                while self.take(','):
                    items.append(self.value())
                self.expect('})')
            return items
        if self.take('?('):
            result = self.expression()
            self.expect(')')
            return result
        if self.take("'"):
            end = self.text.find("'", self.pos)
            if end == -1:
                self.error('Строка не закрыта')
            result = self.text[self.pos:end]
            self.pos = end + 1
            return result
        number = self.match(r'[1-9][0-9]*(?![0-9_a-zA-Z])')
        if number is not None:
            return int(number)
        self.error('Ожидалось значение')

    def operand(self):
        self.skip()
        if self.match(r'len(?=\s*\()'):
            self.expect('(')
            value = self.expression()
            self.expect(')')
            if not isinstance(value, (str, list)):
                self.error('len принимает строку или массив')
            return len(value)
        if self.text.startswith('({', self.pos):
            return self.value()
        if self.take('('):
            result = self.expression()
            self.expect(')')
            return result
        name = self.match(r'[_a-z]+(?![_a-zA-Z0-9])')
        if name is not None:
            if name not in self.constants:
                self.error(f'Неизвестная константа {name}')
            return self.constants[name]
        return self.value()

    def expression(self):
        result = self.operand()
        while self.take('+'):
            right = self.operand()
            if not isinstance(result, int) or not isinstance(right, int):
                self.error('Сложение требует числа')
            result += right
        return result

    def parse(self):
        values = []
        while True:
            self.skip()
            if self.pos == len(self.text):
                return values
            if self.match(r'\(def(?=\s|/#)'):
                name = self.match(r'[_a-z]+(?![_a-zA-Z0-9])')
                if name is None:
                    self.error('Некорректное имя')
                if name in self.constants:
                    self.error(f'Повторная константа {name}')
                value = self.value()
                self.expect(')')
                self.expect(';')
                self.constants[name] = value
            else:
                values.append(self.value())
