import heapq  # Modul untuk struktur data heap (priority queue)
import itertools  # Modul untuk iterator utilitas
from typing import Tuple, List, Optional  # Tipe data untuk type hinting
from map_processor import MapProcessor  # Modul kustom untuk memproses peta


class PathFinder:
    def __init__(self, mp: MapProcessor):
        # Inisialisasi PathFinder dengan MapProcessor
        self.map = mp  # Referensi ke objek pemroses peta
        # 4 arah gerak: kanan, bawah, kiri, atas (dx, dy)
        self.dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        # Counter untuk menjaga stabilitas heap saat nilai prioritas sama
        self._counter = itertools.count()

    def heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> int:
        # Fungsi heuristik Manhattan Distance: |x1-x2| + |y1-y2|
        # Digunakan untuk estimasi biaya dari titik a ke b
        # Admissible (tidak pernah overestimate) untuk grid 4 arah
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def get_neighbors(self, pos: Tuple[int, int]) -> List[Tuple[int, int]]:
        # Mendapatkan semua tetangga valid dari suatu posisi
        x, y = pos  # Unpack koordinat
        neighbors = []  # Inisialisasi list tetangga
        for dx, dy in self.dirs:  # Iterasi semua arah gerak
            nx, ny = x + dx, y + dy  # Hitung koordinat baru
            # Periksa apakah koordinat baru adalah jalan yang bisa dilalui
            if self.map.is_road(nx, ny):
                neighbors.append((nx, ny))  # Tambahkan ke list jika valid
        return neighbors  # Kembalikan list tetangga yang bisa dilalui

    def a_star(self, start: Tuple[int, int], goal: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
        # Implementasi algoritma A* untuk mencari jalur terpendek

        # Kasus khusus: start dan goal sama
        if start == goal:
            return [start]  # Kembalikan jalur tunggal

        # Validasi: pastikan start dan goal adalah jalan yang bisa dilalui
        if not self.map.is_road(*start) or not self.map.is_road(*goal):
            return None  # Tidak ada jalur jika salah satu bukan jalan

        # Inisialisasi open set sebagai min-heap (priority queue)
        open_heap = []
        # Dictionary untuk menyimpan biaya aktual dari start ke node
        g_score = {start: 0}
        # Dictionary untuk menyimpan total estimasi biaya (g(n) + h(n))
        f_score = {start: self.heuristic(start, goal)}
        # Masukkan node awal ke heap: (f_score, counter, node)
        # Counter menjaga urutan saat f_score sama (stabilitas heap)
        heapq.heappush(open_heap, (f_score[start], next(self._counter), start))
        # Dictionary untuk melacak parent node (rekonstruksi jalur)
        came_from = {}
        # Closed set untuk node yang sudah diproses (explored set)
        closed = set()

        # Loop utama selama masih ada node yang perlu diproses
        while open_heap:
            # Pop node dengan f_score terkecil dari heap
            _, _, current = heapq.heappop(open_heap)

            # Lewati node jika sudah diproses (optimasi redundant node)
            if current in closed:
                continue

            # Jika mencapai goal: rekonstruksi jalur
            if current == goal:
                path = []  # Inisialisasi list jalur
                # Telusuri parent node dari goal ke start
                while current in came_from:
                    path.append(current)  # Tambahkan node ke jalur
                    current = came_from[current]  # Pindah ke parent
                path.append(start)  # Tambahkan node start di akhir
                return path[::-1]  # Kembalikan jalur terbalik (start->goal)

            # Tandai node saat ini sebagai sudah diproses
            closed.add(current)

            # Eksplorasi semua tetangga node saat ini
            for nb in self.get_neighbors(current):
                # Lewati tetangga yang sudah diproses
                if nb in closed:
                    continue

                # Hitung biaya sementara dari start ke tetangga
                # (biaya ke current + 1 karena grid dengan bobot seragam)
                tentative_g = g_score[current] + 1

                # Periksa apakah biaya sementara lebih baik dari yang tercatat
                if tentative_g < g_score.get(nb, float('inf')):
                    # Update parent node (jalur terbaik saat ini)
                    came_from[nb] = current
                    # Update biaya aktual
                    g_score[nb] = tentative_g
                    # Update estimasi total biaya (f = g + h)
                    f_score[nb] = tentative_g + self.heuristic(nb, goal)
                    # Dorong node baru ke heap untuk diproses
                    heapq.heappush(open_heap, (f_score[nb], next(self._counter), nb))

        # Tidak ditemukan jalur jika heap kosong
        return None