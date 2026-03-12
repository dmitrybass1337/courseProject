# 🔧 Исправления Gradio ошибок

## Проблема: `IndexError: function has no backend method`

### Что это значит?

Ошибка `IndexError: function has no backend method` в Gradio означает, что кнопка или элемент UI привязаны к функции, которая либо:
1. Не существует
2. Установлена как `None`
3. Не является callable функцией

### Как это было в нашем коде

В `main.py` была строка:
```python
cancel_btn.click(
    fn=None,  # ❌ Здесь проблема!
    inputs=None,
    outputs=None,
    cancels=[run_event],
)
```

Когда пользователь кликал на кнопку отмены, Gradio не мог найти функцию и выбросить ошибку.

### Как это было исправлено

1. **Добавили функцию-заглушку** (`cancel_task`):
```python
def cancel_task() -> None:
    """Функция для отмены текущей задачи (заглушка для Gradio)."""
    pass
```

2. **Обновили привязку события**:
```python
cancel_btn.click(
    fn=cancel_task,  # ✅ Теперь может быть найдена
    cancels=[run_event],
)
```

### Правило для Gradio

**Для любого элемента UI с `.click()` или `.change()` нужна реальная функция-обработчик, не `None`!**

Правильно:
```python
# Вариант 1: Lambda функция
btn.click(fn=lambda: "Hello", outputs=[output])

# Вариант 2: Именованная функция
def on_click():
    return "Hello"
btn.click(fn=on_click, outputs=[output])

# Вариант 3: Заглушка (когда логика в другом месте)
def no_op():
    pass
btn.click(fn=no_op)
```

Неправильно:
```python
# ❌ ОШИБКА: fn=None
btn.click(fn=None)

# ❌ ОШИБКА: функция не существует
btn.click(fn=undefined_function)
```

## Как тестировать

### Способ 1: Локальный запуск
```batch
testLocal.bat
```

Это запустит приложение локально с вашей текущей Python версией, без Docker.

### Способ 2: Docker
```batch
startDocker.bat
```

### Способ 3: Проверка синтаксиса
```bash
python -m py_compile main.py
```

## Другие типовые ошибки Gradio

### 1. `ValueError: has a Blocks object that is not parameterized`

**Причина:** Элементы UI созданы вне `with gr.Blocks()`

**Решение:**
```python
# ❌ Неправильно
text = gr.Textbox()
with gr.Blocks():
    text.render()  # Ошибка!

# ✓ Правильно
with gr.Blocks():
    text = gr.Textbox()
```

### 2. `RuntimeError: You are passing a function that was defined in 'main'`

**Причина:** Функция не может быть pickled (обычно с lambda в process_mode)

**Решение:** Определите функцию на уровне модуля, не внутри другой функции.

### 3. `AttributeError: 'NoneType' object has no attribute ...`

**Причина:** Значение вывода не инициализировано правильно

**Решение:** Убедитесь, что функция-обработчик возвращает правильное количество выводов:
```python
# Если outputs=[a, b, c], функция должна вернуть 3 значения
def my_handler():
    return "value1", "value2", "value3"
```

## Отладка

Если все еще ошибка:

1. **Посмотреть полный лог:**
```bash
# Docker
docker logs -f devassistant-core

# Локальный запуск
python main.py
```

2. **Проверить все `fn=` параметры:**
Откройте `main.py` и убедитесь, что все `.click()` и `.change()` имеют реальные функции.

3. **Проверить инициализацию элементов:**
Убедитесь, что все кнопки и текстовые поля определены до привязки событий.

4. **Очистить кэш Gradio:**
```bash
# Linux/Mac
rm -rf ~/.gradio

# Windows (PowerShell)
Remove-Item -Recurse ${env:AppData}\gradio\

# Windows (Command Prompt)
rmdir /s %APPDATA%\gradio\
```

## Проверка после исправления

✅ Синтаксис Python OK:
```bash
python -m py_compile main.py
```

✅ Все функции существуют:
- `process_task()` - запуск агента
- `list_workspace_files()` - список файлов
- `read_workspace_file()` - чтение файла
- `get_provider_info()` - инфо о провайдере
- `cancel_task()` - отмена (новая)

✅ UI запускается:
```bash
testLocal.bat
```

✅ Кнопки работают без ошибок в браузере.

---

## Файлы, которые были изменены

- `main.py`:
  - Добавлена функция `cancel_task()`
  - Обновлена привязка события для кнопки отмены (вместо `fn=None` теперь `fn=cancel_task`)

## Версионирование

- **Дата исправления:** 2026-03-12
- **Версия кода:** После финального исправления багов с сохранением файлов и Gradio ошибок
- **Тесты:** Все 8 unit-тестов проходят ✓
