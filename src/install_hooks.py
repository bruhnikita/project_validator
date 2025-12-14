#!/usr/bin/env python3
"""
Установщик git hooks для валидатора проектов
"""

import os
import sys
import shutil
import stat
from pathlib import Path
from typing import Optional  # Добавьте этот импорт


class HookInstaller:
    """Класс для установки git hooks"""
    
    def __init__(self):
        self.current_dir = Path(__file__).parent.parent
        self.validator_script = self.current_dir / "src" / "project_lint.py"
        
    def find_git_root(self, start_path: Path = None) -> Optional[Path]:
        """Поиск корневой директории git репозитория"""
        if start_path is None:
            start_path = self.current_dir
        
        current = start_path.resolve()
        
        while current != current.parent:
            git_dir = current / ".git"
            if git_dir.exists() and git_dir.is_dir():
                return current
            current = current.parent
        
        return None
    
    def create_pre_commit_hook(self, hooks_dir: Path) -> str:
        """Создание pre-commit hook"""
        validator_path = self.validator_script.resolve()
        
        hook_content = f'''#!/usr/bin/env bash
#
# Pre-commit hook для валидации веб-проекта
#

echo "🔍 Запуск валидации проекта..."

# Получаем путь к корню репозитория
REPO_ROOT="${{GIT_DIR%/.git}}"
if [ -z "$REPO_ROOT" ]; then
    REPO_ROOT="$(pwd)"
fi

# Запускаем валидатор
python3 "{validator_path}" --path "$REPO_ROOT"

# Проверяем результат
RESULT=$?
if [ $RESULT -ne 0 ]; then
    echo ""
    echo "❌ Валидация не пройдена!"
    echo "Для генерации отчета запустите: python3 project_lint.py --report"
    echo ""
    echo "Чтобы пропустить проверку (не рекомендуется):"
    echo "  git commit --no-verify"
    echo ""
    exit 1
fi

echo "✅ Валидация пройдена успешно!"
exit 0
'''
        
        # Версия для Windows
        windows_hook = f'''@echo off
echo 🔍 Запуск валидации проекта...

REM Получаем путь к корню репозитория
for %%I in (.) do set REPO_ROOT=%%~dpI
set REPO_ROOT=%REPO_ROOT:~0,-1%

REM Запускаем валидатор
python "{validator_path}" --path "%REPO_ROOT%"

REM Проверяем результат
if errorlevel 1 (
    echo.
    echo ❌ Валидация не пройдена!
    echo Для генерации отчета запустите: python project_lint.py --report
    echo.
    echo Чтобы пропустить проверку ^(не рекомендуется^):
    echo   git commit --no-verify
    echo.
    exit /b 1
)

echo ✅ Валидация пройдена успешно!
exit /b 0
'''
        
        return windows_hook if os.name == 'nt' else hook_content
    
    def install_hooks(self) -> bool:
        """Установка git hooks"""
        print("🔧 Установка git hooks...")
        
        git_root = self.find_git_root()
        
        if not git_root:
            print("❌ Git репозиторий не найден!")
            print("Запустите скрипт из директории git репозитория")
            return False
        
        print(f"📁 Найден git репозиторий: {git_root}")
        
        if not self.validator_script.exists():
            print(f"❌ Файл валидатора не найден: {self.validator_script}")
            return False
        
        hooks_dir = git_root / ".git" / "hooks"
        hooks_dir.mkdir(parents=True, exist_ok=True)
        
        # Копируем валидатор
        target_validator = hooks_dir / "project_lint.py"
        try:
            shutil.copy2(self.validator_script, target_validator)
            print(f"✅ Скрипт валидатора скопирован: {target_validator}")
        except Exception as e:
            print(f"❌ Ошибка копирования валидатора: {e}")
            return False
        
        # Создаем pre-commit hook
        is_windows = os.name == 'nt'
        hook_extension = "bat" if is_windows else ""
        pre_commit_hook = hooks_dir / f"pre-commit{hook_extension}"
        
        hook_content = self.create_pre_commit_hook(hooks_dir)
        
        try:
            pre_commit_hook.write_text(hook_content, encoding='utf-8')
            
            if not is_windows:
                # На Unix-системах устанавливаем права на выполнение
                pre_commit_hook.chmod(pre_commit_hook.stat().st_mode | stat.S_IEXEC)
            
            print(f"✅ Pre-commit hook создан: {pre_commit_hook}")
            
            print("\n🎉 Установка завершена успешно!")
            print("\n📋 Хук будет запускаться при каждой попытке коммита:")
            print("  1. Проверка структуры проекта")
            print("  2. Валидация HTML")
            print("  3. Проверка CSS селекторов")
            print("  4. Проверка JS файлов")
            print("\n⚠️  При обнаружении ошибок коммит будет отменен")
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка создания hook: {e}")
            return False
    
    def uninstall_hooks(self) -> bool:
        """Удаление установленных hooks"""
        print("🗑️  Удаление git hooks...")
        
        git_root = self.find_git_root()
        if not git_root:
            print("❌ Git репозиторий не найден!")
            return False
        
        hooks_dir = git_root / ".git" / "hooks"
        
        files_to_remove = [
            hooks_dir / "pre-commit",
            hooks_dir / "pre-commit.bat",
            hooks_dir / "pre-commit.py",
            hooks_dir / "project_lint.py"
        ]
        
        removed = 0
        for file_path in files_to_remove:
            if file_path.exists():
                try:
                    file_path.unlink()
                    print(f"✅ Удален: {file_path}")
                    removed += 1
                except Exception as e:
                    print(f"❌ Ошибка удаления {file_path}: {e}")
        
        if removed > 0:
            print(f"\n🎉 Удалено файлов: {removed}")
            return True
        else:
            print("ℹ️  Файлы для удаления не найдены")
            return False


def main():
    """Основная функция установщика"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Установщик git hooks для валидатора')
    parser.add_argument('--uninstall', action='store_true', help='Удалить установленные hooks')
    parser.add_argument('--reinstall', action='store_true', help='Переустановить hooks')
    
    args = parser.parse_args()
    
    installer = HookInstaller()
    
    if args.uninstall:
        installer.uninstall_hooks()
    elif args.reinstall:
        print("♻️  Переустановка hooks...")
        installer.uninstall_hooks()
        print("-" * 40)
        installer.install_hooks()
    else:
        installer.install_hooks()


if __name__ == "__main__":
    main()