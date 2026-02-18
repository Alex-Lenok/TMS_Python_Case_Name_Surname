#!/usr/bin/env python3
"""
Log Manager - Управление логами и архивами с помощью ООП
Задание 2: Ротация логов и очистка старых архивов
"""

import os
import sys
import tarfile
import argparse
import glob
from datetime import datetime


class LogManager:
    """Класс для управления сбором, архивированием и очисткой логов"""
    
    def __init__(self, source_dir, dest_dir, retention_days=30):
        """
        Инициализация LogManager
        
        Args:
            source_dir: Директория с .log файлами
            dest_dir: Директория для хранения архивов
            retention_days: Количество дней хранения архивов (по умолчанию 30)
        """
        self.source_dir = source_dir
        self.dest_dir = dest_dir
        self.retention_days = retention_days
    
    def collect_logs(self):
        """
        Собрать и заархивировать все .log файлы из исходной директории
        
        Returns:
            bool: True если успешно, False если ошибка
        """
        # Проверка исходной директории
        if not os.path.exists(self.source_dir):
            print(f"❌ Ошибка: Директория '{self.source_dir}' не существует!")
            return False
        
        if not os.path.isdir(self.source_dir):
            print(f"❌ Ошибка: '{self.source_dir}' не является директорией!")
            return False
        
        print(f"✓ Исходная директория: {self.source_dir}")
        
        # Создание директории для бэкапов
        if not os.path.exists(self.dest_dir):
            print(f"📁 Создаю директорию '{self.dest_dir}'...")
            os.makedirs(self.dest_dir)
        
        print(f"✓ Директория для архивов: {self.dest_dir}")
        
        # Поиск .log файлов
        log_pattern = os.path.join(self.source_dir, "*.log")
        log_files = glob.glob(log_pattern)
        
        if not log_files:
            print(f"⚠️  В директории '{self.source_dir}' не найдено .log файлов")
            return True
        
        print(f"✓ Найдено .log файлов: {len(log_files)}")
        
        # Генерация имени архива
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"logs_{timestamp}.tar.gz"
        archive_path = os.path.join(self.dest_dir, archive_name)
        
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
            print(f"   Общий размер: {self._format_size(total_size)}")
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка при создании архива: {e}")
            return False
    
    def cleanup_old_archives(self):
        """
        Удалить архивы старше retention_days
        
        Returns:
            bool: True если успешно, False если ошибка
        """
        print(f"\n🧹 Очистка старых архивов (старше {self.retention_days} дней)...")
        
        # Проверка директории с архивами
        if not os.path.exists(self.dest_dir):
            print(f"⚠️  Директория '{self.dest_dir}' не существует")
            return True
        
        # Поиск всех архивов
        archive_pattern = os.path.join(self.dest_dir, "logs_*.tar.gz")
        archives = glob.glob(archive_pattern)
        
        if not archives:
            print("ℹ️  Архивы не найдены")
            return True
        
        print(f"✓ Найдено архивов: {len(archives)}")
        
        current_time = datetime.now().timestamp()
        retention_seconds = self.retention_days * 24 * 60 * 60
        
        deleted_count = 0
        freed_space = 0
        
        for archive in archives:
            # Получаем время модификации файла
            file_mtime = os.path.getmtime(archive)
            file_age_seconds = current_time - file_mtime
            file_age_days = file_age_seconds / (24 * 60 * 60)
            
            # Проверяем, старше ли файл периода хранения
            if file_age_seconds > retention_seconds:
                file_size = os.path.getsize(archive)
                os.remove(archive)
                deleted_count += 1
                freed_space += file_size
                print(f"   🗑️  Удален: {os.path.basename(archive)} (возраст: {file_age_days:.1f} дней)")
            else:
                print(f"   ✓ Сохранен: {os.path.basename(archive)} (возраст: {file_age_days:.1f} дней)")
        
        print(f"\n✅ Очистка завершена!")
        print(f"   Удалено архивов: {deleted_count}")
        print(f"   Освобождено места: {self._format_size(freed_space)}")
        
        return True
    
    def _format_size(self, size_bytes):
        """Форматирует размер в читаемый вид"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"


def main():
    parser = argparse.ArgumentParser(description='Log Manager - Управление логами и архивами')
    parser.add_argument('--source', '-s', required=True, help='Путь к директории с логами')
    parser.add_argument('--dest', '-d', required=True, help='Путь к директории для архивов')
    parser.add_argument('--retention', '-r', type=int, default=30, help='Количество дней хранения (по умолчанию: 30)')
    parser.add_argument('--cleanup-only', action='store_true', help='Только очистка старых архивов')
    
    args = parser.parse_args()
    
    # Создаем экземпляр LogManager
    log_manager = LogManager(
        source_dir=args.source,
        dest_dir=args.dest,
        retention_days=args.retention
    )
    
    # Выполняем операции
    if not args.cleanup_only:
        print("=" * 60)
        print("СБОР ЛОГОВ")
        print("=" * 60)
        success = log_manager.collect_logs()
    else:
        success = True
    
    if success:
        print("\n" + "=" * 60)
        print("ОЧИСТКА СТАРЫХ АРХИВОВ")
        print("=" * 60)
        log_manager.cleanup_old_archives()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
    