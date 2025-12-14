#!/usr/bin/env python3
"""
Генератор документации Doxygen в PDF формате
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from datetime import datetime


class DocumentationGenerator:
    """Класс для генерации документации Doxygen в PDF"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.docs_dir = self.project_root / "docs"
        self.doxyfile = self.docs_dir / "Doxyfile"
        
    def check_dependencies(self) -> bool:
        """Проверка наличия необходимых зависимостей"""
        print("🔍 Проверка зависимостей...")
        
        required_cmds = ['doxygen', 'dot', 'pdflatex', 'makeindex']
        missing = []
        
        for cmd in required_cmds:
            try:
                subprocess.run([cmd, '--version'], 
                             stdout=subprocess.DEVNULL, 
                             stderr=subprocess.DEVNULL)
                print(f"  ✓ {cmd}")
            except FileNotFoundError:
                missing.append(cmd)
                print(f"  ✗ {cmd}")
        
        if missing:
            print(f"\n❌ Отсутствуют зависимости: {', '.join(missing)}")
            print("\n📦 Установите зависимости:")
            print("  Ubuntu/Debian: sudo apt-get install doxygen graphviz texlive texlive-lang-cyrillic")
            print("  macOS: brew install doxygen graphviz texlive")
            print("  Windows: Установите MikTeX и Doxygen")
            return False
        
        return True
    
    def generate_doxygen(self) -> bool:
        """Генерация документации через Doxygen"""
        print("\n📄 Генерация документации Doxygen...")
        
        if not self.doxyfile.exists():
            print(f"❌ Файл Doxyfile не найден: {self.doxyfile}")
            return False
        
        try:
            self.docs_dir.mkdir(exist_ok=True)
            
            result = subprocess.run(
                ['doxygen', str(self.doxyfile)],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print(f"❌ Ошибка генерации Doxygen:")
                print(result.stderr)
                return False
            
            print("✅ Doxygen документация сгенерирована")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка при генерации документации: {e}")
            return False
    
    def generate_pdf(self) -> bool:
        """Генерация PDF из LaTeX"""
        print("\n📊 Генерация PDF документации...")
        
        latex_dir = self.docs_dir / "latex"
        if not latex_dir.exists():
            print(f"❌ LaTeX директория не найдена: {latex_dir}")
            return False
        
        try:
            original_dir = os.getcwd()
            os.chdir(latex_dir)
            
            print("  Компиляция LaTeX...")
            commands = [
                ['pdflatex', 'refman.tex'],
                ['makeindex', 'refman.idx'],
                ['pdflatex', 'refman.tex'],
                ['pdflatex', 'refman.tex']
            ]
            
            for cmd in commands:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True
                )
                if result.returncode != 0:
                    print(f"❌ Ошибка при выполнении {' '.join(cmd)}:")
                    print(result.stderr[:500])
                    os.chdir(original_dir)
                    return False
            
            os.chdir(original_dir)
            
            pdf_source = latex_dir / "refman.pdf"
            pdf_dest = self.docs_dir / f"Валидатор_веб-проектов_v2.0_{datetime.now().strftime('%Y%m%d')}.pdf"
            
            if pdf_source.exists():
                shutil.copy2(pdf_source, pdf_dest)
                print(f"✅ PDF сгенерирован: {pdf_dest}")
                return True
            else:
                print("❌ PDF файл не найден после компиляции")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка при генерации PDF: {e}")
            return False
        finally:
            if 'original_dir' in locals():
                os.chdir(original_dir)
    
    def generate_html_report(self) -> bool:
        """Генерация HTML отчета о документации"""
        print("\n🌐 Создание HTML отчета...")
        
        try:
            html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Отчет документации валидатора</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 0 20px rgba(0,0,0,0.1); }}
        .header {{ text-align: center; margin-bottom: 40px; }}
        .status {{ font-size: 24px; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .status.success {{ background: #d4edda; color: #155724; }}
        .links {{ display: flex; flex-wrap: wrap; gap: 20px; margin: 30px 0; }}
        .link-card {{ flex: 1; min-width: 250px; background: #e9ecef; padding: 20px; border-radius: 8px; text-align: center; }}
        .link-card h3 {{ margin-top: 0; }}
        .timestamp {{ color: #666; font-size: 14px; margin-top: 30px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 Документация валидатора веб-проектов</h1>
            <p>Версия 2.0.0</p>
            <div class="status success">
                ✅ Документация успешно сгенерирована
            </div>
        </div>
        
        <div class="links">
            <div class="link-card">
                <h3>📄 PDF документация</h3>
                <p>Полная техническая документация в формате PDF</p>
                <p><a href="Валидатор_веб-проектов_v2.0_{datetime.now().strftime('%Y%m%d')}.pdf">Скачать PDF</a></p>
            </div>
            
            <div class="link-card">
                <h3>🌐 HTML документация</h3>
                <p>Интерактивная документация в браузере</p>
                <p><a href="html/index.html">Открыть HTML</a></p>
            </div>
        </div>
        
        <h2>📊 Статистика документации</h2>
        <ul>
            <li>Дата генерации: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
            <li>Формат: PDF и HTML</li>
            <li>Язык: Русский</li>
            <li>Версия: 2.0.0</li>
        </ul>
        
        <div class="timestamp">
            Сгенерировано автоматически системой документации
        </div>
    </div>
</body>
</html>"""
            
            report_file = self.docs_dir / "index.html"
            report_file.write_text(html_content, encoding='utf-8')
            print(f"✅ HTML отчет создан: {report_file}")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка создания HTML отчета: {e}")
            return False
    
    def run(self) -> bool:
        """Основной метод запуска генерации"""
        print("="*60)
        print("🚀 Генератор документации Doxygen PDF")
        print("="*60)
        
        if not self.check_dependencies():
            return False
        
        if not self.generate_doxygen():
            return False
        
        if not self.generate_pdf():
            return False
        
        self.generate_html_report()
        
        print("\n" + "="*60)
        print("🎉 Документация успешно сгенерирована!")
        print("="*60)
        print("\n📁 Сгенерированные файлы:")
        print(f"  PDF: docs/Валидатор_веб-проектов_v2.0_{datetime.now().strftime('%Y%m%d')}.pdf")
        print("  HTML: docs/html/index.html")
        print("  Отчет: docs/index.html")
        
        return True


def main():
    """Точка входа"""
    generator = DocumentationGenerator()
    
    import argparse
    parser = argparse.ArgumentParser(description='Генератор документации Doxygen PDF')
    parser.add_argument('--check-only', action='store_true', help='Только проверка зависимостей')
    parser.add_argument('--no-pdf', action='store_true', help='Не генерировать PDF')
    
    args = parser.parse_args()
    
    if args.check_only:
        generator.check_dependencies()
        sys.exit(0)
    
    success = generator.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()