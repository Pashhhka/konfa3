#!/usr/bin/env python3
import sys
import json
import argparse
from typing import List, Tuple, Dict, Any

# Размер памяти (можно увеличить при необходимости)
MEMORY_SIZE = 65536

def read_instruction(data: bytes, offset: int) -> Tuple[int, int]:
    """
    Читает opcode (младшие 6 бит первого байта).
    Возвращает (opcode, new_offset).
    """
    if offset >= len(data):
        raise EOFError("Достигнут конец программы")
    opcode = data[offset] & 0x3F  # младшие 6 бит
    return opcode, offset + 1

def decode_load_const(data: bytes, offset: int) -> Tuple[Dict[str, int], int]:
    # 6 байт: [A(6) | B(26) | C(14)]
    if offset + 5 > len(data):
        raise ValueError("Недостаточно байт для load_const")
    word = int.from_bytes(data[offset:offset+6], 'little')
    addr = (word >> 6) & ((1 << 26) - 1)
    const = (word >> 32) & ((1 << 14) - 1)
    return {'op': 1, 'addr': addr, 'const': const}, offset + 6

def decode_read_mem(data: bytes, offset: int) -> Tuple[Dict[str, int], int]:
    # 8 байт: [A(6) | B(26) | C(26)]
    if offset + 7 > len(data):
        raise ValueError("Недостаточно байт для read_mem")
    word = int.from_bytes(data[offset:offset+8], 'little')
    from_addr = (word >> 6) & ((1 << 26) - 1)
    to_addr = (word >> 32) & ((1 << 26) - 1)
    return {'op': 46, 'from_addr': from_addr, 'to_addr': to_addr}, offset + 8

def decode_write_mem(data: bytes, offset: int) -> Tuple[Dict[str, int], int]:
    # 9 байт: [A(6) | B(9) | C(26) | D(26)]
    if offset + 8 > len(data):
        raise ValueError("Недостаточно байт для write_mem")
    word = int.from_bytes(data[offset:offset+9], 'little')
    offset_val = (word >> 6) & ((1 << 9) - 1)
    from_addr = (word >> 15) & ((1 << 26) - 1)
    base_addr_ptr = (word >> 41) & ((1 << 26) - 1)
    return {
        'op': 7,
        'offset': offset_val,
        'from_addr': from_addr,
        'base_addr_ptr': base_addr_ptr
    }, offset + 9

def decode_bswap(data: bytes, offset: int) -> Tuple[Dict[str, int], int]:
    # 8 байт: [A(6) | B(26) | C(26)]
    if offset + 7 > len(data):
        raise ValueError("Недостаточно байт для bswap")
    word = int.from_bytes(data[offset:offset+8], 'little')
    from_addr = (word >> 6) & ((1 << 26) - 1)
    to_addr = (word >> 32) & ((1 << 26) - 1)
    # Заглушка: bswap пока не реализован (требуется на следующем этапе)
    return {'op': 51, 'from_addr': from_addr, 'to_addr': to_addr}, offset + 8

def execute_program(data: bytes, memory: List[int]) -> None:
    offset = 0
    while offset < len(data):
        # Определяем opcode по первому байту
        if offset >= len(data):
            break
        first_byte = data[offset]
        opcode = first_byte & 0x3F  # младшие 6 бит

        if opcode == 1:
            if offset + 6 > len(data):
                raise ValueError("Недостаточно данных для load_const")
            # Читаем 6 байт, начиная с offset
            word = int.from_bytes(data[offset:offset+6], 'little')
            addr = (word >> 6) & ((1 << 26) - 1)
            const = (word >> 32) & ((1 << 14) - 1)
            if addr >= len(memory):
                raise IndexError(f"Адрес {addr} вне диапазона памяти")
            memory[addr] = const
            offset += 6

        elif opcode == 46:
            if offset + 8 > len(data):
                raise ValueError("Недостаточно данных для read_mem")
            word = int.from_bytes(data[offset:offset+8], 'little')
            from_addr = (word >> 6) & ((1 << 26) - 1)
            to_addr = (word >> 32) & ((1 << 26) - 1)
            if from_addr >= len(memory) or to_addr >= len(memory):
                raise IndexError(f"Адреса {from_addr}/{to_addr} вне диапазона")
            memory[to_addr] = memory[from_addr]
            offset += 8

        elif opcode == 7:
            if offset + 9 > len(data):
                raise ValueError("Недостаточно данных для write_mem")
            word = int.from_bytes(data[offset:offset+9], 'little')
            offset_val = (word >> 6) & ((1 << 9) - 1)
            from_addr = (word >> 15) & ((1 << 26) - 1)
            base_addr_ptr = (word >> 41) & ((1 << 26) - 1)
            base_addr = memory[base_addr_ptr]
            target_addr = base_addr + offset_val
            if from_addr >= len(memory) or base_addr_ptr >= len(memory) or target_addr >= len(memory):
                raise IndexError(f"Адреса вне диапазона: from={from_addr}, base_ptr={base_addr_ptr}, target={target_addr}")
            memory[target_addr] = memory[from_addr]
            offset += 9

        elif opcode == 51:
            if offset + 8 > len(data):
                raise ValueError("Недостаточно данных для bswap")
            # Заглушка
            offset += 8

        else:
            raise ValueError(f"Неизвестный opcode: {opcode}")

def main():
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ (Этап 3)")
    parser.add_argument("input", help="Путь к бинарному файлу программы")
    parser.add_argument("output", help="Путь к файлу дампа памяти (JSON)")
    parser.add_argument("--start", type=int, default=0, help="Начальный адрес дампа (включительно)")
    parser.add_argument("--end", type=int, default=100, help="Конечный адрес дампа (не включая)")
    args = parser.parse_args()

    # Инициализация памяти
    memory = [0] * MEMORY_SIZE

    # Загрузка программы
    with open(args.input, 'rb') as f:
        binary = f.read()

    # Выполнение
    execute_program(binary, memory)

    # Формирование дампа
    dump_range = {}
    for i in range(args.start, min(args.end, len(memory))):
        dump_range[str(i)] = memory[i]

    # Сохранение в JSON
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(dump_range, f, indent=2, ensure_ascii=False)

    print(f"Дамп памяти сохранён в {args.output} (адреса {args.start}–{args.end-1})")

if __name__ == "__main__":
    main()