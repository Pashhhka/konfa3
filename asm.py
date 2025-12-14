import sys
import yaml
import argparse
from typing import List, Dict, Any

def parse_program(yaml_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Преобразует YAML-программу во внутреннее представление —
    список словарей с полями: op, B, C [, D]
    """
    ir = []
    for instr in yaml_data:
        if 'load_const' in instr:
            op = 1
            item = instr['load_const']
            ir.append({
                'op': op,
                'B': item['addr'],
                'C': item['const']
            })
        elif 'read_mem' in instr:
            op = 46
            item = instr['read_mem']
            ir.append({
                'op': op,
                'B': item['from_addr'],
                'C': item['to_addr']
            })
        elif 'write_mem' in instr:
            op = 7
            item = instr['write_mem']
            ir.append({
                'op': op,
                'B': item['offset'],
                'C': item['from_addr'],
                'D': item['base_addr']
            })
        elif 'bswap' in instr:
            op = 51
            item = instr['bswap']
            ir.append({
                'op': op,
                'B': item['from_addr'],
                'C': item['to_addr']
            })
        else:
            raise ValueError(f"Неизвестная инструкция: {instr}")
    return ir

def print_test_repr(ir: List[Dict[str, Any]]) -> None:
    """Вывод внутреннего представления в формате, как в спецификации УВМ (для тестирования)"""
    for instr in ir:
        op = instr['op']
        if op == 1:  # load_const
            print(f"A={op}, B={instr['B']}, C={instr['C']}")
        elif op == 46:  # read_mem
            print(f"A={op}, B={instr['B']}, C={instr['C']}")
        elif op == 7:  # write_mem
            print(f"A={op}, B={instr['B']}, C={instr['C']}, D={instr['D']}")
        elif op == 51:  # bswap
            print(f"A={op}, B={instr['B']}, C={instr['C']}")
        else:
            raise RuntimeError(f"Неизвестный op-код: {op}")

def main():
    parser = argparse.ArgumentParser(description="Ассемблер для УВМ")
    parser.add_argument("input", help="Путь к исходному YAML-файлу")
    parser.add_argument("output", help="Путь к выходному бинарному файлу (заглушка на этом этапе)")
    parser.add_argument("--test", action="store_true", help="Режим тестирования: вывести внутреннее представление")
    args = parser.parse_args()

    with open(args.input, 'r', encoding='utf-8') as f:
        yaml_data = yaml.safe_load(f)

    if not isinstance(yaml_data, list):
        raise ValueError("Программа должна быть списком команд")

    ir = parse_program(yaml_data)

    if args.test:
        print_test_repr(ir)

    # На этом этапе бинарный файл не генерируется (требуется на следующем этапе),
    # но мы его создаём как пустой, чтобы соответствовать интерфейсу.
    with open(args.output, 'wb') as f:
        pass  # Заглушка

if __name__ == "__main__":
    main()