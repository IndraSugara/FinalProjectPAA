import pygame  # Library untuk rendering grafis dan game
import os  # Modul untuk operasi sistem file
import random  # Modul untuk generasi angka acak
import numpy as np  # Library untuk komputasi numerik dan array multidimensi
from typing import Tuple, List, Optional  # Tipe data untuk type hinting
from PIL import Image  # Library untuk pemrosesan gambar
from config import WINDOW_WIDTH, WINDOW_HEIGHT, MAP_OFFSET, ROAD_COLOR_MIN, ROAD_COLOR_MAX  # Konfigurasi aplikasi


class MapProcessor:
    """Kelas untuk memuat, memproses, dan menganalisis peta digital"""

    def __init__(self):
        # Inisialisasi state objek
        self.map_image: Optional[pygame.Surface] = None  # Permukaan pygame untuk rendering peta
        self.road_grid: Optional[np.ndarray] = None  # Grid asli (resolusi penuh) untuk deteksi jalan
        self.scaled_road_grid: Optional[np.ndarray] = None  # Grid yang diskalakan sesuai tampilan
        self.map_width = 0  # Lebar peta asli (piksel)
        self.map_height = 0  # Tinggi peta asli (piksel)
        self.scale_factor = 1.0  # Faktor skala untuk penyesuaian ukuran jendela
        self._cached_road_positions: List[Tuple[int, int]] = []  # Cache posisi jalan untuk akses cepat

    def load_map(self, file_path: str) -> bool:
        """Memuat dan memproses file peta"""
        try:
            # Validasi keberadaan file
            if not os.path.exists(file_path):
                print(f"File tidak ditemukan: {file_path}")
                return False

            # Buka gambar dengan PIL dan konversi ke RGB
            pil_image = Image.open(file_path).convert('RGB')
            width, height = pil_image.size

            # Peringatan jika ukuran peta di luar spesifikasi
            if not (1000 <= width <= 1500 and 700 <= height <= 1000):
                print(f"Warning: ukuran peta {width}x{height} di luar spesifikasi.")

            # Konversi ke pygame Surface
            data = pil_image.tobytes()
            self.map_image = pygame.image.fromstring(data, (width, height), 'RGB')
            self.map_width, self.map_height = width, height

            # Hitung faktor skala berdasarkan ukuran jendela
            max_w = WINDOW_WIDTH - 2 * MAP_OFFSET[0]  # Lebar maksimal yang tersedia
            max_h = WINDOW_HEIGHT - 2 * MAP_OFFSET[1]  # Tinggi maksimal yang tersedia
            sx = min(1.0, max_w / width)  # Skala horizontal maksimal
            sy = min(1.0, max_h / height)  # Skala vertikal maksimal
            self.scale_factor = min(sx, sy)  # Gunakan skala terkecil untuk mempertahankan aspek rasio

            # Skalakan gambar jika diperlukan
            if self.scale_factor < 1.0:
                sw, sh = int(width * self.scale_factor), int(height * self.scale_factor)
                self.map_image = pygame.transform.scale(self.map_image, (sw, sh))

            # Proses grid jalan
            mask = self._process_road_grid(pil_image)
            self.road_grid = mask

            # Cache semua posisi jalan untuk akses cepat
            self._cached_road_positions = [
                (x, y)
                for y in range(self.map_height)
                for x in range(self.map_width)
                if mask[y, x]  # Hanya ambil piksel yang terdeteksi sebagai jalan
            ]

            # Buat versi scaled road grid untuk tampilan
            sw = int(self.map_width * self.scale_factor)
            sh = int(self.map_height * self.scale_factor)
            mask_img = Image.fromarray((mask * 255).astype('uint8'))  # Konversi mask ke gambar
            mask_img = mask_img.resize((sw, sh), Image.NEAREST)  # Skalakan dengan interpolasi nearest-neighbor
            self.scaled_road_grid = (np.array(mask_img) > 0)  # Konversi kembali ke boolean array

            print(f"Peta berhasil dimuat: {file_path} ({width}x{height})")
            return True
        except Exception as e:
            print(f"Error load map: {e}")
            return False

    def _process_road_grid(self, pil_image: Image.Image) -> np.ndarray:
        """Membuat masker boolean untuk jalan berdasarkan rentang warna"""
        arr = np.array(pil_image)  # Konversi gambar PIL ke numpy array
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]  # Pisahkan channel RGB

        # Buat mask boolean berdasarkan rentang warna yang ditentukan di config
        mask = (
                (r >= ROAD_COLOR_MIN[0]) & (r <= ROAD_COLOR_MAX[0]) &  # Filter channel merah
                (g >= ROAD_COLOR_MIN[1]) & (g <= ROAD_COLOR_MAX[1]) &  # Filter channel hijau
                (b >= ROAD_COLOR_MIN[2]) & (b <= ROAD_COLOR_MAX[2])  # Filter channel biru
        )
        return mask

    def is_road(self, x: int, y: int) -> bool:
        """Memeriksa apakah koordinat tertentu adalah jalan"""
        if self.road_grid is None:
            return False  # Grid belum diinisialisasi

        # Validasi batas koordinat
        if not (0 <= x < self.map_width and 0 <= y < self.map_height):
            return False  # Koordinat di luar batas peta

        return bool(self.road_grid[y, x])  # Akses grid dengan indeks [y,x]

    def get_three_random_distinct(self) -> Optional[Tuple[Tuple[int, int], ...]]:
        """Mengembalikan 3 koordinat jalan berbeda secara acak"""
        if len(self._cached_road_positions) < 3:
            return None  # Tidak cukup titik jalan

        # Pilih 3 posisi unik secara acak dari cache
        return tuple(random.sample(self._cached_road_positions, 3))