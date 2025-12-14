@echo off
chcp 65001 > nul
echo Сборка документации валидатора
echo ===============================

if "%1"=="html" goto html
if "%1"=="pdf" goto pdf
if "%1"=="all" goto all
if "%1"=="clean" goto clean
if "%1"=="help" goto help

echo Использование: build.bat [команда]
echo Доступные команды: html, pdf, all, clean, help
goto end

:html
echo Сборка HTML документации...
cd docs
if exist Doxyfile (
    doxygen Doxyfile
    if exist html\index.html (
        echo ✓ HTML документация собрана
    ) else (
        echo ✗ Ошибка сборки HTML
    )
) else (
    echo ✗ Файл Doxyfile не найден
)
cd ..
goto end

:pdf
echo Сборка PDF документации...
cd docs
if exist latex (
    cd latex
    pdflatex -interaction=nonstopmode refman.tex
    makeindex refman.idx
    pdflatex -interaction=nonstopmode refman.tex
    pdflatex -interaction=nonstopmode refman.tex
    cd ..
    if exist latex\refman.pdf (
        copy latex\refman.pdf "Документация.pdf"
        echo ✓ PDF документация создана: Документация.pdf
    ) else (
        echo ✗ Ошибка сборки PDF
    )
) else (
    echo ✗ Сначала соберите HTML документацию
)
cd ..
goto end

:all
call :html
if errorlevel 1 goto end
call :pdf
goto end

:clean
echo Очистка сгенерированных файлов...
cd docs
if exist html rmdir /s /q html
if exist latex rmdir /s /q latex
if exist rtf rmdir /s /q rtf
if exist xml rmdir /s /q xml
del *.pdf 2>nul
echo ✓ Очистка завершена
cd ..
goto end

:help
echo Команды сборки документации:
echo   build.bat html    - Собрать HTML документацию
echo   build.bat pdf     - Собрать PDF документацию
echo   build.bat all     - Собрать все
echo   build.bat clean   - Очистить сгенерированные файлы
echo   build.bat help    - Эта справка
goto end

:end
pause