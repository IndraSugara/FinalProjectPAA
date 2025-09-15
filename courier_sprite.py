import pygame  # Library untuk rendering grafis
from typing import Tuple  # Tipe data untuk type hinting
from config import WHITE, BLACK  # Warna dari konfigurasi


class CourierSprite:
    """Representasi visual kurir dalam simulasi; menggambar segitiga dengan arah dan status paket"""

    def __init__(self, x: int, y: int):
        # Inisialisasi state kurir
        self.x, self.y = x, y  # Koordinat dunia (grid) kurir
        self.direction = 'RIGHT'  # Arah awal menghadap
        self.size = 16  # Ukuran dasar dalam satuan grid
        self.has_package = False  # Status bawa paket

    def move_to(self, nx: int, ny: int):
        """Memindahkan kurir ke posisi baru dan mengupdate arahnya"""
        dx, dy = nx - self.x, ny - self.y  # Hitung delta pergerakan

        # Tentukan arah berdasarkan dominasi pergerakan
        if abs(dx) > abs(dy):  # Pergerakan horizontal lebih dominan
            self.direction = 'RIGHT' if dx > 0 else 'LEFT'
        else:  # Pergerakan vertikal lebih dominan
            self.direction = 'DOWN' if dy > 0 else 'UP'

        self.x, self.y = nx, ny  # Update posisi

    def draw(self, screen: pygame.Surface, scale: float, offset: Tuple[int, int]):
        """Menggambar kurir ke layar pygame"""
        ox, oy = offset  # Unpack offset tampilan
        # Konversi koordinat dunia ke koordinat layar:
        sx = int(self.x * scale) + ox  # Posisi x di layar
        sy = int(self.y * scale) + oy  # Posisi y di layar
        sz = max(8, int(self.size * scale))  # Ukuran di layar (minimal 8 piksel)

        # Bangun titik-titik segitiga berdasarkan arah:
        if self.direction == 'RIGHT':
            # Titik puncak di kanan, dua titik dasar di kiri
            pts = [(sx + sz, sy), (sx - sz // 2, sy - sz // 2), (sx - sz // 2, sy + sz // 2)]
        elif self.direction == 'LEFT':
            # Titik puncak di kiri, dua titik dasar di kanan
            pts = [(sx - sz, sy), (sx + sz // 2, sy - sz // 2), (sx + sz // 2, sy + sz // 2)]
        elif self.direction == 'UP':
            # Titik puncak di atas, dua titik dasar di bawah
            pts = [(sx, sy - sz), (sx - sz // 2, sy + sz // 2), (sx + sz // 2, sy + sz // 2)]
        else:  # DOWN
            # Titik puncak di bawah, dua titik dasar di atas
            pts = [(sx, sy + sz), (sx - sz // 2, sy - sz // 2), (sx + sz // 2, sy - sz // 2)]

        # Tentukan warna berdasarkan status paket:
        color = (0, 255, 0) if self.has_package else (0, 0, 255)  # Hijau jika bawa paket, biru jika tidak

        # Gambar segitiga utama
        pygame.draw.polygon(screen, color, pts)
        # Gambar outline segitiga
        pygame.draw.polygon(screen, BLACK, pts, 2)  # Garis outline tebal 2 piksel