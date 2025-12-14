#!/usr/bin/env python3
"""
Валидатор веб-проектов
"""

import os
import sys
import re
import argparse
from pathlib import Path
from typing import List, Set
from html import escape
from datetime import datetime


def safe_print(text: str) -> None:
    """Безопасный вывод текста в Windows консоль"""
    try:
        # В Windows пробуем разные кодировки
        print(text)
    except UnicodeEncodeError:
        # Если есть проблемы с Unicode, заменяем эмодзи на текстовые аналоги
        text = text.replace('🚀', '[СТАРТ]')
        text = text.replace('📁', '[ПАПКИ]')
        text = text.replace('🔍', '[ПОИСК]')
        text = text.replace('🎨', '[CSS]')
        text = text.replace('⚡', '[JS]')
        text = text.replace('📊', '[ОТЧЕТ]')
        text = text.replace('✅', '[OK]')
        text = text.replace('❌', '[ERROR]')
        text = text.replace('⚠️', '[WARN]')
        text = text.replace('📋', '[ОТЧЕТ]')
        text = text.replace('📈', '[СТАТ]')
        text = text.replace('💡', '[ПОДСКАЗКА]')
        text = text.replace('⏱️', '[ВРЕМЯ]')
        text = text.replace('✓', '[+]')
        text = text.replace('✗', '[-]')
        text = text.replace('!', '[!]')
        print(text)


class ProjectValidator:
    """Основной класс для валидации веб-проектов"""
    
    REQUIRED_DIRS = ['css', 'js', 'images', 'includes']
    REQUIRED_FILES = ['index.html', 'README.md', 'css/style.css']
    
    def __init__(self, project_path: str = '.'):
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
        """Проверка структуры папок и файлов проекта"""
        self.stats['total_checks'] += 1
        
        for dir_name in self.REQUIRED_DIRS:
            dir_path = self.project_path / dir_name
            if not dir_path.exists():
                self.errors.append(f"Отсутствует обязательная папка: {dir_name}")
        
        for file_path in self.REQUIRED_FILES:
            full_path = self.project_path / file_path
            if not full_path.exists():
                self.errors.append(f"Отсутствует обязательный файл: {file_path}")
        
        return len(self.errors) == 0
    
    def validate_html(self, html_content: str, file_path: str) -> List[str]:
        """Валидация HTML контента на незакрытые теги"""
        html_errors = []
        self.stats['total_checks'] += 1
        
        patterns = [
            (r'<(div|span|p|section|article|header|footer|nav|ul|ol|li)(?!.*?\/>)[^>]*>(?!.*?<\/\1>)', 
             'Возможно незакрытый тег {tag}'),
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
        """Поиск неиспользуемых CSS селекторов"""
        css_warnings = []
        self.stats['total_checks'] += 1
        
        html_classes = set()
        html_ids = set()
        html_tags = set()
        
        for html_file in html_files:
            try:
                content = html_file.read_text(encoding='utf-8', errors='ignore')
                
                class_matches = re.findall(r'class=["\']([^"\']+)["\']', content)
                for match in class_matches:
                    for cls in match.split():
                        html_classes.add(cls)
                
                id_matches = re.findall(r'id=["\']([^"\']+)["\']', content)
                html_ids.update(id_matches)
                
                tag_matches = re.findall(r'<(\w+)[\s>]', content)
                html_tags.update(tag.lower() for tag in tag_matches if len(tag) < 20)
                
            except Exception as e:
                self.warnings.append(f"Ошибка чтения {html_file}: {str(e)}")
        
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
                    
                    is_used = self._is_selector_used(selector, html_classes, html_ids, html_tags)
                    
                    if not is_used and len(selector) < 100:
                        css_warnings.append(
                            f"CSS: {css_file}: Возможно неиспользуемый селектор: {selector}"
                        )
                        
            except Exception as e:
                self.warnings.append(f"Ошибка чтения CSS {css_file}: {str(e)}")
        
        return css_warnings
    
    def _is_selector_used(self, selector: str, html_classes: Set[str],
                         html_ids: Set[str], html_tags: Set[str]) -> bool:
        """Проверяет, используется ли CSS селектор в HTML"""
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
        """Проверка JS файлов на наличие console.log()"""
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
        """Запуск полной валидации проекта"""
        safe_print("[СТАРТ] Запуск валидации проекта...")
        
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
        
        # Проверка структуры
        safe_print("[ПАПКИ] Проверка структуры проекта...")
        self.validate_structure()
        
        # HTML файлы
        html_files = list(self.project_path.rglob('*.html'))
        self.stats['files_checked'] += len(html_files)
        
        safe_print("[ПОИСК] Валидация HTML файлов...")
        for html_file in html_files:
            try:
                content = html_file.read_text(encoding='utf-8', errors='ignore')
                rel_path = html_file.relative_to(self.project_path)
                html_errors = self.validate_html(content, str(rel_path))
                self.errors.extend(html_errors)
            except Exception as e:
                self.errors.append(f"Ошибка чтения {html_file}: {str(e)}")
        
        # CSS файлы
        css_files = list(self.project_path.rglob('*.css'))
        self.stats['files_checked'] += len(css_files)
        
        safe_print("[CSS] Проверка CSS селекторов...")
        if html_files and css_files:
            css_warnings = self.find_unused_css_selectors(html_files, css_files)
            self.warnings.extend(css_warnings)
        
        # JS файлы
        js_files = list(self.project_path.rglob('*.js'))
        self.stats['files_checked'] += len(js_files)
        
        safe_print("[JS] Проверка JS файлов...")
        if js_files:
            js_errors = self.check_console_logs(js_files)
            self.errors.extend(js_errors)
        
        self.stats['errors'] = len(self.errors)
        self.stats['warnings'] = len(self.warnings)
        self.stats['end_time'] = datetime.now()
        
        return len(self.errors) == 0
    
    def generate_report(self, output_file: str = 'validator.html') -> None:
        """Генерация HTML отчета"""
        safe_print(f"[ОТЧЕТ] Генерация отчета: {output_file}")
        
        status = "PASS" if len(self.errors) == 0 else "FAIL"
        status_symbol = "✅" if len(self.errors) == 0 else "❌"
        duration = self.stats['end_time'] - self.stats['start_time']
        
        # Для HTML оставляем эмодзи, они будут правильно отображаться в браузере
        html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Отчет валидации проекта</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }}
        .header {{ text-align: center; margin-bottom: 30px; }}
        .status {{ font-size: 24px; font-weight: bold; padding: 10px; border-radius: 5px; margin: 10px 0; }}
        .status.pass {{ background: #d4edda; color: #155724; }}
        .status.fail {{ background: #f8d7da; color: #721c24; }}
        .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
        .stat-box {{ background: #e9ecef; padding: 15px; border-radius: 5px; text-align: center; flex: 1; margin: 0 10px; }}
        .stat-number {{ font-size: 28px; font-weight: bold; }}
        .errors, .warnings {{ margin: 20px 0; }}
        .error-item {{ background: #f8d7da; padding: 10px; margin: 5px 0; border-left: 4px solid #dc3545; }}
        .warning-item {{ background: #fff3cd; padding: 10px; margin: 5px 0; border-left: 4px solid #ffc107; }}
        h2 {{ color: #333; border-bottom: 2px solid #ddd; padding-bottom: 5px; }}
        .timestamp {{ color: #666; font-size: 14px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Отчет валидации проекта</h1>
            <p class="timestamp">Проект: {self.project_path.name}</p>
            <p class="timestamp">Дата проверки: {self.stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p class="timestamp">Время выполнения: {duration.total_seconds():.2f} сек</p>
            <div class="status {'pass' if len(self.errors) == 0 else 'fail'}">
                {status_symbol} {status}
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
            {"".join(f'<div class="error-item">{escape(error)}</div>' for error in self.errors) if self.errors else '<p>✅ Ошибок не найдено</p>'}
        </div>
        
        <div class="warnings">
            <h2>⚠️ Предупреждения ({len(self.warnings)})</h2>
            {"".join(f'<div class="warning-item">{escape(warning)}</div>' for warning in self.warnings) if self.warnings else '<p>✅ Предупреждений нет</p>'}
        </div>
    </div>
</body>
</html>"""
        
        output_path = self.project_path / output_file
        output_path.write_text(html, encoding='utf-8')
        safe_print(f"[OK] Отчет сохранен: {output_path}")


def main() -> int:
    """Основная функция"""
    parser = argparse.ArgumentParser(description='Валидатор веб-проектов')
    parser.add_argument('--path', default='.', help='Путь к проекту')
    parser.add_argument('--report', action='store_true', help='Генерация HTML отчета')
    parser.add_argument('--output', default='validator.html', help='Имя файла отчета')
    
    args = parser.parse_args()
    
    try:
        validator = ProjectValidator(args.path)
        is_valid = validator.run_validation()
        
        safe_print("\n" + "="*50)
        safe_print("РЕЗУЛЬТАТЫ ВАЛИДАЦИИ")
        safe_print("="*50)
        
        if validator.errors:
            safe_print(f"\n[ERROR] Найдено ошибок: {len(validator.errors)}")
            for error in validator.errors[:5]:
                safe_print(f"  • {error}")
        
        if validator.warnings:
            safe_print(f"\n[WARN] Найдено предупреждений: {len(validator.warnings)}")
            for warning in validator.warnings[:5]:
                safe_print(f"  • {warning}")
        
        safe_print(f"\n[СТАТ] Статистика:")
        safe_print(f"  [+] Всего проверок: {validator.stats['total_checks']}")
        safe_print(f"  [+] Проверено файлов: {validator.stats['files_checked']}")
        safe_print(f"  [-] Ошибок: {validator.stats['errors']}")
        safe_print(f"  [!] Предупреждений: {validator.stats['warnings']}")
        
        if args.report:
            validator.generate_report(args.output)
        
        if is_valid:
            safe_print("\n[OK] Проект прошел валидацию!")
            return 0
        else:
            safe_print("\n[ERROR] Проект не прошел валидацию!")
            return 1
            
    except FileNotFoundError as e:
        safe_print(f"[ERROR] Ошибка: {e}")
        return 1
    except Exception as e:
        safe_print(f"[ERROR] Неожиданная ошибка: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())