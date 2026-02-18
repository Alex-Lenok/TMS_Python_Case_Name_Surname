#!/usr/bin/env python3
"""
Log Collector - Скрипт для сбора и архивирования лог-файлов
"""

import os
import sys
import tarfile
import argparse
import glob
from datetime import datetime


def collect_logs(source_dir, dest_dir):
    """
    Собирает все .log файлы и архивирует их
    """
    # Проверка исходной директории
    if not os.path.exists(source_dir):
        print(f"❌ Ошибка: Директория '{source_dir}' не существует!")
        return False
    
    if not os.path.isdir(source_dir):
        print(f"❌ Ошибка: '{source_dir}' не является директорией!")
        return False
    
    print(f"✓ Исходная директория: {source_dir}")
    
    # Создание директории для бэкапов
    if not os.path.exists(dest_dir):
        print(f"📁 Создаю директорию '{dest_dir}'...")
        os.makedirs(dest_dir)
    
    print(f"✓ Директория для архивов: {dest_dir}")
    
    # Поиск .log файлов
    log_pattern = os.path.join(source_dir, "*.log")
    log_files = glob.glob(log_pattern)
    
    if not log_files:
        print(f"⚠️  В директории '{source_dir}' не найдено .log файлов")
        return True
    
    print(f"✓ Найдено .log файлов: {len(log_files)}")
    
    # Генерация имени архива
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"logs_{timestamp}.tar.gz"
    archive_path = os.path.join(dest_dir, archive_name)
    
    print(f"📦 Имя архива: {archive_name}")
    
    # Подсчет общего размера
    total_size = sum(os.path.getsize(f) for f in log_files)
    
    # Создание архива
    try:
        with tarfile.open(archive_path, "w:gz") as tar:
            for log_file in log_files:
                arcname = os.path.basename(log_file)
                tar.add(log_file, arcname=arcname)
        
        print(f"\n✅ УСПЕШНО!")
        print(f"   Архив создан: {archive_path}")
        print(f"   Заархивировано файлов: {len(log_files)}")
        print(f"   Общий размер: {format_size(total_size)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при создании архива: {e}")
        return False


def format_size(size_bytes):
    """Форматирует размер в читаемый вид"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def main():
    parser = argparse.ArgumentParser(description='Сбор и архивирование лог-файлов')
    parser.add_argument('--source', '-s', required=True, help='Путь к директории с логами')
    parser.add_argument('--dest', '-d', required=True, help='Путь к директории для архивов')
    args = parser.parse_args()
    
    success = collect_logs(args.source, args.dest)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
    