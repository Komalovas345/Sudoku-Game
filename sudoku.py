# pip install customtkinter
import customtkinter as ctk
import tkinter as tk
import random


# ЛОГИКА ИГРЫ
class SudokuBoard:
    def __init__(self):
        self.grid = [[0 for _ in range(9)] for _ in range(9)]
        self.fixed = [[False for _ in range(9)] for _ in range(9)]
        self.history = []  # хранилище для отмены (строка, столбец, старое значение)
        self.mistakes = 0
        self.max_mistakes = 3
        self.timer_start = None

    def load_puzzle(self, puzzle: list[list[int]]) -> None:
        # Принимает список 9x9, где 0 = пустая ячейка
        for r in range(9):
            for c in range(9):
                value = puzzle[r][c]
                self.grid[r][c] = value
                # Если число не 0, значит оно дано в условии и его нельзя менять
                self.fixed[r][c] = (value != 0)

    def is_valid(self, row, col, num):
        # Проверка строки
        for c in range(9):
            if c != col and self.grid[row][c] == num:
                return False
        # Проверка столбца
        for r in range(9):
            if r != row and self.grid[r][col] == num:
                return False
        # Проверка квадрата 3x3
        start_row = 3 * (row // 3)
        start_col = 3 * (col // 3)
        for r in range(start_row, start_row + 3):
            for c in range(start_col, start_col + 3):
                if (r != row or c != col) and self.grid[r][c] == num:
                    return False
        return True

    def set_cell(self, row: int, col: int, num: int) -> bool:
        # если ячейка исходная, то менять нельзя
        if self.fixed[row][col]:
            return False
        old_value = self.grid[row][col]  # Запоминаем, что было до хода

        # Если игрок пытается поставить то же число, что уже стоит, то ничего не делаем
        if old_value == num:
            return True

        # если 0, то очищаем клетку
        if num == 0:
            self.grid[row][col] = 0
            # Сохраняем в историю
            self.history.append((row, col, old_value))
            return True

        # если недопустимые значения, то не пишем
        if not (1 <= num <= 9):
            return False
        # если допустимые значения, то проверка по правилам игры
        if not self.is_valid(row, col, num):
            return False
        # все проверки пройдены - запись числа
        self.grid[row][col] = num
        # Сохраняем в историю
        self.history.append((row, col, old_value))
        return True

    def get_empty_cells(self) -> list[tuple[int, int]]:
        # Возвращает список координат пустых ячеек (где стоит 0)
        empty = []
        for r in range(9):
            for c in range(9):
                if self.grid[r][c] == 0:
                    empty.append((r, c))
        return empty

    def is_solved(self) -> bool:
        # Проверяем, нет ли пустых клеток
        for r in range(9):
            for c in range(9):
                if self.grid[r][c] == 0:
                    return False
        # Проверяем все строки, столбцы и квадраты на уникальность 1-9
        for i in range(9):
            # строки
            if len(set(self.grid[i])) != 9:
                return False
            col_vals = set(self.grid[r][i] for r in range(9))
            # столбцы
            if len(col_vals) != 9:
                return False
        # Квадраты 3x3
        for box_r in range(3):
            for box_c in range(3):
                start_r = box_r * 3
                start_c = box_c * 3
                box_vals = []
                for r in range(start_r, start_r + 3):
                    for c in range(start_c, start_c + 3):
                        box_vals.append(self.grid[r][c])
                if len(set(box_vals)) != 9:
                    return False
        return True

    def solve(self) -> bool:
        # Ищем все пустые ячейки
        empty_cells = self.get_empty_cells()
        # Если пустых нет, то победа
        if not empty_cells:
            return True
        # выбираем ячейку с наименьшим количеством возможных вариантов
        best_cell = None
        min_options = 10
        for r, c in empty_cells:
            options = 0
            for num in range(1, 10):
                if self.is_valid(r, c, num):
                    options += 1
            if options < min_options:
                min_options = options
                best_cell = (r, c)
            # Если есть ячейка, куда нельзя поставить ни одну цифру, то тупик
            if min_options == 0:
                return False
        row, col = best_cell
        # Пробуем цифры от 1 до 9 в выбранной ячейке
        for num in range(1, 10):
            if self.is_valid(row, col, num):
                self.grid[row][col] = num
                if self.solve():
                    return True
                self.grid[row][col] = 0
        return False

    def generate_board(self, difficulty="medium"):
        # Словарь сложности: сколько цифр оставить на поле
        settings = {"easy": 51, "medium": 41, "hard": 31}
        count_keep = settings.get(difficulty, 41)
        # 1. Очищаем доску
        self.grid = [[0] * 9 for _ in range(9)]
        self.fixed = [[False] * 9 for _ in range(9)]
        self.history = []
        # 2. Заполняем диагональные квадраты
        self._fill_diagonal()
        # 3. Решаем доску полностью
        self.solve()
        # Сохраняем решение для проверки победы
        self.solution = [row[:] for row in self.grid]
        # 4. Удаляем цифры в зависимости от сложности
        self._remove_numbers(81 - count_keep)

    def _fill_diagonal(self):
        # Вспомогательный метод для заполнения диагональных блоков.
        for i in range(0, 9, 3):
            self._fill_box(i, i)

    def _fill_box(self, row, col):
        # Заполняет квадрат 3x3 случайными числами 1-9
        num_list = list(range(1, 10))
        random.shuffle(num_list)
        idx = 0
        for r in range(3):
            for c in range(3):
                self.grid[row + r][col + c] = num_list[idx]
                idx += 1

    def _remove_numbers(self, count):
        # Удаляет count случайных клеток
        cells = [(r, c) for r in range(9) for c in range(9)]
        # Перемешиваем координаты
        random.shuffle(cells)
        removed = 0
        for r, c in cells:
            if removed >= count:
                break
            self.grid[r][c] = 0
            self.fixed[r][c] = False
            removed += 1

    def _find_hint(self, row: int, col: int) -> int:
        # Находит правильное число для пустой ячейки
        # Если ячейка не пустая или заблокирована — подсказку дать нельзя
        if self.grid[row][col] != 0 or self.fixed[row][col]:
            return 0
        # Пробуем цифры от 1 до 9, возвращаем первую подходящую
        for num in range(1, 10):
            if self.is_valid(row, col, num):
                return num
        return 0  # Если ни одна цифра не подошла

    def undo(self) -> bool:
        # Отменяет последний ход игрока
        if not self.history:
            return False  # Истории нет значит отменять нечего
        # Достаём последний ход
        row, col, old_value = self.history.pop()
        # Возвращаем старое число
        self.grid[row][col] = old_value
        return True


# === ГРАФИЧЕСКИЙ ИНТЕРФЕЙС ===
class SudokuApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("480x560")
        self.title("Судоку")
        ctk.set_appearance_mode("System")

        self.difficulty = {"Легкий": 51, "Средний": 41, "Сложный": 31}
        self.selected_diff = "Средний"
        self.board = SudokuBoard()
        self.cells = []
        self.r, self.c = 0, 0
        self.game_active = False

        # Привязка стрелок для навигации
        for k in ["<Up>", "<Down>", "<Left>", "<Right>"]:
            self.bind(k, self._move_focus)
        self.show_menu()

    # ---------------- МЕНЮ ----------------
    def show_menu(self):
        for w in self.winfo_children():
            w.destroy()
        self.game_active = False

        ctk.CTkLabel(self, text="🧩 Судоку", font=("Arial", 28, "bold")).pack(pady=30)

        for name in self.difficulty:
            ctk.CTkButton(
                self, text=name, font=("Arial", 14),
                command=lambda n=name: self.pick_diff(n)
            ).pack(pady=5, padx=50, fill="x")

        self.lbl_info = ctk.CTkLabel(self, text="Выбрано: Средний", font=("Arial", 14))
        self.lbl_info.pack(pady=10)

        ctk.CTkButton(
            self, text="🚀 Начать игру", font=("Arial", 16, "bold"),
            command=self.start_game
        ).pack(pady=20)

        ctk.CTkLabel(
            self, text="Управление: стрелки • цифры 1-9 • Backspace для очистки",
            font=("Arial", 10), text_color="gray"
        ).pack(side="bottom", pady=10)

    def pick_diff(self, name):
        self.selected_diff = name
        self.lbl_info.configure(text=f"Выбрано: {name}")

    # ---------------- ИГРА ----------------
    def start_game(self):
        for w in self.winfo_children():
            w.destroy()
        self.board.generate_board(difficulty=self.selected_diff.lower())
        self._build_grid()
        self.game_active = True
        self.cells[0][0].focus_set()
        self._update_colors()

    def _build_grid(self):
        self.frame = ctk.CTkFrame(self, fg_color="#111111", corner_radius=10)
        self.frame.pack(pady=10, padx=10, fill="both", expand=True)

        self.cells = []
        for r in range(9):
            row_list = []
            for c in range(9):
                # Отступы для визуального разделения блоков 3x3
                px = (3, 8) if c % 3 == 2 else 3
                py = (3, 8) if r % 3 == 2 else 3

                ent = ctk.CTkEntry(
                    self.frame, justify="center", font=("Arial", 18, "bold"),
                    width=42, height=42, fg_color="#2a2a2a", text_color="#fff",
                    border_width=1, border_color="#444"
                )
                ent.grid(row=r, column=c, padx=px, pady=py)

                # Обработчики событий
                ent.bind("<FocusIn>", lambda e, r=r, c=c: self._on_focus(r, c))
                ent.bind("<KeyRelease>", lambda e, r=r, c=c: self._on_input(e, r, c))

                val = self.board.grid[r][c]
                if val != 0:
                    ent.insert(0, str(val))
                    # 🔒 ИСПРАВЛЕНО: используем только поддерживаемые параметры CTkEntry
                    ent.configure(
                        state="readonly",
                        fg_color="#3a3a3a",  # вместо readonlybackground
                        text_color="#a0c4ff"
                    )
                else:
                    ent.configure(state="normal", fg_color="#2a2a2a")

                row_list.append(ent)
            self.cells.append(row_list)

        # Кнопки управления под полем
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=5)

        ctk.CTkButton(btn_frame, text="↩ Отмена", width=90, command=self._undo).pack(side="left", padx=3)

        # 🔧 НОВОЕ: Кнопка подсказки
        ctk.CTkButton(
            btn_frame, text="💡 Подсказка", width=110,
            command=self._show_hint, fg_color="#4a7a5a"
        ).pack(side="left", padx=3)

        ctk.CTkButton(btn_frame, text="🏠 Меню", width=90, fg_color="#555", command=self.show_menu).pack(side="left",
                                                                                                        padx=3)

    def _on_focus(self, r, c):
        # Обновляет текущую выделенную ячейку при клике
        self.r, self.c = r, c
        self._update_colors()

    def _update_colors(self):
        # Обновляет подсветку: выделение строки/столбца, совпадающих чисел, конфликтов
        focus_val = self.board.grid[self.r][self.c]

        for i in range(9):
            for j in range(9):
                ent = self.cells[i][j]
                # Базовый цвет
                if self.board.fixed[i][j]:
                    color = "#3a3a3a"
                else:
                    color = "#2a2a2a"
                # Подсветка строки и столбца выделенной ячейки
                if i == self.r or j == self.c:
                    color = "#3b5a7a"
                # Подсветка ячеек с таким же числом, как в выделенной
                if focus_val > 0 and self.board.grid[i][j] == focus_val:
                    color = "#4a7b5a"
                ent.configure(fg_color=color)
        # Яркая подсветка текущей ячейки
        self.cells[self.r][self.c].configure(fg_color="#5a9b6a")
        # Проверка конфликтов (красная подсветка)
        for r in range(9):
            for c in range(9):
                val = self.board.grid[r][c]
                if val == 0:
                    continue
                conflict = False
                # Проверка строки и столбца
                for i in range(9):
                    if (i != c and self.board.grid[r][i] == val) or \
                            (i != r and self.board.grid[i][c] == val):
                        conflict = True
                        break
                # Проверка квадрата 3x3
                if not conflict:
                    br, bc = (r // 3) * 3, (c // 3) * 3
                    for i in range(3):
                        for j in range(3):
                            rr, cc = br + i, bc + j
                            if self.board.grid[rr][cc] == val and not (rr == r and cc == c):
                                conflict = True
                                break
                if conflict:
                    self.cells[r][c].configure(fg_color="#d9534f")

    def _move_focus(self, event):
        #  Перемещает фокус стрелками клавиатуры
        if not self.game_active:
            return
        dr, dc = 0, 0
        if "Up" in event.keysym:
            dr = -1
        elif "Down" in event.keysym:
            dr = 1
        elif "Left" in event.keysym:
            dc = -1
        elif "Right" in event.keysym:
            dc = 1
        else:
            return
        self.r = max(0, min(8, self.r + dr))
        self.c = max(0, min(8, self.c + dc))
        self.cells[self.r][self.c].focus_set()
        self._update_colors()
        return "break"

    def _on_input(self, event, r, c):
        # 🔒 ДВОЙНАЯ ЗАЩИТА: если ячейка фиксированная — выходим сразу
        if self.board.fixed[r][c]:
            return

        txt = event.widget.get().strip()
        num = next((ch for ch in txt if ch in "123456789"), "")

        event.widget.delete(0, tk.END)
        event.widget.insert(0, num)

        new_val = int(num) if num else 0
        old_val = self.board.grid[r][c]

        if new_val != old_val:
            self.board.history.append((r, c, old_val))
            self.board.grid[r][c] = new_val

        self._update_colors()
        self._check_win()

    # 🔧 НОВОЕ: Метод подсказки
    def _show_hint(self):
        """Заполняет выбранную ячейку правильным числом из решения"""
        if not self.game_active:
            return

        # Проверяем, что ячейка пустая и не исходная
        if self.board.fixed[self.r][self.c] or self.board.grid[self.r][self.c] != 0:
            return

        # Находим правильное число из сохранённого решения
        hint_num = self.board.solution[self.r][self.c]

        if hint_num and 1 <= hint_num <= 9:
            # Обновляем логику
            self.board.grid[self.r][self.c] = hint_num
            # Обновляем интерфейс
            ent = self.cells[self.r][self.c]
            ent.delete(0, tk.END)
            ent.insert(0, str(hint_num))
            self._update_colors()
            self._check_win()

    def _undo(self):
        # Отменяет последний ход
        if self.board.undo():
            self._refresh_values()
            self._update_colors()

    def _refresh_values(self):
        # Синхронизирует виджеты с данными в self.board.grid
        for r in range(9):
            for c in range(9):
                ent = self.cells[r][c]
                val = self.board.grid[r][c]
                # 🔒 Восстанавливаем state для фиксированных ячеек
                if self.board.fixed[r][c]:
                    ent.configure(state="normal")
                    ent.delete(0, tk.END)
                    ent.insert(0, str(val))
                    # Используем только поддерживаемые параметры
                    ent.configure(state="readonly", fg_color="#3a3a3a", text_color="#a0c4ff")
                else:
                    ent.delete(0, tk.END)
                    if val != 0:
                        ent.insert(0, str(val))
                    ent.configure(state="normal", fg_color="#2a2a2a")

    def _check_win(self):
        # Проверяет, решена ли головоломка полностью
        if self.board.is_solved():
            self.game_active = False
            win = ctk.CTkToplevel(self)
            win.title("🎉 Победа!")
            win.geometry("280x160")
            win.transient(self)
            win.grab_set()
            ctk.CTkLabel(
                win, text="✨ Поздравляем!\nПоле собрано верно!",
                font=("Arial", 16, "bold"), justify="center"
            ).pack(pady=20)
            ctk.CTkButton(win, text="Закрыть", command=win.destroy).pack(pady=10)


if __name__ == "__main__":
    app = SudokuApp()
    app.mainloop()