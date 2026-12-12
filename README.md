# Вариант 7 — учебная виртуальная машина на Python

Нужен Python 3.9 или новее. Дополнительные библиотеки не требуются.

## Структура
- `src/main.py` — ассемблер, кодировщик и интерпретатор.
- `tests/encoding.csv` — четыре теста из спецификации.
- `tests/vector_and.csv` — задача AND над двумя векторами длины 9.
- `run.bat` — запуск через Windows CMD.

## Язык ассемблера
Каждая команда записывается с новой строки, поля разделяются запятыми. Комментарий начинается с `#`. Числа могут быть десятичными или `0x...`.

| Команда | Действие |
|---|---|
| `LOAD,B,C` | `R[B] = C` |
| `READ,B,C` | `R[C] = MEM[R[B]]` |
| `WRITE,B,C` | `MEM[C] = R[B]` |
| `AND,B,C,D,E` | `R[E] = R[C] & MEM[R[D] + B]` |

Размер машинной команды — 5 байт. Поля кодируются согласно таблицам варианта 7.

## Запуск в CMD
1. Установите Python 3.9+ с https://www.python.org/downloads/ и отметьте Add Python to PATH.
2. Распакуйте архив.
3. Откройте CMD и перейдите в папку проекта: `cd /d C:\путь\к\variant7_python`
4. Проверьте Python: `python --version`
5. Запустите тесты: `python src\main.py self-test`
6. Ассемблируйте команды: `python src\main.py asm tests\encoding.csv build\encoding.bin --test`
7. Ассемблируйте векторную задачу: `python src\main.py asm tests\vector_and.csv build\vector_and.bin`
8. Выполните: `python src\main.py run build\vector_and.bin build\memory.xml 500 608`

В `build\memory.xml` адреса 500–508 должны содержать: `3, 6, 8, 16, 0, 32, 32, 15, 0`.

## Запуск в Visual Studio
1. Установите workload «Разработка на Python» через Visual Studio Installer (или используйте терминал Visual Studio).
2. Откройте папку проекта через «Файл → Открыть → Папку».
3. Откройте `src/main.py`.
4. Откройте «Вид → Терминал» и выполняйте команды из раздела CMD. Для Python компиляция не нужна.

## Git
`git init`
`git add .`
`git commit -m "feat: implement variant 7 VM in Python"`

## Этапы задания
1. Парсер мнемоник и промежуточное представление.
2. Формирование пятибайтового машинного кода.
3. Интерпретатор, регистры, память и XML-дамп.
4. Побитовое AND.
5. Обработка векторов длины 9 с записью результата в первый вектор.
