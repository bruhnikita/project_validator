#!/usr/bin/env python3
"""
@mainpage Валидатор веб-проектов
@section overview Обзор
Кроссплатформенный валидатор для проверки структуры и качества веб-проектов.
Интегрируется с Git через pre-commit hooks.

@section features Возможности
- Проверка структуры папок и файлов
- Валидация HTML на незакрытые теги
- Поиск неиспользуемых CSS селекторов
- Проверка JS файлов на console.log()
- Генерация HTML отчетов
- Интеграция с Git

@author Ваше Имя
@version 2.0.0
@date Декабрь 2024
"""

import os
import sys
import re
import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple, Set, Optional, Any
from html import escape
from datetime import datetime
import subprocess


class ProjectValidator:
    """
    @brief Основной класс для валидации веб-проектов.
    
    @details
    Класс предоставляет методы для проверки различных аспектов веб-проекта:
    структуры, HTML, CSS и JavaScript файлов.
    
    @note Все проверки выполняются с использованием только стандартной библиотеки Python.
    
    @see install_hooks.py для установки Git hooks
    """
    
    REQUIRED_DIRS = ['css', 'js', 'images', 'includes']
    REQUIRED_FILES = ['index.html', 'README.md', 'css/style.css']
    
    def __init__(self, project_path: str = '.'):
        """
        @brief Конструктор класса ProjectValidator.
        
        @param project_path Путь к проекту для проверки
        """
        self.project_path = Path(project_path).resolve()
        if not self.project_path.exists():
            raise FileNotFoundError(f"Путь не найден: {project_path}")
            
        self.errors = []
        self.warnings = []
        self.stats = {
            'total_checks': 0,
            'errors': 0,
            'warnings': 0,
            'files_checked': 0,
            'start_time': datetime.now(),
            'end_time': None
        }
    
    def validate_structure(self) -> bool:
        """Проверка структуры папок и файлов проекта."""
        self.stats['total_checks'] += 1
        
        # Проверка обязательных папок
        for dir_name in self.REQUIRED_DIRS:
            dir_path = self.project_path / dir_name
            if not dir_path.exists():
                self.errors.append(f"Отсутствует обязательная папка: {dir_name}")
            elif not dir_path.is_dir():
                self.errors.append(f"{dir_name} не является папкой")
        
        # Проверка обязательных файлов
        for file_path in self.REQUIRED_FILES:
            full_path = self.project_path / file_path
            if not full_path.exists():
                self.errors.append(f"Отсутствует обязательный файл: {file_path}")
            elif not full_path.is_file():
                self.errors.append(f"{file_path} не является файлом")
        
        return len(self.errors) == 0
    
    def validate_html(self, html_content: str, file_path: str) -> List[str]:
        """Валидация HTML контента на незакрытые теги."""
        html_errors = []
        self.stats['total_checks'] += 1
        
        patterns = [
            (r'<(div|span|p|section|article|header|footer|nav|ul|ol|li)(?!.*?\/>)[^>]*>(?!.*?<\/\1>)', 
             'Возможно незакрытый тег {tag}'),
            (r'<(a|button|form|textarea)[^>]*>(?!.*?<\/\1>)', 
             'Тег {tag} должен быть закрыт'),
        ]
        
        lines = html_content.split('\n')
        for line_num, line in enumerate(lines, 1):
            for pattern, message in patterns:
                matches = re.finditer(pattern, line, re.IGNORECASE)
                for match in matches:
                    tag = match.group(1)
                    html_errors.append(
                        f"HTML: {file_path}:{line_num}: {message.format(tag=tag)}"
                    )
        
        return html_errors
    
    def find_unused_css_selectors(self, html_files: List[Path], 
                                 css_files: List[Path]) -> List[str]:
        """Поиск неиспользуемых CSS селекторов в проекте."""
        css_warnings = []
        self.stats['total_checks'] += 1
        
        # Собираем все классы и ID из HTML
        html_classes = set()
        html_ids = set()
        html_tags = set()
        
        for html_file in html_files:
            try:
                content = html_file.read_text(encoding='utf-8', errors='ignore')
                
                # Ищем классы
                class_matches = re.findall(r'class=["\']([^"\']+)["\']', content)
                for match in class_matches:
                    for cls in match.split():
                        html_classes.add(cls)
                
                # Ищем ID
                id_matches = re.findall(r'id=["\']([^"\']+)["\']', content)
                html_ids.update(id_matches)
                
                # Ищем теги
                tag_matches = re.findall(r'<(\w+)[\s>]', content)
                html_tags.update(tag.lower() for tag in tag_matches 
                               if len(tag) < 20)
                
            except Exception as e:
                self.warnings.append(f"Ошибка чтения {html_file}: {str(e)}")
        
        # Проверяем CSS селекторы
        for css_file in css_files:
            try:
                css_content = css_file.read_text(encoding='utf-8', errors='ignore')
                css_content = re.sub(r'/\*.*?\*/', '', css_content, flags=re.DOTALL)
                
                selector_pattern = r'([^{]+)\{'
                selectors = re.findall(selector_pattern, css_content)
                
                for selector in selectors:
                    selector = selector.strip()
                    if not selector:
                        continue
                    
                    is_used = self._is_selector_used(selector, html_classes, 
                                                    html_ids, html_tags)
                    
                    if not is_used and len(selector) < 100:
                        css_warnings.append(
                            f"CSS: {css_file}: Возможно неиспользуемый селектор: {selector}"
                        )
                        
            except Exception as e:
                self.warnings.append(f"Ошибка чтения CSS {css_file}: {str(e)}")
        
        return css_warnings
    
    def _is_selector_used(self, selector: str, html_classes: Set[str],
                         html_ids: Set[str], html_tags: Set[str]) -> bool:
        """Проверяет, используется ли CSS селектор в HTML."""
        if selector in html_tags:
            return True
        
        if selector.startswith('.'):
            class_name = selector[1:].split(':')[0].split('[')[0]
            if class_name in html_classes:
                return True
        
        elif selector.startswith('#'):
            id_name = selector[1:].split(':')[0].split('[')[0]
            if id_name in html_ids:
                return True
        
        classes_in_selector = re.findall(r'\.(\w+)', selector)
        for cls in classes_in_selector:
            if cls in html_classes:
                return True
        
        ids_in_selector = re.findall(r'#(\w+)', selector)
        for id_name in ids_in_selector:
            if id_name in html_ids:
                return True
        
        return False
    
    def check_console_logs(self, js_files: List[Path]) -> List[str]:
        """Проверка JS файлов на наличие console.log()."""
        js_errors = []
        self.stats['total_checks'] += 1
        
        for js_file in js_files:
            try:
                content = js_file.read_text(encoding='utf-8', errors='ignore')
                is_debug_file = js_file.name == 'debug.js'
                
                lines = content.split('\n')
                for line_num, line in enumerate(lines, 1):
                    if 'console.log' in line:
                        stripped = line.strip()
                        if stripped.startswith(('//', '/*', '*')):
                            continue
                        
                        if not is_debug_file:
                            js_errors.append(
                                f"JS: {js_file}:{line_num}: Найден console.log() "
                                f"(допустим только в debug.js)"
                            )
                
            except Exception as e:
                self.warnings.append(f"Ошибка чтения JS {js_file}: {str(e)}")
        
        return js_errors
    
    def run_validation(self) -> bool:
        """Запуск полной валидации проекта."""
        print("🚀 Запуск валидации проекта...")
        
        # Сбрасываем состояние
        self.errors.clear()
        self.warnings.clear()
        self.stats = {
            'total_checks': 0,
            'errors': 0,
            'warnings': 0,
            'files_checked': 0,
            'start_time': datetime.now(),
            'end_time': None
        }
        
        # 1. Проверка структуры
        print("📁 Проверка структуры проекта...")
        self.validate_structure()
        
        # 2. HTML файлы
        html_files = list(self.project_path.rglob('*.html'))
        self.stats['files_checked'] += len(html_files)
        
        print("🔍 Валидация HTML файлов...")
        for html_file in html_files:
            try:
                content = html_file.read_text(encoding='utf-8', errors='ignore')
                rel_path = html_file.relative_to(self.project_path)
                html_errors = self.validate_html(content, str(rel_path))
                self.errors.extend(html_errors)
            except Exception as e:
                self.errors.append(f"Ошибка чтения {html_file}: {str(e)}")
        
        # 3. CSS файлы
        css_files = list(self.project_path.rglob('*.css'))
        self.stats['files_checked'] += len(css_files)
        
        print("🎨 Проверка CSS селекторов...")
        if html_files and css_files:
            css_warnings = self.find_unused_css_selectors(html_files, css_files)
            self.warnings.extend(css_warnings)
        
        # 4. JS файлы
        js_files = list(self.project_path.rglob('*.js'))
        self.stats['files_checked'] += len(js_files)
        
        print("⚡ Проверка JS файлов...")
        if js_files:
            js_errors = self.check_console_logs(js_files)
            self.errors.extend(js_errors)
        
        # Обновляем статистику
        self.stats['errors'] = len(self.errors)
        self.stats['warnings'] = len(self.warnings)
        self.stats['end_time'] = datetime.now()
        
        return len(self.errors) == 0
    
    def generate_report(self, output_file: str = 'validator.html') -> None:
        """Генерация HTML отчета о валидации."""
        print(f"📊 Генерация отчета: {output_file}")
        
        total_issues = len(self.errors) + len(self.warnings)
        status = "✅ PASS" if len(self.errors) == 0 else "❌ FAIL"
        duration = self.stats['end_time'] - self.stats['start_time']
        
        html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Отчет валидации проекта</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 0 20px rgba(0,0,0,0.1); }}
        .header {{ text-align: center; margin-bottom: 30px; }}
        .status {{ font-size: 24px; font-weight: bold; padding: 15px; border-radius: 5px; margin: 10px 0; }}
        .status.pass {{ background: #d4edda; color: #155724; }}
        .status.fail {{ background: #f8d7da; color: #721c24; }}
        .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
        .stat-box {{ background: #e9ecef; padding: 20px; border-radius: 5px; text-align: center; flex: 1; margin: 0 10px; }}
        .stat-number {{ font-size: 32px; font-weight: bold; }}
        .errors, .warnings {{ margin: 30px 0; }}
        .error-item {{ background: #f8d7da; padding: 15px; margin: 10px 0; border-left: 5px solid #dc3545; }}
        .warning-item {{ background: #fff3cd; padding: 15px; margin: 10px 0; border-left: 5px solid #ffc107; }}
        h2 {{ color: #333; border-bottom: 2px solid #ddd; padding-bottom: 10px; }}
        .timestamp {{ color: #666; font-size: 14px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Отчет валидации проекта</h1>
            <p class="timestamp">Проект: {self.project_path.name}</p>
            <p class="timestamp">Дата проверки: {self.stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p class="timestamp">Время выполнения: {duration.total_seconds():.2f} секунд</p>
            <div class="status {'pass' if len(self.errors) == 0 else 'fail'}">
                {status}
            </div>
        </div>
        
        <div class="stats">
            <div class="stat-box">
                <div class="stat-number">{self.stats['total_checks']}</div>
                <div>Всего проверок</div>
            </div>
            <div class="stat-box">
                <div class="stat-number" style="color: #dc3545;">{len(self.errors)}</div>
                <div>Ошибок</div>
            </div>
            <div class="stat-box">
                <div class="stat-number" style="color: #ffc107;">{len(self.warnings)}</div>
                <div>Предупреждений</div>
            </div>
            <div class="stat-box">
                <div class="stat-number">{self.stats['files_checked']}</div>
                <div>Проверено файлов</div>
            </div>
        </div>
        
        <div class="errors">
            <h2>❌ Ошибки ({len(self.errors)})</h2>
            {"".join(f'<div class="error-item">{escape(error)}</div>' for error in self.errors) if self.errors else '<p>Ошибок не найдено ✅</p>'}
        </div>
        
        <div class="warnings">
            <h2>⚠️ Предупреждения ({len(self.warnings)})</h2>
            {"".join(f'<div class="warning-item">{escape(warning)}</div>' for warning in self.warnings) if self.warnings else '<p>Предупреждений нет ✅</p>'}
        </div>
    </div>
</body>
</html>"""
        
        output_path = self.project_path / output_file
        output_path.write_text(html, encoding='utf-8')
        print(f"✅ Отчет сохранен: {output_path}")


def main() -> int:
    """Основная функция запуска валидатора."""
    parser = argparse.ArgumentParser(
        description='Валидатор веб-проектов - проверка структуры и качества',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('--path', default='.', help='Путь к проекту для проверки')
    parser.add_argument('--report', action='store_true', help='Генерация HTML отчета')
    parser.add_argument('--output', default='validator.html', help='Имя файла для отчета')
    
    args = parser.parse_args()
    
    try:
        validator = ProjectValidator(args.path)
        is_valid = validator.run_validation()
        
        print("\n" + "="*50)
        print("📊 РЕЗУЛЬТАТЫ ВАЛИДАЦИИ")
        print("="*50)
        
        if validator.errors:
            print(f"\n❌ Найдено ошибок: {len(validator.errors)}")
            for error in validator.errors[:5]:
                print(f"  • {error}")
            if len(validator.errors) > 5:
                print(f"  ... и еще {len(validator.errors) - 5} ошибок")
        
        if validator.warnings:
            print(f"\n⚠️  Найдено предупреждений: {len(validator.warnings)}")
            for warning in validator.warnings[:5]:
                print(f"  • {warning}")
            if len(validator.warnings) > 5:
                print(f"  ... и еще {len(validator.warnings) - 5} предупреждений")
        
        print(f"\n📈 Статистика:")
        print(f"  • Всего проверок: {validator.stats['total_checks']}")
        print(f"  • Проверено файлов: {validator.stats['files_checked']}")
        print(f"  • Ошибок: {validator.stats['errors']}")
        print(f"  • Предупреждений: {validator.stats['warnings']}")
        
        if args.report:
            validator.generate_report(args.output)
        
        if is_valid:
            print("\n✅ Проект прошел валидацию!")
            return 0
        else:
            print("\n❌ Проект не прошел валидацию!")
            return 1
            
    except FileNotFoundError as e:
        print(f"❌ Ошибка: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())