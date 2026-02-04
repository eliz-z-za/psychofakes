import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import sys
import random
import csv
from datetime import datetime


def get_base_path():
    """Получение базового пути приложения (работает и для exe, и для Python)"""
    if getattr(sys, 'frozen', False):
        # Если запущено из exe
        base_path = os.path.dirname(sys.executable)
    else:
        # Если запущено из Python
        base_path = os.path.dirname(os.path.abspath(__file__))
    return base_path


class ExperimentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Психологический эксперимент")
        self.root.geometry("1200x800")
        self.root.configure(bg='white')
        
        # Данные эксперимента
        self.respondent_id = None
        self.images = []
        self.current_image_index = 0
        self.results = []
        
        # Таймеры
        self.instructions_timer = None
        self.thank_you_timer = None
        self.image_timer = None
        self.image_time_remaining = 10
        
        # Фокус на окне для обработки клавиатуры
        self.root.focus_set()
        
        # Начальный экран
        self.show_id_input()
    
    def clear_window(self):
        """Очистка всех виджетов в окне"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_id_input(self):
        """Экран ввода ID респондента"""
        self.clear_window()
        
        frame = tk.Frame(self.root, bg='white')
        frame.pack(expand=True)
        
        label = tk.Label(frame, text="Введите ваш номер:", font=('Arial', 24), bg='white')
        label.pack(pady=50)
        
        self.id_entry = tk.Entry(frame, font=('Arial', 18), width=20)
        self.id_entry.pack(pady=20)
        self.id_entry.focus()
        
        def on_submit():
            id_value = self.id_entry.get().strip()
            if id_value:
                self.respondent_id = id_value
                self.load_images()
                self.show_instructions()
            else:
                messagebox.showwarning("Предупреждение", "Пожалуйста, введите номер")
        
        submit_btn = tk.Button(frame, text="Начать эксперимент", font=('Arial', 16),
                               command=on_submit, bg='#4CAF50', fg='white', padx=20, pady=10)
        submit_btn.pack(pady=20)
        
        # Подтверждение по Enter
        self.id_entry.bind('<Return>', lambda e: on_submit())
    
    def load_images(self):
        """Загрузка и перемешивание изображений"""
        base_path = get_base_path()
        images_dir = os.path.join(base_path, 'images')
        if not os.path.exists(images_dir):
            messagebox.showerror("Ошибка", f"Папка {images_dir} не найдена!")
            return
        
        # Загрузка всех изображений
        image_files = []
        for filename in os.listdir(images_dir):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                image_files.append(filename)
        
        if len(image_files) < 50:
            messagebox.showwarning("Предупреждение", 
                                 f"Найдено только {len(image_files)} изображений. Нужно 50.")
        
        # Перемешивание
        random.shuffle(image_files)
        self.images = image_files[:50]
    
    def show_instructions(self):
        """Экран инструкций с таймером 30 секунд или пробел для пропуска"""
        self.clear_window()
        
        frame = tk.Frame(self.root, bg='white')
        frame.pack(expand=True)
        
        instructions_text = """
ИНСТРУКЦИЯ

Вам будут предъявляться изображения.

Ваша задача - определить, является ли изображение естественным или сгенерированным (дипфейком).

• Если изображение РЕАЛЬНОЕ - нажмите стрелку ВПРАВО →
• Если изображение СГЕНЕРИРОВАННОЕ - нажмите стрелку ВЛЕВО ←

Нажмите ПРОБЕЛ, чтобы начать эксперимент.
        """
        
        label = tk.Label(frame, text=instructions_text, font=('Arial', 18),
                        bg='white', justify='left', wraplength=800)
        label.pack(pady=50)
        
        self.timer_label = tk.Label(frame, text="30", font=('Arial', 24),
                                   bg='white', fg='gray')
        self.timer_label.pack(pady=20)
        
        self.time_remaining = 30
        
        def update_timer():
            if self.time_remaining > 0:
                self.timer_label.config(text=str(self.time_remaining))
                self.time_remaining -= 1
                self.instructions_timer = self.root.after(1000, update_timer)
            else:
                self.start_experiment()
        
        def on_space(event):
            if self.instructions_timer:
                self.root.after_cancel(self.instructions_timer)
            self.start_experiment()
        
        self.root.bind('<space>', on_space)
        self.instructions_timer = self.root.after(1000, update_timer)
    
    def start_experiment(self):
        """Начало показа изображений"""
        self.root.unbind('<space>')
        if self.instructions_timer:
            self.root.after_cancel(self.instructions_timer)
        self.current_image_index = 0
        self.results = []
        self.show_image()
    
    def show_image(self):
        """Показ изображения с обработкой ответов"""
        # Отмена предыдущего таймера, если он был
        if self.image_timer:
            self.root.after_cancel(self.image_timer)
            self.image_timer = None
        
        if self.current_image_index >= len(self.images):
            self.show_thank_you()
            return
        
        self.clear_window()
        
        frame = tk.Frame(self.root, bg='white')
        frame.pack(expand=True, fill='both')
        
        # Загрузка и отображение изображения
        base_path = get_base_path()
        image_path = os.path.join(base_path, 'images', self.images[self.current_image_index])
        
        try:
            pil_image = Image.open(image_path)
            # Масштабирование изображения для отображения
            max_width = 800
            max_height = 500
            pil_image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            photo = ImageTk.PhotoImage(pil_image)
            
            image_label = tk.Label(frame, image=photo, bg='white')
            image_label.image = photo  # Сохранение ссылки
            image_label.pack(pady=20)
        except Exception as e:
            error_label = tk.Label(frame, text=f"Ошибка загрузки изображения: {e}",
                                 font=('Arial', 16), bg='white', fg='red')
            error_label.pack(pady=50)
        
        # Инструкция
        instruction_text = "Если изображение истинное, нажмите стрелку вправо →\n" \
                          "Если изображение сгенерированное, нажмите стрелку влево ←"
        instruction_label = tk.Label(frame, text=instruction_text, font=('Arial', 16),
                                    bg='white', fg='black')
        instruction_label.pack(pady=20)
        
        # Счетчик
        counter_label = tk.Label(frame, 
                                text=f"Изображение {self.current_image_index + 1} из {len(self.images)}",
                                font=('Arial', 14), bg='white', fg='gray')
        counter_label.pack(pady=10)
        
        # Таймер для изображения
        self.image_time_remaining = 10
        timer_label = tk.Label(frame, 
                              text=f"Осталось времени: {self.image_time_remaining} сек",
                              font=('Arial', 14), bg='white', fg='red')
        timer_label.pack(pady=10)
        
        # Обработка нажатий стрелок
        def on_left_arrow(event):
            if self.image_timer:
                self.root.after_cancel(self.image_timer)
                self.image_timer = None
            self.record_answer('left')
        
        def on_right_arrow(event):
            if self.image_timer:
                self.root.after_cancel(self.image_timer)
                self.image_timer = None
            self.record_answer('right')
        
        def on_timeout():
            """Обработка истечения времени"""
            if self.image_timer:
                self.image_timer = None
            # Записываем как неправильный ответ (timeout)
            self.record_answer('timeout')
        
        def update_timer():
            """Обновление таймера"""
            if self.image_time_remaining > 0:
                self.image_time_remaining -= 1
                timer_label.config(text=f"Осталось времени: {self.image_time_remaining} сек")
                self.image_timer = self.root.after(1000, update_timer)
            else:
                on_timeout()
        
        self.root.bind('<Left>', on_left_arrow)
        self.root.bind('<Right>', on_right_arrow)
        self.root.focus_set()
        
        # Запуск таймера
        self.image_timer = self.root.after(1000, update_timer)
    
    def record_answer(self, button_pressed):
        """Запись ответа респондента"""
        image_name = self.images[self.current_image_index]
        
        # Если время истекло (timeout), считаем ответ неправильным
        if button_pressed == 'timeout':
            is_correct = False
        else:
            # Определение правильности ответа
            # Файлы должны начинаться с 'real_' или 'fake_'
            is_real = image_name.lower().startswith('real_')
            is_fake = image_name.lower().startswith('fake_')
            
            # Если файл не соответствует ожидаемому формату, считаем его фейком
            if not is_real and not is_fake:
                is_fake = True
            
            is_correct = (is_real and button_pressed == 'right') or \
                        (is_fake and button_pressed == 'left')
        
        # Сохранение результата
        self.results.append({
            'image_name': image_name,
            'button_pressed': button_pressed,
            'respondent_id': self.respondent_id,
            'is_correct': is_correct
        })
        
        # Отмена таймера перед переходом
        if self.image_timer:
            self.root.after_cancel(self.image_timer)
            self.image_timer = None
        
        # Переход к следующему изображению
        self.current_image_index += 1
        self.root.unbind('<Left>')
        self.root.unbind('<Right>')
        self.show_image()
    
    def save_to_csv(self):
        """Сохранение результатов в CSV файл"""
        base_path = get_base_path()
        csv_filename = os.path.join(base_path, 'results.csv')
        file_exists = os.path.exists(csv_filename)
        
        with open(csv_filename, 'a', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['image_name', 'button_pressed', 'respondent_id', 'is_correct']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Запись заголовков, если файл новый
            if not file_exists:
                writer.writeheader()
            
            # Запись всех результатов
            for result in self.results:
                writer.writerow(result)
    
    def show_thank_you(self):
        """Финальный экран благодарности"""
        # Сохранение результатов
        self.save_to_csv()
        
        self.clear_window()
        
        frame = tk.Frame(self.root, bg='white')
        frame.pack(expand=True)
        
        thank_you_text = "Спасибо за участие в эксперименте!"
        label = tk.Label(frame, text=thank_you_text, font=('Arial', 28),
                        bg='white', fg='green')
        label.pack(pady=100)
        
        self.time_remaining = 15
        
        def update_timer():
            if self.time_remaining > 0:
                self.time_remaining -= 1
                self.thank_you_timer = self.root.after(1000, update_timer)
            else:
                self.root.quit()
        
        def on_space(event):
            if self.thank_you_timer:
                self.root.after_cancel(self.thank_you_timer)
            self.root.quit()
        
        self.root.bind('<space>', on_space)
        self.thank_you_timer = self.root.after(1000, update_timer)


if __name__ == '__main__':
    root = tk.Tk()
    app = ExperimentApp(root)
    root.mainloop()
