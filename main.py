import argparse
import sys
import yaml
from pathlib import Path
from parser import Parser


def main():
    cli = argparse.ArgumentParser(description='Конвертер в YAML, вариант 14')
    cli.add_argument('-i', '--input', required=True, help='Путь к файлу')
    args = cli.parse_args()
    try:
        values = Parser(Path(args.input).read_text(encoding='utf-8-sig')).parse()
        result = values[0] if len(values) == 1 else values
        print(yaml.safe_dump(result, allow_unicode=True, sort_keys=False), end='')
    except (OSError, ValueError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
