#!/usr/bin/env python3
"""
Простой установщик git hooks для Windows
"""

import os
import shutil
from pathlib import Path


def install_hooks():
    """Установка git hooks"""
    print("🔧 Установка git hooks...")
    
    # Находим корень git репозитория
    current = Path.cwd()
    git_root = None
    
    while current != current.parent:
        if (current / ".git").exists():
            git_root = current
            break
        current = current.parent
    
    if not git_root:
        print("❌ Git репозиторий не найден!")
        return False
    
    print(f"✅ Найден git репозиторий: {git_root}")
    
    # Путь к валидатору
    validator_path = Path(__file__).parent / "project_lint.py"
    if not validator_path.exists():
        print("❌ Файл валидатора не найден!")
        return False
    
    # Создаем директорию hooks
    hooks_dir = git_root / ".git" / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    
    # Копируем валидатор
    try:
        shutil.copy2(validator_path, hooks_dir / "project_lint.py")
        print("✅ Скрипт валидатора скопирован")
    except Exception as e:
        print(f"❌ Ошибка копирования: {e}")
        return False
    
    # Создаем pre-commit.bat для Windows
    hook_content = f'''@echo off
echo 🔍 Запуск валидации проекта...
python "{hooks_dir / 'project_lint.py'}" --path "{git_root}"
if %errorlevel% neq 0 (
    echo ❌ Валидация не пройдена!
    echo Используйте: git commit --no-verify чтобы пропустить
    exit 1
)
echo ✅ Валидация пройдена!
'''
    
    # Записываем hook
    hook_file = hooks_dir / "pre-commit.bat"
    try:
        hook_file.write_text(hook_content, encoding='utf-8')
        print("✅ Git hook создан")
    except Exception as e:
        print(f"❌ Ошибка создания hook: {e}")
        return False
    
    print("\n🎉 Установка завершена!")
    print("При каждом git commit будет запускаться валидация")
    return True


def uninstall_hooks():
    """Удаление hooks"""
    print("🗑️  Удаление hooks...")
    
    current = Path.cwd()
    git_root = None
    
    while current != current.parent:
        if (current / ".git").exists():
            git_root = current
            break
        current = current.parent
    
    if not git_root:
        print("❌ Git репозиторий не найден!")
        return False
    
    hooks_dir = git_root / ".git" / "hooks"
    
    # Удаляем файлы
    files_to_remove = ["pre-commit", "pre-commit.bat", "pre-commit.py", "project_lint.py"]
    removed = 0
    
    for file in files_to_remove:
        file_path = hooks_dir / file
        if file_path.exists():
            try:
                file_path.unlink()
                print(f"✅ Удален: {file}")
                removed += 1
            except Exception as e:
                print(f"❌ Ошибка удаления {file}: {e}")
    
    if removed > 0:
        print(f"\n✅ Удалено файлов: {removed}")
    else:
        print("ℹ️  Файлы не найдены")
    
    return True


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--uninstall":
        uninstall_hooks()
    elif len(sys.argv) > 1 and sys.argv[1] == "--help":
        print("Использование:")
        print("  python install_hooks.py          - Установить hooks")
        print("  python install_hooks.py --uninstall - Удалить hooks")
    else:
        install_hooks()