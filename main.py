import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk, ImageFilter
import numpy as np
import random
import colorsys
from tkinter import filedialog, messagebox
import os

# Настройка темы
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class GradientGenerator:
    """Класс для генерации градиентов"""

    @staticmethod
    def hex_to_rgb(hex_color):
        """Конвертация HEX в RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))

    @staticmethod
    def rgb_to_hex(rgb):
        """Конвертация RGB в HEX"""
        return '#{:02x}{:02x}{:02x}'.format(*rgb)

    @staticmethod
    def interpolate_color(color1, color2, factor):
        """Интерполяция между двумя цветами"""
        return tuple(int(color1[i] + (color2[i] - color1[i]) * factor) for i in range(3))

    @staticmethod
    def generate_linear_gradient(width, height, color1, color2, angle=0):
        """Генерация линейного градиента"""
        img = Image.new('RGB', (width, height))
        pixels = img.load()

        # Преобразование угла в радианы
        angle_rad = np.radians(angle)
        cos_a, sin_a = np.cos(angle_rad), np.sin(angle_rad)

        # Вычисление максимальной проекции
        max_proj = abs(width * cos_a) + abs(height * sin_a)

        for y in range(height):
            for x in range(width):
                # Проекция точки на направление градиента
                proj = (x * cos_a + y * sin_a) / max_proj
                proj = max(0, min(1, proj))

                color = GradientGenerator.interpolate_color(color1, color2, proj)
                pixels[x, y] = color

        return img

    @staticmethod
    def generate_radial_gradient(width, height, color1, color2, center_x=0.5, center_y=0.5):
        """Генерация радиального градиента"""
        img = Image.new('RGB', (width, height))
        pixels = img.load()

        cx, cy = width * center_x, height * center_y
        max_dist = np.sqrt(max(cx, width - cx) ** 2 + max(cy, height - cy) ** 2)

        for y in range(height):
            for x in range(width):
                dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
                factor = min(1, dist / max_dist)

                color = GradientGenerator.interpolate_color(color1, color2, factor)
                pixels[x, y] = color

        return img

    @staticmethod
    def generate_diagonal_gradient(width, height, colors):
        """Генерация диагонального градиента с несколькими цветами"""
        img = Image.new('RGB', (width, height))
        pixels = img.load()

        num_colors = len(colors)

        for y in range(height):
            for x in range(width):
                # Позиция на диагонали (0-1)
                pos = (x / width + y / height) / 2

                # Определение между какими цветами находимся
                segment = pos * (num_colors - 1)
                idx = int(segment)
                idx = min(idx, num_colors - 2)

                local_factor = segment - idx

                color = GradientGenerator.interpolate_color(colors[idx], colors[idx + 1], local_factor)
                pixels[x, y] = color

        return img

    @staticmethod
    def generate_mesh_gradient(width, height, num_points=5):
        """Генерация mesh градиента (современный стиль)"""
        img = Image.new('RGB', (width, height), (0, 0, 0))

        # Генерация случайных точек с цветами
        points = []
        for _ in range(num_points):
            x = random.randint(0, width)
            y = random.randint(0, height)
            # Генерация ярких цветов
            h = random.random()
            s = 0.7 + random.random() * 0.3
            v = 0.8 + random.random() * 0.2
            rgb = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h, s, v))
            points.append((x, y, rgb))

        pixels = img.load()

        for y in range(height):
            for x in range(width):
                # Вычисление цвета на основе расстояния до всех точек
                total_weight = 0
                color = [0, 0, 0]

                for px, py, pcolor in points:
                    dist = np.sqrt((x - px) ** 2 + (y - py) ** 2) + 1
                    weight = 1 / (dist ** 2)
                    total_weight += weight

                    for i in range(3):
                        color[i] += pcolor[i] * weight

                color = tuple(int(c / total_weight) for c in color)
                pixels[x, y] = color

        # Применение размытия для плавности
        img = img.filter(ImageFilter.GaussianBlur(radius=30))

        return img

    @staticmethod
    def add_noise(img, intensity=10):
        """Добавление шума к изображению"""
        arr = np.array(img)
        noise = np.random.randint(-intensity, intensity, arr.shape, dtype=np.int16)
        arr = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        return Image.fromarray(arr)


class ColorButton(ctk.CTkButton):
    """Кнопка выбора цвета"""

    def __init__(self, master, color="#FF6B6B", command=None, **kwargs):
        self.color = color
        super().__init__(
            master,
            text="",
            width=50,
            height=50,
            corner_radius=10,
            fg_color=color,
            hover_color=self._darken_color(color),
            command=self._on_click,
            **kwargs
        )
        self.custom_command = command

    def _darken_color(self, hex_color):
        """Затемнение цвета для hover эффекта"""
        rgb = GradientGenerator.hex_to_rgb(hex_color)
        darkened = tuple(max(0, int(c * 0.8)) for c in rgb)
        return GradientGenerator.rgb_to_hex(darkened)

    def _on_click(self):
        """Открытие диалога выбора цвета"""
        from tkinter import colorchooser
        color = colorchooser.askcolor(initialcolor=self.color)
        if color[1]:
            self.set_color(color[1])
            if self.custom_command:
                self.custom_command()

    def set_color(self, color):
        """Установка цвета"""
        self.color = color
        self.configure(fg_color=color, hover_color=self._darken_color(color))

    def get_color(self):
        """Получение текущего цвета"""
        return self.color


class GradientApp(ctk.CTk):
    """Основное приложение"""

    def __init__(self):
        super().__init__()

        self.title("🎨 Gradient Wallpaper Generator")
        self.geometry("1200x800")
        self.minsize(1000, 700)

        # Переменные
        self.current_image = None
        self.preview_size = (600, 400)
        self.export_width = 1920
        self.export_height = 1080

        self._setup_ui()
        self._generate_preview()

    def _setup_ui(self):
        """Настройка интерфейса"""
        # Основной контейнер
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Левая панель управления
        self._create_control_panel()

        # Правая панель предпросмотра
        self._create_preview_panel()

    def _create_control_panel(self):
        """Создание панели управления"""
        control_frame = ctk.CTkFrame(self, width=350, corner_radius=0)
        control_frame.grid(row=0, column=0, sticky="nsew")
        control_frame.grid_propagate(False)

        # Заголовок
        title_label = ctk.CTkLabel(
            control_frame,
            text="🎨 Настройки",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)

        # Секция типа градиента
        type_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        type_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            type_frame,
            text="Тип градиента",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w")

        self.gradient_type = ctk.CTkSegmentedButton(
            type_frame,
            values=["Линейный", "Радиальный", "Диагональный", "Mesh"],
            command=self._on_type_change
        )
        self.gradient_type.set("Линейный")
        self.gradient_type.pack(fill="x", pady=5)

        # Секция цветов
        colors_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        colors_frame.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            colors_frame,
            text="Цвета",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w")

        color_buttons_frame = ctk.CTkFrame(colors_frame, fg_color="transparent")
        color_buttons_frame.pack(fill="x", pady=10)

        self.color1_btn = ColorButton(
            color_buttons_frame,
            color="#FF6B6B",
            command=self._generate_preview
        )
        self.color1_btn.pack(side="left", padx=5)

        self.color2_btn = ColorButton(
            color_buttons_frame,
            color="#4ECDC4",
            command=self._generate_preview
        )
        self.color2_btn.pack(side="left", padx=5)

        self.color3_btn = ColorButton(
            color_buttons_frame,
            color="#45B7D1",
            command=self._generate_preview
        )
        self.color3_btn.pack(side="left", padx=5)

        # Кнопка случайных цветов
        random_btn = ctk.CTkButton(
            colors_frame,
            text="🎲 Случайные цвета",
            command=self._randomize_colors,
            height=35
        )
        random_btn.pack(fill="x", pady=5)

        # Угол (для линейного градиента)
        self.angle_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        self.angle_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            self.angle_frame,
            text="Угол",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w")

        self.angle_slider = ctk.CTkSlider(
            self.angle_frame,
            from_=0,
            to=360,
            command=self._on_slider_change
        )
        self.angle_slider.set(45)
        self.angle_slider.pack(fill="x", pady=5)

        self.angle_label = ctk.CTkLabel(self.angle_frame, text="45°")
        self.angle_label.pack()

        # Шум
        noise_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        noise_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            noise_frame,
            text="Текстура (шум)",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w")

        self.noise_slider = ctk.CTkSlider(
            noise_frame,
            from_=0,
            to=50,
            command=self._on_slider_change
        )
        self.noise_slider.set(0)
        self.noise_slider.pack(fill="x", pady=5)

        self.noise_label = ctk.CTkLabel(noise_frame, text="0")
        self.noise_label.pack()

        # Разрешение экспорта
        resolution_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        resolution_frame.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            resolution_frame,
            text="Разрешение",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w")

        self.resolution_menu = ctk.CTkOptionMenu(
            resolution_frame,
            values=["1920x1080 (FHD)", "2560x1440 (2K)", "3840x2160 (4K)", "1080x1920 (Phone)"],
            command=self._on_resolution_change
        )
        self.resolution_menu.pack(fill="x", pady=5)

        # Пресеты
        presets_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        presets_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            presets_frame,
            text="Пресеты",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w")

        presets = [
            ("🌅 Закат", ["#FF512F", "#DD2476"]),
            ("🌊 Океан", ["#2193b0", "#6dd5ed"]),
            ("🌸 Сакура", ["#ee9ca7", "#ffdde1"]),
            ("🌌 Космос", ["#0f0c29", "#302b63", "#24243e"]),
            ("🍊 Манго", ["#ffe259", "#ffa751"]),
        ]

        for name, colors in presets:
            btn = ctk.CTkButton(
                presets_frame,
                text=name,
                command=lambda c=colors: self._apply_preset(c),
                height=30,
                fg_color="transparent",
                border_width=1
            )
            btn.pack(fill="x", pady=2)

        # Кнопки действий
        actions_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        actions_frame.pack(fill="x", padx=20, pady=20, side="bottom")

        generate_btn = ctk.CTkButton(
            actions_frame,
            text="🔄 Генерировать",
            command=self._generate_preview,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold")
        )
        generate_btn.pack(fill="x", pady=5)

        save_btn = ctk.CTkButton(
            actions_frame,
            text="💾 Сохранить",
            command=self._save_image,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#28a745",
            hover_color="#218838"
        )
        save_btn.pack(fill="x", pady=5)

    def _create_preview_panel(self):
        """Создание панели предпросмотра"""
        preview_frame = ctk.CTkFrame(self)
        preview_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        preview_frame.grid_columnconfigure(0, weight=1)
        preview_frame.grid_rowconfigure(1, weight=1)

        # Заголовок
        ctk.CTkLabel(
            preview_frame,
            text="Предпросмотр",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, pady=15)

        # Контейнер для изображения
        self.preview_container = ctk.CTkFrame(preview_frame, fg_color="#1a1a2e")
        self.preview_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.preview_container.grid_columnconfigure(0, weight=1)
        self.preview_container.grid_rowconfigure(0, weight=1)

        # Label для изображения
        self.preview_label = ctk.CTkLabel(self.preview_container, text="")
        self.preview_label.grid(row=0, column=0)

        # Информация
        self.info_label = ctk.CTkLabel(
            preview_frame,
            text="1920 × 1080 px",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.info_label.grid(row=2, column=0, pady=10)

    def _on_type_change(self, value):
        """Обработка изменения типа градиента"""
        # Показ/скрытие настройки угла
        if value == "Линейный":
            self.angle_frame.pack(fill="x", padx=20, pady=10)
        else:
            self.angle_frame.pack_forget()

        self._generate_preview()

    def _on_slider_change(self, value):
        """Обработка изменения слайдеров"""
        self.angle_label.configure(text=f"{int(self.angle_slider.get())}°")
        self.noise_label.configure(text=str(int(self.noise_slider.get())))
        self._generate_preview()

    def _on_resolution_change(self, value):
        """Обработка изменения разрешения"""
        resolutions = {
            "1920x1080 (FHD)": (1920, 1080),
            "2560x1440 (2K)": (2560, 1440),
            "3840x2160 (4K)": (3840, 2160),
            "1080x1920 (Phone)": (1080, 1920),
        }
        self.export_width, self.export_height = resolutions.get(value, (1920, 1080))
        self.info_label.configure(text=f"{self.export_width} × {self.export_height} px")
        self._generate_preview()

    def _randomize_colors(self):
        """Генерация случайных цветов"""
        for btn in [self.color1_btn, self.color2_btn, self.color3_btn]:
            h = random.random()
            s = 0.6 + random.random() * 0.4
            v = 0.7 + random.random() * 0.3
            rgb = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h, s, v))
            btn.set_color(GradientGenerator.rgb_to_hex(rgb))

        self._generate_preview()

    def _apply_preset(self, colors):
        """Применение пресета"""
        buttons = [self.color1_btn, self.color2_btn, self.color3_btn]
        for i, color in enumerate(colors):
            if i < len(buttons):
                buttons[i].set_color(color)

        self._generate_preview()

    def _generate_preview(self):
        """Генерация и отображение превью"""
        gradient_type = self.gradient_type.get()

        color1 = GradientGenerator.hex_to_rgb(self.color1_btn.get_color())
        color2 = GradientGenerator.hex_to_rgb(self.color2_btn.get_color())
        color3 = GradientGenerator.hex_to_rgb(self.color3_btn.get_color())

        # Генерация изображения
        width, height = self.export_width, self.export_height

        if gradient_type == "Линейный":
            angle = int(self.angle_slider.get())
            img = GradientGenerator.generate_linear_gradient(width, height, color1, color2, angle)
        elif gradient_type == "Радиальный":
            img = GradientGenerator.generate_radial_gradient(width, height, color1, color2)
        elif gradient_type == "Диагональный":
            img = GradientGenerator.generate_diagonal_gradient(width, height, [color1, color2, color3])
        else:  # Mesh
            img = GradientGenerator.generate_mesh_gradient(width, height)

        # Добавление шума
        noise = int(self.noise_slider.get())
        if noise > 0:
            img = GradientGenerator.add_noise(img, noise)

        self.current_image = img

        # Создание превью
        preview = img.copy()
        preview.thumbnail(self.preview_size, Image.Resampling.LANCZOS)

        # Отображение
        photo = ImageTk.PhotoImage(preview)
        self.preview_label.configure(image=photo)
        self.preview_label.image = photo

    def _save_image(self):
        """Сохранение изображения"""
        if not self.current_image:
            messagebox.showwarning("Предупреждение", "Сначала сгенерируйте изображение!")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG", "*.png"),
                ("JPEG", "*.jpg"),
                ("All files", "*.*")
            ],
            initialname="gradient_wallpaper"
        )

        if file_path:
            self.current_image.save(file_path, quality=95)
            messagebox.showinfo("Успех", f"Изображение сохранено:\n{file_path}")


if __name__ == "__main__":
    app = GradientApp()
    app.mainloop()