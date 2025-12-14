# Makefile для генерации документации

.PHONY: all html pdf clean install-deps check-deps

all: html pdf

install-deps:
	@echo "Установка зависимостей для документации..."
	@echo "Ubuntu/Debian: sudo apt-get install doxygen graphviz texlive texlive-lang-cyrillic"
	@echo "macOS: brew install doxygen graphviz texlive"
	@echo "Windows: Установите MikTeX и Doxygen"

html:
	@echo "Генерация HTML документации..."
	doxygen Doxyfile
	@echo "✅ HTML документация в docs/html/"

pdf: latex
	@echo "Генерация PDF документации..."
	cd latex && make pdf
	cp latex/refman.pdf "Валидатор веб-проектов - документация.pdf"
	@echo "✅ PDF документация сгенерирована"

latex:
	@echo "Генерация LaTeX исходников..."
	doxygen Doxyfile

quick-pdf:
	@if [ -d "latex" ]; then \
		cd latex && make; \
		cp refman.pdf "../Валидатор веб-проектов - документация.pdf"; \
		echo "✅ PDF сгенерирован"; \
	else \
		echo "❌ Сначала запустите 'make pdf'"; \
	fi

clean:
	@echo "Очистка сгенерированных файлов..."
	rm -rf html latex rtf xml
	rm -f *.pdf
	@echo "✅ Очистка завершена"

check-deps:
	@echo "Проверка зависимостей..."
	@which doxygen > /dev/null && echo "✓ Doxygen" || echo "✗ Doxygen"
	@which dot > /dev/null && echo "✓ Graphviz" || echo "✗ Graphviz"
	@which pdflatex > /dev/null && echo "✓ LaTeX" || echo "✗ LaTeX"
	@which makeindex > /dev/null && echo "✓ Makeindex" || echo "✗ Makeindex"

view-html: html
	@echo "Открытие HTML документации..."
	@xdg-open html/index.html 2>/dev/null || \
	 open html/index.html 2>/dev/null || \
	 echo "Откройте docs/html/index.html в браузере"

view-pdf: pdf
	@echo "Открытие PDF документации..."
	@xdg-open "Валидатор веб-проектов - документация.pdf" 2>/dev/null || \
	 open "Валидатор веб-проектов - документация.pdf" 2>/dev/null || \
	 echo "Откройте PDF в просмотрщике"

help:
	@echo "Доступные команды:"
	@echo "  make all        - Генерация HTML и PDF"
	@echo "  make html       - Генерация HTML"
	@echo "  make pdf        - Генерация PDF"
	@echo "  make quick-pdf  - Быстрая генерация PDF"
	@echo "  make clean      - Очистка"
	@echo "  make check-deps - Проверка зависимостей"
	@echo "  make view-html  - Просмотр HTML"
	@echo "  make view-pdf   - Просмотр PDF"
	@echo "  make help       - Эта справка"