#!/usr/bin/env python3
import sys
import yaml
import argparse
from typing import List, Dict, Any, Tuple

def parse_program(yaml_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    ir = []
    for instr in yaml_data:
        if 'load_const' in instr:
            item = instr['load_const']
            ir.append({'op': 1, 'B': item['addr'], 'C': item['const']})
        elif 'read_mem' in instr:
            item = instr['read_mem']
            ir.append({'op': 46, 'B': item['from_addr'], 'C': item['to_addr']})
        elif 'write_mem' in instr:
            item = instr['write_mem']
            ir.append({'op': 7, 'B': item['offset'], 'C': item['from_addr'], 'D': item['base_addr']})
        elif 'bswap' in instr:
            item = instr['bswap']
            ir.append({'op': 51, 'B': item['from_addr'], 'C': item['to_addr']})
        else:
            raise ValueError(f"Неизвестная инструкция: {instr}")
    return ir

def encode_load_const(addr: int, const: int) -> bytes:
    # A=1 (6 бит), B=addr (26 бит), C=const (14 бит) → всего 46 бит = 6 байт
    value = (const << 32) | (addr << 6) | 1
    return value.to_bytes(6, 'little')

def encode_read_mem(from_addr: int, to_addr: int) -> bytes:
    # A=46 (6 бит), B=from_addr (26 бит), C=to_addr (26 бит) → 58 бит → 8 байт
    value = (to_addr << 32) | (from_addr << 6) | 46
    return value.to_bytes(8, 'little')

def encode_write_mem(offset: int, from_addr: int, base_addr: int) -> bytes:
    # A=7 (6 бит), B=offset (9 бит), C=from_addr (26 бит), D=base_addr (26 бит) → 67 бит → 9 байт
    value = (base_addr << 41) | (from_addr << 15) | (offset << 6) | 7
    return value.to_bytes(9, 'little')

def encode_bswap(from_addr: int, to_addr: int) -> bytes:
    # A=51 (6 бит), B=from_addr (26 бит), C=to_addr (26 бит) → 58 бит → 8 байт
    value = (to_addr << 32) | (from_addr << 6) | 51
    return value.to_bytes(8, 'little')

def assemble_to_bytes(ir: List[Dict[str, Any]]) -> bytes:
    binary = b''
    for instr in ir:
        op = instr['op']
        if op == 1:
            binary += encode_load_const(instr['B'], instr['C'])
        elif op == 46:
            binary += encode_read_mem(instr['B'], instr['C'])
        elif op == 7:
            binary += encode_write_mem(instr['B'], instr['C'], instr['D'])
        elif op == 51:
            binary += encode_bswap(instr['B'], instr['C'])
        else:
            raise RuntimeError(f"Неизвестный op-код: {op}")
    return binary

def bytes_to_hex_string(data: bytes) -> str:
    """Преобразует bytes в строку вида 0x41, 0x6B, ..."""
    return ', '.join(f"0x{b:02X}" for b in data)

def main():
    parser = argparse.ArgumentParser(description="Ассемблер для УВМ (Этап 2: генерация машинного кода)")
    parser.add_argument("input", help="Путь к исходному YAML-файлу")
    parser.add_argument("output", help="Путь к выходному бинарному файлу")
    parser.add_argument("--test", action="store_true", help="Режим тестирования: вывести байты")
    args = parser.parse_args()

    with open(args.input, 'r', encoding='utf-8') as f:
        yaml_data = yaml.safe_load(f)

    if not isinstance(yaml_data, list):
        raise ValueError("Программа должна быть списком команд")

    ir = parse_program(yaml_data)
    binary = assemble_to_bytes(ir)

    # Запись в файл
    with open(args.output, 'wb') as f:
        f.write(binary)

    file_size = len(binary)
    print(f"Размер двоичного файла: {file_size} байт")

    if args.test:
        print("\nМашинный код:")
        print(bytes_to_hex_string(binary))

if __name__ == "__main__":
    main()