📋 Валидатор веб-проектов
Кроссплатформенный инструмент для автоматической проверки структуры и качества веб-проектов. Интегрируется с Git для предварительной проверки перед коммитом.

https://img.shields.io/badge/python-3.6%252B-blue
https://img.shields.io/badge/license-MIT-green
https://img.shields.io/badge/dependencies-none-brightgreen

✨ Возможности
✅ Проверка структуры
Обязательные папки: css/, js/, images/, includes/

Обязательные файлы: index.html, README.md, css/style.css

Автоматическое обнаружение отсутствующих элементов

🔍 Валидация HTML
Поиск незакрытых тегов (<div>, <p>, <span>, <section> и др.)

Проверка базовой структуры документа

Указание точных строк с ошибками

🎨 Анализ CSS
Обнаружение неиспользуемых селекторов (классов, ID)

Сопоставление селекторов с HTML-элементами

Показывает потенциально "мертвый" код

⚡ Проверка JavaScript
Контроль console.log() (разрешен только в debug.js)

Проверка всех JS файлов в проекте

Игнорирование закомментированного кода

🔗 Интеграция с Git
Автоматический запуск при git commit

Блокировка коммитов с ошибками

Возможность пропуска проверки при необходимости

Работает на Windows и Linux

📊 Отчетность
Генерация HTML отчетов с результатами проверки

Подробная статистика (проверки, ошибки, предупреждения)

Визуальное представление результатов

📚 Документация
Автоматическая генерация документации (HTML/PDF)

Подробное описание API и классов

Примеры использования

🚀 Быстрый старт
Установка
bash
# 1. Клонируйте репозиторий
git clone https://github.com/ваш-username/project-validator.git
cd project-validator

# 2. Создайте виртуальное окружение (рекомендуется)
python -m venv venv

# 3. Активируйте окружение
# Windows:
venv\Scripts\activate.bat
# Linux/Mac:
source venv/bin/activate
Базовое использование
bash
# Проверить текущую директорию
python src/project_lint.py

# Проверить указанную директорию
python src/project_lint.py --path ./my-project

# Сгенерировать HTML отчет
python src/project_lint.py --report --output validation_report.html

# Получить справку
python src/project_lint.py --help
📁 Структура проекта
Проект должен соответствовать следующей структуре:

text
ваш-проект/
├── css/
│   └── style.css          # Обязательный файл
├── js/
│   ├── main.js           # Основной JS файл
│   └── debug.js          # Только здесь разрешены console.log()
├── images/               # Изображения
├── includes/             # Подключаемые файлы
├── index.html           # Главная страница
└── README.md            # Документация проекта
🔧 Интеграция с Git
Установка Git hooks
bash
# Установить pre-commit hook
python src/install_hooks.py

# Переустановить (если нужно)
python src/install_hooks.py --reinstall

# Удалить hooks
python src/install_hooks.py --uninstall
После установки при каждой попытке коммита будет запускаться валидатор:

bash
git add .
git commit -m "Обновление проекта"
# Автоматически запустится валидация
# При ошибках коммит будет отменен
Пропуск проверки (не рекомендуется)
bash
git commit --no-verify -m "Экстренное обновление"
📊 Примеры отчетов
Консольный вывод
text
🚀 Запуск валидации проекта...
📁 Проверка структуры проекта...
🔍 Валидация HTML файлов...
🎨 Проверка CSS селекторов...
⚡ Проверка JS файлов...

==================================================
📊 РЕЗУЛЬТАТЫ ВАЛИДАЦИИ
==================================================

❌ Найдено ошибок: 2
  • Отсутствует обязательная папка: includes
  • JS: main.js:3: Найден console.log() (допустим только в debug.js)

⚠️  Найдено предупреждений: 1
  • CSS: style.css: Возможно неиспользуемый селектор: .unused-class

📈 Статистика:
  • Всего проверок: 4
  • Проверено файлов: 8
  • Ошибок: 2
  • Предупреждений: 1

❌ Проект не прошел валидацию!
HTML отчет
https://via.placeholder.com/800x400/2c3e50/ffffff?text=HTML+Report+Example

🧪 Тестирование
Тестовый проект
В репозитории есть пример проекта для тестирования:

bash
# Протестировать на примере
python src/project_lint.py --path example_project --report
Запуск всех тестов
bash
# Автоматические тесты
python test_all.py


📖 Документация
Генерация документации
bash
# Установите зависимости (один раз)
# Windows:
choco install doxygen graphviz miktex
# Или скачайте с официальных сайтов

# Собрать документацию
cd docs

# HTML документация
build.bat html
# Или
python build_simple.py html

# PDF документация
build.bat pdf

# Все сразу
build.bat all

# Очистка
build.bat clean
Просмотр документации
bash
# HTML документация
start docs\html\index.html

# PDF документация
start docs\Web_Project_Validator_Documentation.pdf
⚙️ Конфигурация
Командная строка
Аргумент	Описание	Пример
--path	Путь к проекту	--path ./my-project
--report	Генерация HTML отчета	--report
--output	Имя файла отчета	--output report.html
--help	Справка	--help
Настройка валидации
Чтобы изменить правила валидации, отредактируйте класс ProjectValidator в src/project_lint.py:

python
# Обязательные папки
REQUIRED_DIRS = ['css', 'js', 'images', 'includes']

# Обязательные файлы  
REQUIRED_FILES = ['index.html', 'README.md', 'css/style.css']
🐛 Устранение проблем
Частые ошибки
"Отсутствует обязательная папка: css"

bash
mkdir css
echo "/* CSS файл */" > css/style.css
"console.log() найден в main.js"

Перенесите console.log() в debug.js

Или удалите/закомментируйте

Кодировка символов в Windows

Используйте функцию safe_print() для эмодзи

Или запустите chcp 65001 перед выполнением

Отладка
bash
# Подробный вывод
python -v src/project_lint.py --path . --report

# Проверка отдельного файла
python -c "from pathlib import Path; print(Path('.').resolve())"