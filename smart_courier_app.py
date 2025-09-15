import pygame
import sys
import os
from config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, MAP_OFFSET, DEFAULT_MAP_PATH, WHITE, BLACK, YELLOW, RED, GRAY
from map_processor import MapProcessor
from pathfinder import PathFinder
from courier_sprite import CourierSprite


class SmartCourierApp:
    def __init__(self):
        # Inisialisasi engine pygame dan window
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Smart Courier")
        self.clock = pygame.time.Clock()  # Untuk kontrol FPS

        # Komponen utama sistem
        self.map = MapProcessor()  # Pemroses peta
        self.pf = None  # PathFinder (akan diinisialisasi setelah load peta)
        self.courier = None  # Sprite kurir

        # Status simulasi
        self.source = None  # Titik pengambilan paket
        self.destination = None  # Titik pengantaran paket
        self.current_path = []  # Jalur yang sedang ditempuh
        self.path_index = 0  # Indeks posisi saat ini dalam jalur
        self.is_animating = False  # Flag animasi sedang berjalan

        # Setup UI dan muat peta default
        self._setup_ui()
        self._load_default_map()

    def _setup_ui(self):
        """Mengatur posisi dan ukuran tombol UI"""
        button_x = WINDOW_WIDTH - 160  # Posisi kanan dengan margin
        button_y_start = 50  # Posisi vertikal awal
        button_spacing = 60  # Jarak antar tombol

        # Definisikan tombol-tombol utama
        self.buttons = {
            'load': pygame.Rect(button_x, button_y_start, 140, 40),
            'random': pygame.Rect(button_x, button_y_start + button_spacing, 140, 40),
            'start': pygame.Rect(button_x, button_y_start + 2 * button_spacing, 140, 40),
        }

    def _load_default_map(self):
        """Memuat peta default saat aplikasi dimulai"""
        if os.path.exists(DEFAULT_MAP_PATH):
            if self.map.load_map(DEFAULT_MAP_PATH):
                # Inisialisasi pathfinder setelah peta dimuat
                self.pf = PathFinder(self.map)
                # Acak posisi awal kurir, sumber dan tujuan
                self._randomize_positions()

    def _draw_button(self, rect, text, enabled=True):
        """Menggambar tombol dengan status aktif/non-aktif"""
        # Warna latar berdasarkan status
        bg = WHITE if enabled else GRAY
        # Warna teks berdasarkan status
        fg = BLACK if enabled else (64, 64, 64)

        # Gambar tombol
        pygame.draw.rect(self.screen, bg, rect)
        pygame.draw.rect(self.screen, BLACK, rect, 2)  # Outline

        # Render teks
        surf = pygame.font.Font(None, 24).render(text, True, fg)
        self.screen.blit(surf, surf.get_rect(center=rect.center))

    def _handle_load(self):
        """Menampilkan dialog pemilihan file untuk memuat peta baru"""
        import tkinter as tk
        from tkinter import filedialog

        # Setup dialog tkinter
        root = tk.Tk();
        root.withdraw()
        path = filedialog.askopenfilename(
            title="Pilih Peta",
            filetypes=[("Image files", "*.png *.jpeg *.jpg *.bmp *.gif"), ("All files", "*.*")]
        )
        root.destroy()

        # Proses peta terpilih
        if path and self.map.load_map(path):
            self.pf = PathFinder(self.map)
            self._randomize_positions()

    def _randomize_positions(self):
        """Mengacak posisi kurir, sumber, dan tujuan"""
        # Dapatkan 3 titik jalan berbeda secara acak
        trio = self.map.get_three_random_distinct()
        if trio:
            # Assign posisi: sumber, tujuan, posisi kurir
            self.source, self.destination, courier_pos = trio
            # Inisialisasi sprite kurir
            self.courier = CourierSprite(*courier_pos)
            self.courier.has_package = False  # Status awal tanpa paket

    def _start_pathfinding(self):
        """Memulai proses pencarian jalur dan animasi"""
        # Validasi komponen tersedia
        if not all([self.pf, self.courier, self.source, self.destination]):
            return

        # Fase 1: Dari posisi kurir ke sumber (ambil paket)
        start = (self.courier.x, self.courier.y)
        path1 = self.pf.a_star(start, self.source)

        # Fase 2: Dari sumber ke tujuan (antar paket)
        path2 = self.pf.a_star(self.source, self.destination)

        # Validasi jalur ditemukan
        if not path1 or not path2:
            print("Gagal menemukan jalur.")
            return

        # Gabungkan jalur (tidak duplikasi titik sumber)
        self.current_path = path1[1:] + path2[1:]
        self.path_index = 0
        self.is_animating = True  # Mulai animasi

    def _update_animation(self):
        """Memperbarui posisi kurir selama animasi"""
        if not self.is_animating:
            return

        # Perbarui 4 langkah per frame untuk animasi lebih cepat
        for _ in range(4):
            if self.path_index < len(self.current_path):
                # Dapatkan titik berikutnya dalam jalur
                nxt = self.current_path[self.path_index]

                # Pindahkan kurir
                self.courier.move_to(*nxt)

                # Cek event penting:
                if nxt == self.source:  # Sampai di sumber
                    self.courier.has_package = True
                    print("Paket diambil.")
                if nxt == self.destination:  # Sampai di tujuan
                    self.courier.has_package = False
                    print("Paket diantar.")

                self.path_index += 1
            else:
                # Akhiri animasi jika selesai
                self.is_animating = False
                print("Selesai.")
                break

    def _handle_click(self, pos):
        """Menangani klik mouse pada tombol UI"""
        for name, rect in self.buttons.items():
            if rect.collidepoint(pos):
                if name == 'load':
                    self._handle_load()
                elif name == 'random':
                    self._randomize_positions()
                elif name == 'start':
                    self._start_pathfinding()
                break  # Hanya proses satu tombol per klik

    def _draw_all(self):
        """Render semua komponen ke layar"""
        self.screen.fill(WHITE)  # Bersihkan layar

        # Gambar peta jika tersedia
        if self.map.map_image:
            # Gambar peta di posisi yang ditentukan
            self.screen.blit(self.map.map_image, MAP_OFFSET)

            # Gambar titik sumber dan tujuan
            for pos, color in [(self.source, YELLOW), (self.destination, RED)]:
                if pos:
                    # Konversi koordinat grid ke layar
                    x = int(pos[0] * self.map.scale_factor) + MAP_OFFSET[0]
                    y = int(pos[1] * self.map.scale_factor) + MAP_OFFSET[1]

                    # Gambar lingkaran penanda
                    pygame.draw.circle(self.screen, color, (x, y), 8)
                    pygame.draw.circle(self.screen, BLACK, (x, y), 8, 2)

        # Gambar kurir jika tersedia
        if self.courier:
            self.courier.draw(self.screen, self.map.scale_factor, MAP_OFFSET)

        # Tentukan status tombol
        has_map = bool(self.map.map_image)
        has_pos = self.source and self.destination
        can_start = has_map and has_pos and not self.is_animating

        # Gambar tombol-tombol
        self._draw_button(self.buttons['load'], "Load Peta", True)
        self._draw_button(self.buttons['random'], "Acak Posisi", has_map)
        self._draw_button(self.buttons['start'], "Mulai", can_start)

        pygame.display.flip()  # Update tampilan

    def run(self):
        """Loop utama aplikasi"""
        running = True
        while running:
            # Proses event
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    running = False
                elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    self._handle_click(ev.pos)

            # Update animasi jika sedang berjalan
            self._update_animation()

            # Render frame
            self._draw_all()

            # Kontrol FPS
            self.clock.tick(FPS)

        # Cleanup saat keluar
        pygame.quit()
        sys.exit()