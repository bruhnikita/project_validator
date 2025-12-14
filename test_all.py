#!/usr/bin/env python3
"""
Автоматизированные тесты для валидатора
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def run_test(test_name, command, expected_returncode=0):
    """Запуск одного теста"""
    print(f"\n{'='*60}")
    print(f"ТЕСТ: {test_name}")
    print(f"{'='*60}")
    
    try:
        # Устанавливаем кодировку для Windows
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        
        result = subprocess.run(
            command, 
            shell=True, 
            capture_output=True, 
            text=True,
            env=env,
            encoding='utf-8',
            errors='replace'  # Заменяем нечитаемые символы
        )
        
        if result.returncode == expected_returncode:
            print(f"[OK] ПРОЙДЕН")
            if result.stdout:
                # Обрезаем вывод для читаемости
                output = result.stdout.replace('🚀', '[СТАРТ]').replace('✅', '[OK]').replace('❌', '[ERROR]')
                print(f"Вывод:\n{output[:300]}...")
            return True
        else:
            print(f"[ERROR] НЕ ПРОЙДЕН (код: {result.returncode}, ожидался: {expected_returncode})")
            if result.stdout:
                stdout_clean = result.stdout.replace('\u274c', '[ERROR]')
                print(f"STDOUT:\n{stdout_clean[:500]}")
            if result.stderr:
                stderr_clean = result.stderr.replace('\u274c', '[ERROR]')
                print(f"STDERR:\n{stderr_clean[:500]}")
            return False
    except Exception as e:
        print(f"[ERROR] ОШИБКА ВЫПОЛНЕНИЯ: {e}")
        return False


def create_test_project(name, structure):
    """Создание тестового проекта"""
    project_dir = Path(name)
    if project_dir.exists():
        shutil.rmtree(project_dir)
    
    project_dir.mkdir()
    
    for item in structure:
        if item.endswith('/'):
            (project_dir / item).mkdir(parents=True)
        else:
            path = project_dir / item
            path.parent.mkdir(parents=True, exist_ok=True)
            
            if item == 'index.html':
                path.write_text('<html><body>Test</body></html>', encoding='utf-8')
            elif item == 'README.md':
                path.write_text('# Test Project', encoding='utf-8')
            elif item == 'css/style.css':
                path.write_text('body { color: black; }', encoding='utf-8')
            elif item == 'js/main.js':
                path.write_text('// Test script', encoding='utf-8')
            elif item == 'js/debug.js':
                path.write_text('// Debug script', encoding='utf-8')
            else:
                path.write_text('', encoding='utf-8')
    
    return project_dir


def test_correct_structure():
    """Тест корректной структуры проекта"""
    print("\n1. Тест корректного проекта:")
    project = create_test_project('test_good', [
        'css/',
        'js/',
        'images/',
        'includes/',
        'index.html',
        'README.md',
        'css/style.css'
    ])
    
    return run_test("Корректная структура", 
                    f'python src/project_lint.py --path {project}', 
                    expected_returncode=0)


def test_missing_css():
    """Тест отсутствия папки css"""
    print("\n2. Тест проекта без CSS папки:")
    project = create_test_project('test_no_css', [
        'js/',
        'images/',
        'includes/',
        'index.html',
        'README.md'
    ])
    
    return run_test("Отсутствует папка css", 
                    f'python src/project_lint.py --path {project}', 
                    expected_returncode=1)


def test_html_report():
    """Тест генерации HTML отчета"""
    print("\n3. Тест генерации отчета:")
    project = create_test_project('test_report', [
        'css/',
        'js/',
        'images/',
        'includes/',
        'index.html',
        'README.md',
        'css/style.css'
    ])
    
    return run_test("Генерация HTML отчета", 
                    f'python src/project_lint.py --path {project} --report --output test_report.html', 
                    expected_returncode=0)


def test_console_log():
    """Тест проверки console.log"""
    print("\n4. Тест console.log в main.js:")
    project = create_test_project('test_console', [
        'css/',
        'js/',
        'images/',
        'includes/',
        'index.html',
        'README.md',
        'css/style.css',
        'js/main.js'
    ])
    
    (project / 'js' / 'main.js').write_text('console.log("test");', encoding='utf-8')
    
    return run_test("Console.log в main.js", 
                    f'python src/project_lint.py --path {project}', 
                    expected_returncode=1)


def test_help_command():
    """Тест команды help"""
    print("\n5. Тест команды help:")
    return run_test("Команда help", 
                    'python src/project_lint.py --help', 
                    expected_returncode=0)


def test_unclosed_tags():
    """Тест незакрытых HTML тегов"""
    print("\n6. Тест незакрытых HTML тегов:")
    project = create_test_project('test_html', [
        'css/',
        'js/',
        'images/',
        'includes/',
        'README.md',
        'css/style.css',
        'index.html'
    ])
    
    (project / 'index.html').write_text(
        '<html><body><div><p>Незакрытый тег</body></html>',
        encoding='utf-8'
    )
    
    return run_test("Незакрытые HTML теги", 
                    f'python src/project_lint.py --path {project}', 
                    expected_returncode=1)


def test_unused_css():
    """Тест неиспользуемых CSS селекторов"""
    print("\n7. Тест неиспользуемых CSS селекторов:")
    project = create_test_project('test_css', [
        'css/',
        'js/',
        'images/',
        'includes/',
        'README.md',
        'index.html',
        'css/style.css'
    ])
    
    (project / 'index.html').write_text(
        '<html><body><div class="used">Test</div></body></html>',
        encoding='utf-8'
    )
    
    (project / 'css' / 'style.css').write_text(
        '.used { color: red; }\n.unused { color: blue; }',
        encoding='utf-8'
    )
    
    return run_test("Неиспользуемые CSS селекторы", 
                    f'python src/project_lint.py --path {project}', 
                    expected_returncode=0)  # Должны быть только предупреждения


def main():
    """Основная функция тестирования"""
    print("ЗАПУСК ПОЛНОЙ ПРОВЕРКИ ФУНКЦИОНАЛА")
    print("="*60)
    
    tests = [
        ("Корректная структура", test_correct_structure),
        ("Отсутствует CSS", test_missing_css),
        ("Генерация отчета", test_html_report),
        ("Console.log проверка", test_console_log),
        ("Команда help", test_help_command),
        ("Незакрытые HTML теги", test_unclosed_tags),
        ("Неиспользуемые CSS", test_unused_css),
    ]
    
    tests_passed = 0
    tests_failed = 0
    
    for test_name, test_func in tests:
        try:
            if test_func():
                tests_passed += 1
            else:
                tests_failed += 1
        except Exception as e:
            print(f"[ERROR] Тест '{test_name}' упал с ошибкой: {e}")
            tests_failed += 1
    
    # Очистка
    for dir_name in ['test_good', 'test_no_css', 'test_report', 
                     'test_console', 'test_html', 'test_css']:
        if Path(dir_name).exists():
            shutil.rmtree(dir_name)
    
    # Итоги
    print(f"\n{'='*60}")
    print("ИТОГИ ТЕСТИРОВАНИЯ")
    print(f"{'='*60}")
    print(f"[+] Пройдено: {tests_passed}")
    print(f"[-] Не пройдено: {tests_failed}")
    total = tests_passed + tests_failed
    if total > 0:
        print(f"[%] Успешность: {tests_passed/total*100:.1f}%")
    
    return tests_failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)