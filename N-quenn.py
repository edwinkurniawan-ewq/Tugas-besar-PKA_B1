import pygame
import sys
import time
import random
import os
import math

# --- LOGIKA AI PHANES ---
class PhanesAgent:
    def __init__(self, n):
        self.n = n

    def get_conflicts(self, board):
        conflicts = 0
        for i in range(self.n):
            if board[i] == -1: continue
            for j in range(i + 1, self.n):
                if board[j] == -1: continue
                if board[i] == board[j] or abs(board[i] - board[j]) == j - i:
                    conflicts += 1
        return conflicts

    def solve_dfs(self):
        def dfs(col, board):
            if col == self.n: return board
            for row in range(self.n):
                safe = True
                for i in range(col):
                    if board[i] == row or abs(board[i] - row) == col - i:
                        safe = False
                        break
                if safe:
                    board[col] = row
                    res = dfs(col + 1, board)
                    if res: return res
                    board[col] = -1
            return None
        return dfs(0, [-1]*self.n)

    def get_dfs_steps(self):
        steps = []
        restart_flags = []
        board = [-1] * self.n
        steps.append(list(board))
        restart_flags.append(False)

        def dfs(col):
            if col == self.n: return True
            for row in range(self.n):
                safe = True
                for i in range(col):
                    if board[i] == row or abs(board[i] - row) == col - i:
                        safe = False; break
                if safe:
                    board[col] = row
                    steps.append(list(board))
                    restart_flags.append(False)
                    if dfs(col + 1): return True
                    board[col] = -1
                    steps.append(list(board))
                    restart_flags.append(False)
            return False
        dfs(0)
        return steps, restart_flags

    # 1. Steepest-Ascent Hill Climbing (Cek semua tetangga, ambil yang paling rendah konfliknya)
    def get_sahc_steps(self):
        steps = []
        restart_flags = []
        board = [random.randint(0, self.n - 1) for _ in range(self.n)]
        steps.append(list(board))
        restart_flags.append(False)

        while True:
            current_conflicts = self.get_conflicts(board)
            if current_conflicts == 0:
                return steps, restart_flags
            best_conflicts = current_conflicts
            best_boards = []
            for i in range(self.n):
                original_val = board[i]
                for j in range(self.n):
                    if j != original_val:
                        board[i] = j
                        c = self.get_conflicts(board)
                        if c < best_conflicts:
                            best_conflicts = c
                            best_boards = [list(board)]
                        elif c == best_conflicts and best_conflicts < current_conflicts:
                            best_boards.append(list(board))
                board[i] = original_val

            if not best_boards:
                break
            board = random.choice(best_boards)
            steps.append(list(board))
            restart_flags.append(False)
        return steps, restart_flags

    # 2. First-Choice Hill Climbing (Acak tetangga, langsung ambil yang pertama lebih baik)
    def get_fchc_steps(self):
        steps = []
        restart_flags = []
        board = [random.randint(0, self.n - 1) for _ in range(self.n)]
        steps.append(list(board))
        restart_flags.append(False)

        while True:
            current_conflicts = self.get_conflicts(board)
            if current_conflicts == 0:
                return steps, restart_flags

            neighbors = [(col, row) for col in range(self.n) for row in range(self.n) if row != board[col]]
            random.shuffle(neighbors)

            moved = False
            for col, row in neighbors:
                orig_val = board[col]
                board[col] = row
                c = self.get_conflicts(board)
                if c < current_conflicts:
                    steps.append(list(board))
                    restart_flags.append(False)
                    moved = True
                    break
                board[col] = orig_val

            if not moved:
                break
        return steps, restart_flags

    # 3. Random-Restart Hill Climbing
    def get_rhc_steps(self, max_restarts=100):
        steps = []
        restart_flags = []
        for attempt in range(max_restarts):
            board = [random.randint(0, self.n - 1) for _ in range(self.n)]
            steps.append(list(board))
            restart_flags.append(attempt > 0)

            while True:
                current_conflicts = self.get_conflicts(board)
                if current_conflicts == 0:
                    return steps, restart_flags
                best_conflicts = current_conflicts
                best_boards = []
                for i in range(self.n):
                    original_val = board[i]
                    for j in range(self.n):
                        if j != original_val:
                            board[i] = j
                            c = self.get_conflicts(board)
                            if c < best_conflicts:
                                best_conflicts = c
                                best_boards = [list(board)]
                            elif c == best_conflicts and best_conflicts < current_conflicts:
                                best_boards.append(list(board))
                    board[i] = original_val
                
                if not best_boards:
                    break 
                board = random.choice(best_boards)
                steps.append(list(board))
                restart_flags.append(False)
        return steps, restart_flags

    # 4. Min-Conflicts
    def get_mc_steps(self, max_steps=500, max_restarts=50):
        steps = []
        restart_flags = []
        for attempt in range(max_restarts):
            board = []
            # Greedy Initialization
            for col in range(self.n):
                min_c = float('inf')
                best_r = []
                for row in range(self.n):
                    c = 0
                    for prev_col in range(col):
                        pr = board[prev_col]
                        if pr == row or abs(pr - row) == abs(prev_col - col):
                            c += 1
                    if c < min_c:
                        min_c = c
                        best_r = [row]
                    elif c == min_c:
                        best_r.append(row)
                board.append(random.choice(best_r))

            steps.append(list(board))
            restart_flags.append(attempt > 0)

            # Main Min-Conflicts Loop
            for _ in range(max_steps):
                if self.get_conflicts(board) == 0:
                    return steps, restart_flags

                conflicted_cols = []
                for col in range(self.n):
                    row = board[col]
                    for c in range(self.n):
                        if c != col:
                            if board[c] == row or abs(board[c] - row) == abs(c - col):
                                conflicted_cols.append(col)
                                break

                if not conflicted_cols:
                    return steps, restart_flags

                col_to_fix = random.choice(conflicted_cols)
                orig_val = board[col_to_fix]
                min_c = float('inf')
                best_vals = []

                for val in range(self.n):
                    if val == orig_val:
                        continue
                    board[col_to_fix] = val
                    c = self.get_conflicts(board)
                    if c < min_c:
                        min_c = c
                        best_vals = [val]
                    elif c == min_c:
                        best_vals.append(val)

                board[col_to_fix] = random.choice(best_vals)
                steps.append(list(board))
                restart_flags.append(False)

        return steps, restart_flags

    # Bantuan Tsaritsa (1 langkah sepadan dengan algoritma tandingan)
    def get_tsaritsa_hint(self, current_board, algo="MC"):
        board = list(current_board)
        current_c = self.get_conflicts(board)
        if current_c == 0:
            return None, "Posisi semua Gnosis sudah aman!"

        # Strategi sepadan DFS
        if algo == "DFS":
            for col in range(self.n):
                has_conflict = False
                for prev_c in range(col):
                    if board[prev_c] == board[col] or abs(board[prev_c] - board[col]) == col - prev_c:
                        has_conflict = True
                        break
                
                if has_conflict:
                    for r in range(self.n):
                        safe = True
                        for prev_c in range(col):
                            if board[prev_c] == r or abs(board[prev_c] - r) == col - prev_c:
                                safe = False
                                break
                        if safe:
                            return [(col, r)], f"Bantuan (DFS): Geser kolom {col+1} ke baris {r+1} (aman dari kiri)."
            algo = "RHC"

        # Strategi sepadan First-Choice Hill Climbing
        if algo == "FCHC":
            neighbors = [(col, r) for col in range(self.n) for r in range(self.n) if r != board[col]]
            random.shuffle(neighbors)
            for col, r in neighbors:
                orig_r = board[col]
                board[col] = r
                c = self.get_conflicts(board)
                board[col] = orig_r
                if c < current_c:
                    return [(col, r)], f"Bantuan (FCHC): Pilihan pertama lebih baik -> kolom {col+1} ke baris {r+1} (konflik {c})."
            col = random.randint(0, self.n - 1)
            r = (board[col] + 1) % self.n
            return [(col, r)], f"Bantuan (FCHC): Terjebak Local Optimum! Geser paksa kolom {col+1} ke baris {r+1}."

        # Strategi sepadan Steepest-Ascent & Restart Hill Climbing
        if algo in ["SAHC", "RHC"]:
            best_c = current_c
            best_moves = []
            for col in range(self.n):
                orig_r = board[col]
                for r in range(self.n):
                    if r != orig_r:
                        board[col] = r
                        c = self.get_conflicts(board)
                        if c < best_c:
                            best_c = c
                            best_moves = [(col, r)]
                        elif c == best_c and best_c < current_c:
                            best_moves.append((col, r))
                board[col] = orig_r

            if best_moves:
                col, r = random.choice(best_moves)
                return [(col, r)], f"Bantuan ({algo}): Geser kolom {col+1} ke baris {r+1} (konflik turun jadi {best_c})."
            else:
                if algo == "SAHC":
                    col = random.randint(0, self.n - 1)
                    r = (board[col] + 1) % self.n
                    return [(col, r)], f"Bantuan (SAHC): Terjebak Local Optimum! Geser paksa kolom {col+1} ke baris {r+1}."
                else:
                    cols = random.sample(range(self.n), min(2, self.n))
                    moves = []
                    for c_idx in cols:
                        new_r = (board[c_idx] + random.randint(1, self.n - 1)) % self.n
                        moves.append((c_idx, new_r))
                    return moves, f"Bantuan (RHC Restart): Acak ulang {len(moves)} Gnosis untuk keluar dari jalan buntu!"

        # Strategi sepadan Min-Conflicts (Default Solo & Lawan MC)
        conflicted_cols = []
        for col in range(self.n):
            row = board[col]
            for c in range(self.n):
                if c != col:
                    if board[c] == row or abs(board[c] - row) == abs(c - col):
                        conflicted_cols.append(col)
                        break

        if conflicted_cols:
            col_to_fix = random.choice(conflicted_cols)
            min_c = float('inf')
            best_rows = []
            orig_r = board[col_to_fix]
            for r in range(self.n):
                if r == orig_r: continue
                board[col_to_fix] = r
                c = self.get_conflicts(board)
                if c < min_c:
                    min_c = c
                    best_rows = [r]
                elif c == min_c:
                    best_rows.append(r)
            board[col_to_fix] = orig_r
            best_r = random.choice(best_rows)
            return [(col_to_fix, best_r)], f"Bantuan (MC): Geser kolom {col_to_fix+1} ke baris {best_r+1} (konflik minimal)."

        return None, "Tidak ada langkah bantuan yang diperlukan."


# --- ANTARMUKA GRAFIS PYGAME ---
pygame.init()

# Setup Layar Fleksibel / Resizable
screen = pygame.display.set_mode((1200, 700), pygame.RESIZABLE)
pygame.display.set_caption("Tsaritsa: Searching for Gnosis")
is_fullscreen = False

base_path = os.path.dirname(os.path.abspath(__file__))
asset_folder = "Assets"

gnosis_filenames = [
    "gnosis_Anemo.png", "gnosis_Cryo.png", "gnosis_Dendro.png", "gnosis_Electro.png",
    "gnosis_Geo.png", "gnosis_hydro.png", "gnosis_Hydro-focalors.png", "gnosis_pyro.png"
]
gnosis_images = []
for filename in gnosis_filenames:
    try:
        img_path = os.path.join(base_path, asset_folder, filename)
        img = pygame.image.load(img_path).convert_alpha()
        gnosis_images.append(img)
    except Exception:
        gnosis_images.append(None)

# --- 2. Memuat Gambar Karakter Visual Novel (Berbagai Ekspresi) ---
phanes_sprites = {}
tsaritsa_sprites = {}

phanes_files = {
    "Mengejek": "Phanes_Taunting_Right.png",
    "Bingung": "Phanes_Confused_Front.png",
    "Santai": "Phanes_Shrug_Front.png",
    "Menatap": "Phanes_Stare_Front.png",
    "Tersinggung": "Phanes_Offended_Front.png",
    "Pergi": "Phanes_Leaving_Left.png",
    "Buka_Portal": "Phanes_Leaving_Open_Portal_Left.png",
    "Tutup_Portal": "Phanes_Leaving_Closed_Portal.png",
    "Defeat": "Phanes_Defeat_Front.png",
    "Terluka": "Phanes_Injured_Front.png",
    "Analisis": "Phanes_Analyzing_Front.png",
    "Menanya": "Phanes_Questioning_Front.png",
    "Terhibur": "Phanes_Amuse_Front.png",
    "Polos": "Phanes_Deadpan_Front.png",
    "Memahami": "Phanes_Understanding_Front.png",
    "Healing": "Phanes_Healing_Front.png",
    "Power": "Phanes_Transform_Front.png"
}

tsaritsa_files = {
    "Menahan": "Tsaritsa_Grief_Left.png",
    "Murka": "Tsaritsa_Angry_Left.png",
    "Sabar": "Tsaritsa_Closed_Eyes_Right.png",
    "Merenung": "Tsaritsa_Reminiscing_Right.png",
    "Santai": "Tsaritsa_Focus_Left.png",
    "Defeat": "Tsaritsa_Defeat_Left.png",
    "Meraih": "Tsaritsa_Reaching_Left.png",
    "Manifestasi": "Tsaritsa_Energy_Left.png",
    "Summon_Spear": "Tsaritsa_Spear_Left.png",
    "Hold_Spear": "Tsaritsa_HoldSpear_Left.png",
    "Point_Spear": "Tsaritsa_PointingSpear_Left.png"
}

for expr, filename in phanes_files.items():
    try:
        path = os.path.join(base_path, asset_folder, filename)
        phanes_sprites[expr] = pygame.image.load(path).convert_alpha()
    except Exception:
        phanes_sprites[expr] = None

for expr, filename in tsaritsa_files.items():
    try:
        path = os.path.join(base_path, asset_folder, filename)
        tsaritsa_sprites[expr] = pygame.image.load(path).convert_alpha()
    except Exception:
        tsaritsa_sprites[expr] = None

# --- 3. Memuat Background per Situasi ---
bg_files = {
    "VN_STORY": "Intro_BG.png",
    "SOLO_VICTORY_VN": "Outro_BG.png",
    "MENU": "Menu_BG.png",
    "SOLO": "Player_BG.png",
    "VS_MENU": "Player_Agent_BG.png",
    "VS_AGENT_PLAY": "Player_Agent_BG.png",
    "CLASH_MENU": "Agent_Agent_BG.png",
    "CLASH_PLAY": "Agent_Agent_BG.png",
}

raw_backgrounds = {}
scaled_bg_cache = {}

for state_key, filename in bg_files.items():
    try:
        bg_path = os.path.join(base_path, asset_folder, filename)
        raw_backgrounds[state_key] = pygame.image.load(bg_path).convert()
    except Exception:
        raw_backgrounds[state_key] = None


COLOR_BG = (15, 20, 30)
COLOR_TILE_DARK = (30, 40, 60)
COLOR_TILE_LIGHT = (50, 65, 90)
COLOR_TSARITSA = (150, 230, 255)
COLOR_GNOSIS = (70, 150, 170)
COLOR_TEXT = (220, 230, 240)
COLOR_BTN = (48, 128, 178)
COLOR_BTN_HOVER = (78, 172, 224)
COLOR_BTN_SELECTED = (32, 152, 198)
COLOR_BTN_HINT = (40, 120, 140)
COLOR_BTN_HINT_HOVER = (60, 155, 180)
COLOR_BTN_DISABLED = (45, 50, 60)
COLOR_DANGER = (180, 50, 50)
COLOR_SUCCESS = (90, 220, 130)

def _load_game_font(size, bold=False, fallback_family="cambria"):
    asset_dir = os.path.join(base_path, asset_folder)
    font_candidates = [
        os.path.join(asset_dir, "hywenhei_Genshin.ttf"),
        os.path.join(base_path, "hywenhei_Genshin.ttf"),
    ]
    if os.path.isdir(asset_dir):
        for fname in sorted(os.listdir(asset_dir)):
            lower = fname.lower()
            if lower.endswith(".ttf") and ("wenhei" in lower or "genshin" in lower or "hy" in lower):
                font_candidates.append(os.path.join(asset_dir, fname))
        for fname in sorted(os.listdir(asset_dir)):
            if fname.lower().endswith(".ttf"):
                font_candidates.append(os.path.join(asset_dir, fname))

    seen = set()
    for f_path in font_candidates:
        norm = os.path.abspath(f_path)
        if norm in seen:
            continue
        seen.add(norm)
        if os.path.isfile(norm):
            try:
                f_obj = pygame.font.Font(norm, size)
                f_obj.set_bold(bold)
                if size == 32:
                    print(f"[FONT] Loaded '{norm}' (size={size})")
                return f_obj
            except Exception as exc:
                if size == 32:
                    print(f"[FONT] Failed '{norm}': {exc}")

    matched = pygame.font.match_font(["hywenhei", "zh-cn", fallback_family])
    if matched:
        f_obj = pygame.font.Font(matched, size)
        f_obj.set_bold(bold)
        if size == 32:
            print(f"[FONT] Matched system font '{matched}'")
        return f_obj
    if size == 32:
        print(f"[FONT] Using fallback SysFont '{fallback_family}' (asset_dir='{asset_dir}')")
    return pygame.font.SysFont(fallback_family, size, bold=bold)


font_title = _load_game_font(32, bold=True)
font_vn_name = _load_game_font(26, bold=True)
font_subtitle = _load_game_font(22, bold=True)
font_text = _load_game_font(18, bold=False)
font_small = _load_game_font(15, bold=False)
font_tiny = _load_game_font(13, bold=False)
font_btn = _load_game_font(16, bold=False)
font_btn_small = _load_game_font(14, bold=False)


def render_outlined_text(font_obj, text, text_color, outline_color=(0, 0, 0), outline_px=2):
    base_surf = font_obj.render(text, True, text_color)
    w, h = base_surf.get_size()
    out_surf = pygame.Surface((w + outline_px * 2, h + outline_px * 2), pygame.SRCALPHA)
    for dx in range(-outline_px, outline_px + 1):
        for dy in range(-outline_px, outline_px + 1):
            if dx == 0 and dy == 0:
                continue
            if dx * dx + dy * dy <= outline_px * outline_px + 1:
                edge_s = font_obj.render(text, True, outline_color)
                out_surf.blit(edge_s, (outline_px + dx, outline_px + dy))
    out_surf.blit(base_surf, (outline_px, outline_px))
    return out_surf


def draw_state_background(surface, state_key, dark_overlay_alpha=85):
    w, h = surface.get_width(), surface.get_height()
    raw_bg = raw_backgrounds.get(state_key)

    if raw_bg is None:
        surface.fill(COLOR_BG)
        return

    cache_key = (state_key, w, h, dark_overlay_alpha)
    if cache_key not in scaled_bg_cache:
        bg_surf = pygame.transform.smoothscale(raw_bg, (w, h))
        if dark_overlay_alpha > 0:
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((10, 15, 25, dark_overlay_alpha))
            bg_surf.blit(overlay, (0, 0))
        scaled_bg_cache[cache_key] = bg_surf

    surface.blit(scaled_bg_cache[cache_key], (0, 0))


# --- EFEK SALJU (CRYO SNOWFALL) ---
class SnowEffect:
    def __init__(self, count=95, width=1200, height=700):
        self.width = max(1, width)
        self.height = max(1, height)
        self.flakes = [self._make_flake(random_y=True) for _ in range(count)]
        self.flake_surfaces = {}

    def _get_flake_surface(self, radius, alpha):
        key = (radius, alpha)
        if key not in self.flake_surfaces:
            size = radius * 2 + 2
            surf = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(surf, (235, 248, 255, alpha), (radius + 1, radius + 1), radius)
            self.flake_surfaces[key] = surf
        return self.flake_surfaces[key]

    def _make_flake(self, random_y=False):
        radius = random.choice([2, 2, 3, 4])
        alpha = random.choice([130, 165, 200, 230])
        return {
            "x": random.uniform(0, self.width),
            "y": random.uniform(0, self.height) if random_y else random.uniform(-25, -4),
            "r": radius,
            "vy": random.uniform(0.7, 2.1) * (radius / 2.5),
            "vx": random.uniform(-0.4, 0.4),
            "phase": random.uniform(0, 2 * math.pi),
            "alpha": alpha,
        }

    def resize(self, width, height):
        self.width = max(1, width)
        self.height = max(1, height)
        for f in self.flakes:
            if f["x"] > self.width:
                f["x"] = random.uniform(0, self.width)
            if f["y"] > self.height:
                f["y"] = random.uniform(0, self.height)

    def update(self):
        for f in self.flakes:
            f["phase"] += 0.03
            f["x"] += f["vx"] + 0.35 * math.sin(f["phase"])
            f["y"] += f["vy"]

            if f["x"] < -10:
                f["x"] = self.width + 10
            elif f["x"] > self.width + 10:
                f["x"] = -10

            if f["y"] > self.height + 10:
                f.update(self._make_flake(random_y=False))

    def draw(self, surface):
        for f in self.flakes:
            surf = self._get_flake_surface(f["r"], f["alpha"])
            surface.blit(surf, (int(f["x"]), int(f["y"])))


class GameGUI:
    def __init__(self):
        self.available_sizes = [4, 5, 6, 7, 8, 9, 10, 11, 12]
        self.size_index = 4 
        self.n = self.available_sizes[self.size_index]
        self.agent = PhanesAgent(self.n)
        
        self.snow = SnowEffect(count=95, width=screen.get_width(), height=screen.get_height())
        
        self.state = "VN_STORY"
        self.dialogues = [
            ("Phanes", "Mengejek", "Akhirnya."),
            ("Phanes", "Mengejek", "Tubuh Descender Ke-3 berhasil saya bagi menjadi 8 bagian."),
            ("Tsaritsa", "Menahan", "..."),
            ("Phanes", "Mengejek", "Papan ini merepresentasikan posisi bagian-bagian tubuh Descender Ke-3 di seluruh penjuru Teyvat."),
            ("Phanes", "Mengejek", "Namun karena kekuatan yang tersimpan dalam tiap bagian terlalu kuat..."),
            ("Phanes", "Mengejek", "Bagian nya harus disebar diposisi yang spesifik, Heh. Bahkan dalam kematiannya dia tetap menjadi beban di hadapan saya-"),
            ("Tsaritsa", "Menahan", "Cukup."),
            ("Phanes", "Bingung", "Hm?"),
            ("Tsaritsa", "Menahan", "Setiap kata yang keluar dari mulut mu adalah ejekan terhadap pengorbanannya."),
            ("Phanes", "Santai", "Ah, saya lupa. Sebagai syarat dapat membagi tubuhnya adalah untuk membangkitkan kamu kembali."),
            ("Phanes", "Santai", "Tapi kenapa kamu marah?"),
            ("Phanes", "Santai", "Saya telah membangkitkan kamu kembali, harusnya kamu bersyukur-"),
            ("Tsaritsa", "Menahan", "BERSYUKUR?!"),
            ("Tsaritsa", "Menahan", "SETELAH KAMU MEMBUNUH SUAMI DAN ANAKKU?!"),
            ("Phanes", "Santai", "..."),
            ("Phanes", "Menatap", "Apa yang kamu dan dia lakukan mengancam kehidupan manusia. Yang saya lakukan adalah akibat dari rasa ''Cinta'' saya terhadap manusia."),
            ("Tsaritsa", "Menahan", "''Cinta''?"),
            ("Tsaritsa", "Menahan", "Perbuatan dan tindakan mu selama ini hanya siklus untuk menggambarkan kamu adalah pahlawan. Tapi kenyataan nya adalah kamu adalah sebab dari kesengsaraan manusia."),
            ("Tsaritsa", "Murka", "Bahkan kamu tidak mengetahui arti sebenarnya dari ''Cinta'' Phanes."),
            ("Phanes", "Tersinggung", "..."),
            ("Phanes", "Tersinggung", "Jaga"),
            ("Phanes", "Tersinggung", "Jaga mulutmu"),
            ("Tsaritsa", "Murka", "Aku akan mengumpulkan semua 8 bagian itu. Tidak peduli seberapa sulit jalannya, seberapa banyak rintangan, dan seberapa banyak kau menghalangiku."),
            ("Phanes", "Tersinggung", "Hmph."),
            ("Phanes", "Pergi", "Silahkan dan coba."),
            ("Phanes", "Buka_Portal", ""),
            ("Phanes", "Tutup_Portal", ""),
            ("Tsaritsa", "Murka", "..."),
            ("Tsaritsa", "Menahan", "..."),
            ("Tsaritsa", "Sabar", "..."),
            ("Tsaritsa", "Merenung", "█████████")
        ]
        self.dialogue_idx = 0

        self.solo_victory_shown = False
        self.solo_victory_idx = 0
        self.solo_victory_fade_start = 0.0
        self.solo_victory_fade_duration = 2.0  # Jeda 2 detik dengan animasi fade sebelum outro
        self.outro_fade_in_start = 0.0
        self.outro_fade_in_duration = 0.45
        self.solo_victory_dialogues = [
            ("Phanes", "Terluka", "Saya tidak menyangka kamu dapat mengumpulkan seluruh bagian yang telah disebar di Teyvat.."),
            ("Tsaritsa", "Murka", "Dan dengan nya, Saya membuat senjata yang akan mengalahkan mu."),
            ("Tsaritsa", "Meraih", ""),
            ("Tsaritsa", "Manifestasi", ""),
            ("Tsaritsa", "Summon_Spear", ""),
            ("Tsaritsa", "Hold_Spear", ""),
            ("Phanes", "Analisis", "(Saya bisa merasakan kekuatan yang dimiliki senjata itu.)"),
            ("Phanes", "Analisis", "(Jadi dia mengunakan bagian-bagian Descender Ke-3 untuk mengamplifikasi kekuatan yang bisa dikeluarkan..)"),
            ("Phanes", "Menanya", "Dan kamu pikir kekuatan itu cupuk untuk mengalahkan ku?"),
            ("Tsaritsa", "Hold_Spear", "Aku tidak hanya yakin-"),
            ("Tsaritsa", "Point_Spear", "Tapi jamin ini lebih dari cukup."),
            ("Phanes", "Terhibur", "heh"),
            ("Phanes", "Terhibur", "Dan apa yang akan kau capai dalam membunuh ku-"),
            ("Tsaritsa", "Point_Spear", "Membunuh?"),
            ("Tsaritsa", "Point_Spear", "Kematian adalah sesuatu yang terlalu ringan untuk apa yang telah tersiksa karena tindakan mu, Phanes."),
            ("Tsaritsa", "Point_Spear", "Tidak, setelah mengalahkan mu. Saya akan mengubah aturan dan sistem yang mengendalikan dunia ini dan membuktikan ''Cinta'' yang sebenernya."),
            ("Phanes", "Polos", "..."),
            ("Phanes", "Memahami", "Jadi seperti itu.."),
            ("Phanes", "Healing", "Baiklah, Anastasya Feodorovna Snezhnaya."),
            ("Phanes", "Power", "Mari kita lihat ''Cinta'' mana yang akan menang")
        ]
        
        self.board = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.board_agent = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.vs_winner = None
        
        self.message = ""
        self.animation_steps = []
        self.anim_index = 0
        self.last_update_time = 0
        self.anim_speed = 100
        self.active_algo = ""
        self.active_level = ""
        
        # --- VARIABEL MODE 3: AGENT VS AGENT (DUAL BOARD BENCHMARK) ---
        self.clash_algo1 = "DFS"
        self.clash_algo2 = "SAHC"
        self.clash_board1 = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.clash_board2 = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.clash_steps1 = []
        self.clash_steps2 = []
        self.clash_restart_flags1 = []
        self.clash_restart_flags2 = []
        self.clash_restarts1 = 0
        self.clash_restarts2 = 0
        self.clash_conflict_hist1 = []
        self.clash_conflict_hist2 = []
        self.clash_idx1 = 0
        self.clash_idx2 = 0
        self.clash_speed1 = 100
        self.clash_speed2 = 100
        self.clash_last_tick1 = 0
        self.clash_last_tick2 = 0
        self.clash_start_time = 0.0
        self.clash_elapsed1 = 0.0
        self.clash_elapsed2 = 0.0
        self.clash_calc_time1 = 0.0
        self.clash_calc_time2 = 0.0
        self.clash_done1 = False
        self.clash_done2 = False
        self.clash_solved1 = False
        self.clash_solved2 = False
        self.clash_first_winner = None
        
        # Rect tombol pilihan Agent vs Agent & Solo vs Phanes
        self.clash_btn_left_rects = {}
        self.clash_btn_right_rects = {}
        self.vs_btn_rects = {}
        self.btn_start_clash_rect = pygame.Rect(0,0,0,0)
        self.btn_rematch_clash_rect = pygame.Rect(0,0,0,0)
        
        # Variabel Bantuan Tsaritsa
        self.max_hints = 3
        self.hints_left = self.max_hints
        self.last_hint_cells = []
        
        # Variabel Timer Player
        self.player_start_time = 0.0
        self.player_timer = 0.0
        
        # Penampung Rect Tombol Dinamis
        self.btn_hint_rect = pygame.Rect(0,0,0,0)
        self.btn_acak_rect = pygame.Rect(0,0,0,0)
        self.btn_reset_rect = pygame.Rect(0,0,0,0)
        self.btn_back_rect = pygame.Rect(0,0,0,0)
        self.btn_skip_vn_rect = pygame.Rect(0,0,0,0)

    def update_board_size(self):
        self.agent = PhanesAgent(self.n)
        self.board = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.board_agent = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.clash_board1 = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.clash_board2 = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.hints_left = self.max_hints
        self.last_hint_cells = []

    def get_algo_steps_and_speed(self, algo):
        if algo == "DFS":
            steps, r_flags = self.agent.get_dfs_steps()
            return steps, r_flags, 15
        elif algo == "SAHC":
            steps, r_flags = self.agent.get_sahc_steps()
            return steps, r_flags, 120
        elif algo == "FCHC":
            steps, r_flags = self.agent.get_fchc_steps()
            return steps, r_flags, 120
        elif algo == "RHC":
            steps, r_flags = self.agent.get_rhc_steps()
            return steps, r_flags, 70
        elif algo == "MC":
            steps, r_flags = self.agent.get_mc_steps()
            return steps, r_flags, 120
        return [], [], 100

    def start_agent_clash(self):
        self.state = "CLASH_PLAY"
        
        t0 = time.perf_counter()
        self.clash_steps1, self.clash_restart_flags1, self.clash_speed1 = self.get_algo_steps_and_speed(self.clash_algo1)
        self.clash_calc_time1 = time.perf_counter() - t0
        
        t1 = time.perf_counter()
        self.clash_steps2, self.clash_restart_flags2, self.clash_speed2 = self.get_algo_steps_and_speed(self.clash_algo2)
        self.clash_calc_time2 = time.perf_counter() - t1

        self.clash_board1 = list(self.clash_steps1[0]) if self.clash_steps1 else [0]*self.n
        self.clash_board2 = list(self.clash_steps2[0]) if self.clash_steps2 else [0]*self.n
        
        self.clash_restarts1 = 0
        self.clash_restarts2 = 0
        self.clash_conflict_hist1 = [self.agent.get_conflicts(self.clash_board1)]
        self.clash_conflict_hist2 = [self.agent.get_conflicts(self.clash_board2)]
        
        self.clash_idx1 = 1
        self.clash_idx2 = 1
        now_ms = pygame.time.get_ticks()
        self.clash_last_tick1 = now_ms
        self.clash_last_tick2 = now_ms
        
        self.clash_start_time = time.perf_counter()
        self.clash_elapsed1 = 0.0
        self.clash_elapsed2 = 0.0
        
        self.clash_done1 = (len(self.clash_steps1) <= 1)
        self.clash_done2 = (len(self.clash_steps2) <= 1)
        self.clash_solved1 = (-1 not in self.clash_board1 and self.agent.get_conflicts(self.clash_board1) == 0)
        self.clash_solved2 = (-1 not in self.clash_board2 and self.agent.get_conflicts(self.clash_board2) == 0)
        self.clash_first_winner = None
        
        if self.clash_solved1:
            self.clash_first_winner = f"{self.clash_algo1} (Kiri)"
        elif self.clash_solved2:
            self.clash_first_winner = f"{self.clash_algo2} (Kanan)"
            
        self.message = f"Duel Berlangsung: {self.clash_algo1} vs {self.clash_algo2}!"

    def apply_tsaritsa_hint(self):
        if self.hints_left <= 0:
            self.message = "Energi Cryo Tsaritsa habis!\nTidak ada sisa bantuan tersisa."
            return

        if self.agent.get_conflicts(self.board) == 0:
            self.message = "Papan sudah aman tanpa konflik!"
            return

        algo_to_use = self.active_algo if self.state == "VS_AGENT_PLAY" else "MC"
        moves, hint_msg = self.agent.get_tsaritsa_hint(self.board, algo=algo_to_use)

        if moves:
            for col, row in moves:
                self.board[col] = row
            self.hints_left -= 1
            self.last_hint_cells = list(moves)
            
            c = self.agent.get_conflicts(self.board)
            if c == 0:
                if self.state == "SOLO":
                    self.message = "Kemenangan Mutlak!\nSemua Gnosis telah dikumpulkan!"
                elif self.state == "VS_AGENT_PLAY":
                    self.vs_winner = "Player"
                    self.message = f"KAMU MENANG! Berhasil menaklukkan Phanes ({self.active_level})!"
            else:
                self.message = f"{hint_msg}\nSisa konflik: {c}"
        self.trigger_solo_victory_if_ready()

    def trigger_solo_victory_if_ready(self):
        if self.state == "SOLO" and not self.solo_victory_shown:
            c = self.agent.get_conflicts(self.board)
            if -1 not in self.board and c == 0:
                self.solo_victory_shown = True
                self.solo_victory_idx = 0
                self.solo_victory_fade_start = time.perf_counter()
                self.state = "SOLO_VICTORY_FADE"
                self.message = "Kemenangan Mutlak!\nSemua Gnosis telah dikumpulkan!"

    def draw_skip_button(self):
        w = screen.get_width()
        self.btn_skip_vn_rect = pygame.Rect(w - 150, 25, 115, 38)
        self.draw_button(
            self.btn_skip_vn_rect,
            "Skip",
            custom_color=(28, 52, 85),
            custom_hover=(55, 105, 155),
            small_font=True,
            icon_kind="skip",
            alpha_scale=0.58,
        )

    def draw_solo_victory_fade(self):
        self.draw_solo()
        w, h = screen.get_width(), screen.get_height()
        elapsed = time.perf_counter() - self.solo_victory_fade_start
        progress = min(1.0, max(0.0, elapsed / self.solo_victory_fade_duration))
        alpha = int(255 * (progress ** 1.3))

        fade_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        fade_surf.fill((8, 12, 20, alpha))
        screen.blit(fade_surf, (0, 0))

    def draw_solo_victory_vn(self):
        draw_state_background(screen, "SOLO_VICTORY_VN", dark_overlay_alpha=45)
        w, h = screen.get_width(), screen.get_height()

        speaker, expression, text = self.solo_victory_dialogues[self.solo_victory_idx]
        self.draw_character(speaker, expression, y_offset=4, x_offset=-45)

        is_phanes_speaker = (speaker == "Phanes")
        if is_phanes_speaker:
            name_fill = (195, 148, 32, 175)
            name_border = (255, 215, 95, 235)
            box_fill = (62, 46, 12, 165)
            box_border = (245, 198, 72, 215)
        else:
            name_fill = (95, 195, 235, 175)
            name_border = (195, 245, 255, 235)
            box_fill = (18, 56, 78, 165)
            box_border = (155, 232, 255, 215)

        name_rect = pygame.Rect(50, h - 200, 200, 40)
        name_box_surf = pygame.Surface((name_rect.width, name_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(name_box_surf, name_fill, name_box_surf.get_rect(), border_radius=10)
        pygame.draw.rect(name_box_surf, name_border, name_box_surf.get_rect(), 2, border_radius=10)
        screen.blit(name_box_surf, name_rect.topleft)

        name_surf = font_vn_name.render(speaker, True, (255, 255, 255))
        screen.blit(name_surf, (name_rect.x + 20, name_rect.y + 5))

        tb_surface = pygame.Surface((w - 100, 130), pygame.SRCALPHA)
        tb_surface.fill(box_fill)
        pygame.draw.rect(tb_surface, box_border, tb_surface.get_rect(), 2, border_radius=8)
        screen.blit(tb_surface, (50, h - 150))

        words = text.split(' ')
        lines = []
        current_line = ""
        for word in words:
            if font_text.size(current_line + word)[0] < w - 150:
                current_line += word + " "
            else:
                lines.append(current_line)
                current_line = word + " "
        lines.append(current_line)

        for i, line in enumerate(lines):
            text_surf = font_text.render(line, True, COLOR_TEXT)
            screen.blit(text_surf, (70, h - 130 + (i * 25)))

        hint_base = font_text.render("[Klik / Tekan Spasi untuk lanjut]", True, (255, 255, 255))
        hint = pygame.Surface(hint_base.get_size(), pygame.SRCALPHA)
        hint.blit(hint_base, (0, 0))
        hint.fill((255, 255, 255, 165), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(hint, (w - 50 - 16 - hint.get_width(), h - 20 - 10 - hint.get_height()))

        self.draw_skip_button()

        # Fade-in halus saat baru masuk ke outro setelah jeda 2 detik
        fade_in_elapsed = time.perf_counter() - self.outro_fade_in_start
        if 0.0 <= fade_in_elapsed < self.outro_fade_in_duration:
            in_alpha = int(255 * (1.0 - (fade_in_elapsed / self.outro_fade_in_duration)))
            in_surf = pygame.Surface((w, h), pygame.SRCALPHA)
            in_surf.fill((8, 12, 20, in_alpha))
            screen.blit(in_surf, (0, 0))

    def advance_solo_victory_vn(self):
        self.solo_victory_idx += 1
        if self.solo_victory_idx >= len(self.solo_victory_dialogues):
            self.state = "SOLO"

    def draw_character(self, name, expression, y_offset=0, x_offset=0):
        w, h = screen.get_width(), screen.get_height()
        is_phanes = (name == "Phanes")
        x_pos = (150 if is_phanes else w - 400) + x_offset
        y_pos = 150 + y_offset
        
        sprite_dict = phanes_sprites if is_phanes else tsaritsa_sprites
        img = sprite_dict.get(expression)
        if not img:
            img = next(iter(sprite_dict.values())) if sprite_dict else None
        
        if img:
            scaled = pygame.transform.smoothscale(img, (450, 400))
            screen.blit(scaled, (x_pos, y_pos))
        else:
            color = (60, 70, 90) if is_phanes else (100, 140, 160)
            pygame.draw.ellipse(screen, color, (x_pos, y_pos + 150, 250, 350))
            pygame.draw.circle(screen, color, (x_pos + 125, y_pos + 100), 70)

    def draw_vn_scene(self):
        draw_state_background(screen, "VN_STORY", dark_overlay_alpha=45)
        w, h = screen.get_width(), screen.get_height()
        
        speaker, expression, text = self.dialogues[self.dialogue_idx]
        self.draw_character(speaker, expression)
        
        is_phanes_speaker = (speaker == "Phanes")
        if is_phanes_speaker:
            name_fill = (195, 148, 32, 175)
            name_border = (255, 215, 95, 235)
            box_fill = (62, 46, 12, 165)
            box_border = (245, 198, 72, 215)
        else:
            name_fill = (95, 195, 235, 175)
            name_border = (195, 245, 255, 235)
            box_fill = (18, 56, 78, 165)
            box_border = (155, 232, 255, 215)

        name_rect = pygame.Rect(50, h - 200, 200, 40)
        name_box_surf = pygame.Surface((name_rect.width, name_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(name_box_surf, name_fill, name_box_surf.get_rect(), border_radius=10)
        pygame.draw.rect(name_box_surf, name_border, name_box_surf.get_rect(), 2, border_radius=10)
        screen.blit(name_box_surf, name_rect.topleft)
        
        name_surf = font_vn_name.render(speaker, True, (255, 255, 255))
        screen.blit(name_surf, (name_rect.x + 20, name_rect.y + 5))

        tb_surface = pygame.Surface((w - 100, 130), pygame.SRCALPHA)
        tb_surface.fill(box_fill)
        pygame.draw.rect(tb_surface, box_border, tb_surface.get_rect(), 2, border_radius=8)
        screen.blit(tb_surface, (50, h - 150))
        
        words = text.split(' ')
        lines = []
        current_line = ""
        for word in words:
            if font_text.size(current_line + word)[0] < w - 150:
                current_line += word + " "
            else:
                lines.append(current_line)
                current_line = word + " "
        lines.append(current_line)
        
        for i, line in enumerate(lines):
            text_surf = font_text.render(line, True, COLOR_TEXT)
            screen.blit(text_surf, (70, h - 130 + (i * 25)))

        hint_base = font_text.render("[Klik / Tekan Spasi untuk lanjut]", True, (255, 255, 255))
        hint = pygame.Surface(hint_base.get_size(), pygame.SRCALPHA)
        hint.blit(hint_base, (0, 0))
        hint.fill((255, 255, 255, 165), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(hint, (w - 50 - 16 - hint.get_width(), h - 20 - 10 - hint.get_height()))

        self.draw_skip_button()

    def draw_empty_target(self, x, y, size):
        m = size * 0.35
        points = [(x + size/2, y + m), (x + size - m, y + size/2),
                  (x + size/2, y + size - m), (x + m, y + size/2)]
        pygame.draw.polygon(screen, COLOR_GNOSIS, points, max(1, int(size*0.05)))

    def draw_gnosis_piece(self, x, y, size, col_index):
        img = gnosis_images[col_index % len(gnosis_images)]
        if img:
            img_size = int(size * 0.8) 
            scaled_img = pygame.transform.smoothscale(img, (img_size, img_size))
            img_x = x + (size - img_size) // 2
            img_y = y + (size - img_size) // 2
            screen.blit(scaled_img, (img_x, img_y))
        else:
            m = size * 0.2
            points = [
                (x + m, y + size - m), (x + size - m, y + size - m), 
                (x + size - m*0.8, y + m*1.2), (x + size*0.7, y + size*0.5), 
                (x + size/2, y + m), (x + size*0.3, y + size*0.5), 
                (x + m*0.8, y + m*1.2)
            ]
            pygame.draw.polygon(screen, COLOR_TSARITSA, points)
            pygame.draw.polygon(screen, (255, 255, 255), points, max(1, int(size*0.03)))

    def draw_gameplay_characters(self, phanes_expr, tsaritsa_expr=None, tsaritsa_on_left=False):
        w, h = screen.get_width(), screen.get_height()
        
        # 1. Phanes di Kiri Atas
        p_img = phanes_sprites.get(phanes_expr) or phanes_sprites.get("Mengejek")
        if p_img:
            scaled_p = pygame.transform.smoothscale(p_img, (180, 160))
            screen.blit(scaled_p, (20, 20))
            lbl_p = render_outlined_text(font_text, "Phanes", (255, 95, 95), (0, 0, 0), outline_px=2)
            screen.blit(lbl_p, (18, 183))

        # 2. Tsaritsa
        if tsaritsa_expr:
            t_img = tsaritsa_sprites.get(tsaritsa_expr) or tsaritsa_sprites.get("Murka")
            if t_img:
                scaled_t = pygame.transform.smoothscale(t_img, (180, 160))
                if tsaritsa_on_left:
                    t_x = 20
                    t_y = h - 220
                    lbl_x = 20
                    lbl_y = h - 60
                else:
                    t_x = w - 200
                    t_y = h - 220
                    lbl_x = w - 200
                    lbl_y = h - 60
                
                screen.blit(scaled_t, (t_x, t_y))
                lbl_t = render_outlined_text(font_text, "Tsaritsa", COLOR_TSARITSA, (0, 0, 0), outline_px=2)
                screen.blit(lbl_t, (lbl_x - 2, lbl_y - 2))

    def _build_glossy_button_surface(
        self,
        width,
        height,
        base_color,
        hover_color,
        border_color,
        is_hovered,
        is_pressed,
        disabled,
        selected,
        pulse_val,
        alpha_scale=1.0,
        orbit_color=None,
    ):
        w = max(12, int(width))
        h = max(12, int(height))
        pad = 10
        surf_w = w + pad * 2
        surf_h = h + pad * 2
        out = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)

        shadow_offset_y = 2 if is_pressed else (5 if is_hovered else 4)
        shadow_offset_x = 1 if is_pressed else 0
        radius = min(14, h // 2)

        # 1. Drop shadow & offset press
        if not disabled:
            shadow_alpha = 70 if is_pressed else (115 if is_hovered else 95)
            shadow_rect = pygame.Rect(pad + shadow_offset_x, pad + shadow_offset_y, w, h)
            shadow_layer = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
            pygame.draw.rect(shadow_layer, (4, 10, 20, shadow_alpha), shadow_rect, border_radius=radius)
            out.blit(shadow_layer, (0, 0))

        bx = pad + (2 if is_pressed else 0)
        by = pad + (3 if is_pressed else 0)
        btn_rect = pygame.Rect(bx, by, w, h)

        # 2. Glowing / neon outer border (hover, selected, or subtle pulse)
        if not disabled and (is_hovered or selected or pulse_val > 0.05):
            glow_strength = 1.0 if is_hovered else (0.75 if selected else pulse_val * 0.6)
            for layer_i, expand in enumerate([6, 3]):
                glow_rect = btn_rect.inflate(expand * 2, expand * 2)
                glow_alpha = int((26 if layer_i == 0 else 52) * glow_strength)
                glow_surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
                pygame.draw.rect(
                    glow_surf,
                    (border_color[0], border_color[1], border_color[2], glow_alpha),
                    glow_rect,
                    border_radius=radius + expand,
                )
                out.blit(glow_surf, (0, 0))

        # 3. Vertical glossy ice-blue gradient + glassmorphism highlight
        body_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        if disabled:
            top_c = (54, 70, 88)
            bot_c = (30, 42, 56)
        else:
            src_c = hover_color if is_hovered else base_color
            top_c = (
                min(255, int(src_c[0] * 1.35 + 62)),
                min(255, int(src_c[1] * 1.25 + 82)),
                min(255, int(src_c[2] * 1.15 + 88)),
            )
            bot_c = (
                max(0, int(src_c[0] * 0.72 + 12)),
                max(0, int(src_c[1] * 0.88 + 30)),
                min(255, int(src_c[2] * 1.02 + 46)),
            )

        for y_row in range(h):
            t = y_row / max(1, h - 1)
            r_col = int(top_c[0] + (bot_c[0] - top_c[0]) * t)
            g_col = int(top_c[1] + (bot_c[1] - top_c[1]) * t)
            b_col = int(top_c[2] + (bot_c[2] - top_c[2]) * t)
            a_col = 185 if disabled else (238 if is_hovered else 222)
            pygame.draw.line(body_surf, (r_col, g_col, b_col, a_col), (0, y_row), (w - 1, y_row))

        # Top glossy reflection band
        gloss_h = max(6, int(h * 0.44))
        gloss_surf = pygame.Surface((w - 6, gloss_h), pygame.SRCALPHA)
        for gy_row in range(gloss_h):
            gt = gy_row / max(1, gloss_h - 1)
            g_alpha = int((95 if is_hovered else 72) * (1.0 - gt * 0.82)) if not disabled else 18
            pygame.draw.line(gloss_surf, (235, 250, 255, g_alpha), (0, gy_row), (w - 7, gy_row))
        body_surf.blit(gloss_surf, (3, 3))

        # Mask body_surf to rounded rectangle (preserving RGB inside)
        mask = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w, h), border_radius=radius)
        body_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

        out.blit(body_surf, (bx, by))

        # Crisp glossy border
        if disabled:
            b_col_final = (80, 90, 105, 150)
            b_thick = 1
        elif is_hovered or selected:
            b_col_final = (225, 250, 255, 245)
            b_thick = 2
        else:
            b_col_final = (border_color[0], border_color[1], border_color[2], 205)
            b_thick = 2
        pygame.draw.rect(out, b_col_final, btn_rect, b_thick, border_radius=radius)

        # Travelling light going around the rounded button border on hover
        if not disabled and is_hovered and orbit_color is not None:
            orbit_layer = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
            perimeter = 2.0 * (w + h)
            speed_px_per_sec = 220.0
            head_dist = (time.perf_counter() * speed_px_per_sec) % max(1.0, perimeter)
            seg_len = max(26.0, perimeter * 0.22)
            steps_count = 28

            def point_on_rect_perimeter(dist_val):
                d = dist_val % perimeter
                if d < w:
                    return bx + d, by
                d -= w
                if d < h:
                    return bx + w, by + d
                d -= h
                if d < w:
                    return bx + w - d, by + h
                d -= w
                return bx, by + h - d

            for s_i in range(steps_count):
                frac = s_i / max(1, steps_count - 1)
                sample_d = head_dist - frac * seg_len
                px, py = point_on_rect_perimeter(sample_d)
                fade = (1.0 - frac) ** 1.6
                a_outer = int(210 * fade)
                a_core = int(250 * fade)
                pygame.draw.circle(
                    orbit_layer,
                    (orbit_color[0], orbit_color[1], orbit_color[2], a_outer),
                    (int(px), int(py)),
                    5,
                )
                if orbit_color[0] >= 120 and orbit_color[1] < 80 and orbit_color[2] < 80:
                    core_col = (210, 45, 55, a_core)
                elif orbit_color[0] > 210:
                    core_col = (255, 245, 190, a_core)
                else:
                    core_col = (210, 252, 255, a_core)
                pygame.draw.circle(
                    orbit_layer,
                    core_col,
                    (int(px), int(py)),
                    2,
                )

            out.blit(orbit_layer, (0, 0))

        # Side accent indicator on hover / selected
        if not disabled and (is_hovered or selected) and h >= 22:
            bar_h = max(12, h - 14)
            bar_rect = pygame.Rect(bx + 5, by + (h - bar_h) // 2, 4, bar_h)
            pygame.draw.rect(out, (255, 255, 255, 220), bar_rect, border_radius=2)

        if alpha_scale < 0.999:
            clamped = max(0.05, min(1.0, float(alpha_scale)))
            alpha_mul = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
            alpha_mul.fill((255, 255, 255, int(255 * clamped)))
            out.blit(alpha_mul, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        return out, pad

    def _draw_avatar_icon(self, surface, cx, cy, color):
        # Head circle + shoulder dome (matching 1st pic)
        pygame.draw.circle(surface, color, (cx, cy - 4), 4)
        pygame.draw.arc(surface, color, (cx - 7, cy + 1, 14, 11), 0.15, math.pi - 0.15, 2)
        pygame.draw.line(surface, color, (cx - 6, cy + 6), (cx + 6, cy + 6), 2)

    def _draw_ai_chip_icon(self, surface, cx, cy, color):
        # IC chip with "AI" text + surrounding pins/nodes (matching 2nd pic)
        box_w, box_h = 10, 10
        bx = cx - box_w // 2
        by = cy - box_h // 2
        pygame.draw.rect(surface, color, (bx, by, box_w, box_h), 1, border_radius=2)
        ai_surf = pygame.font.SysFont("arial", 6, bold=True).render("AI", True, color)
        surface.blit(ai_surf, (cx - ai_surf.get_width() // 2, cy - ai_surf.get_height() // 2))
        # Top & bottom pins with small nodes
        for dx in (-3, 3):
            pygame.draw.line(surface, color, (cx + dx, by), (cx + dx, by - 3), 1)
            pygame.draw.circle(surface, color, (cx + dx, by - 4), 1)
            pygame.draw.line(surface, color, (cx + dx, by + box_h), (cx + dx, by + box_h + 3), 1)
            pygame.draw.circle(surface, color, (cx + dx, by + box_h + 4), 1)
        # Left & right pins with small nodes
        for dy in (-3, 3):
            pygame.draw.line(surface, color, (bx, cy + dy), (bx - 3, cy + dy), 1)
            pygame.draw.circle(surface, color, (bx - 4, cy + dy), 1)
            pygame.draw.line(surface, color, (bx + box_w, cy + dy), (bx + box_w + 3, cy + dy), 1)
            pygame.draw.circle(surface, color, (bx + box_w + 4, cy + dy), 1)

    def _get_button_icon_width(self, kind):
        if kind in ("solo_avatar", "hint", "shuffle", "reset", "back", "clash_swords", "level", "algo", "skip"):
            return 22
        if kind in ("player_vs_ai", "ai_vs_ai"):
            return 34
        return 0

    def _draw_button_icon(self, surface, kind, left_x, cy, color):
        if kind == "solo_avatar":
            self._draw_avatar_icon(surface, left_x + 8, cy, color)
        elif kind == "player_vs_ai":
            self._draw_avatar_icon(surface, left_x + 7, cy, color)
            self._draw_ai_chip_icon(surface, left_x + 22, cy, color)
        elif kind == "ai_vs_ai":
            self._draw_ai_chip_icon(surface, left_x + 8, cy, color)
            self._draw_ai_chip_icon(surface, left_x + 23, cy, color)
        elif kind == "hint":
            # Light bulb glass + base + subtle rays
            cx = left_x + 8
            pygame.draw.circle(surface, color, (cx, cy - 2), 5, 2)
            pygame.draw.rect(surface, color, (cx - 2, cy + 3, 5, 3), border_radius=1)
            pygame.draw.line(surface, color, (cx - 2, cy + 7), (cx + 2, cy + 7), 1)
            pygame.draw.line(surface, color, (cx, cy - 9), (cx, cy - 8), 1)
            pygame.draw.line(surface, color, (cx - 7, cy - 6), (cx - 6, cy - 5), 1)
            pygame.draw.line(surface, color, (cx + 7, cy - 6), (cx + 6, cy - 5), 1)
        elif kind == "shuffle":
            # Crossing shuffle arrows with arrowheads (matching 3rd pic)
            cx = left_x + 8
            pygame.draw.line(surface, color, (cx - 6, cy - 4), (cx + 6, cy + 4), 2)
            pygame.draw.polygon(surface, color, [(cx + 7, cy + 5), (cx + 2, cy + 5), (cx + 5, cy + 1)])
            pygame.draw.line(surface, color, (cx - 6, cy + 4), (cx + 6, cy - 4), 2)
            pygame.draw.polygon(surface, color, [(cx + 7, cy - 5), (cx + 2, cy - 5), (cx + 5, cy - 1)])
        elif kind == "reset":
            # Counter-clockwise circular reset arrow (matching 4th pic)
            cx = left_x + 8
            pygame.draw.arc(surface, color, (cx - 6, cy - 6, 12, 12), 0.35, math.pi * 1.65, 2)
            pygame.draw.polygon(surface, color, [(cx - 6, cy - 3), (cx - 2, cy - 7), (cx - 1, cy - 2)])
        elif kind == "back":
            # Left-pointing arrow
            cx = left_x + 8
            pygame.draw.line(surface, color, (cx + 6, cy), (cx - 5, cy), 2)
            pygame.draw.polygon(surface, color, [(cx - 6, cy), (cx - 1, cy - 4), (cx - 1, cy + 4)])
        elif kind == "clash_swords":
            # Two crossed clashing swords (matching 5th pic)
            cx = left_x + 8
            # Sword 1: top-left blade to bottom-right hilt
            pygame.draw.line(surface, color, (cx - 6, cy - 6), (cx + 4, cy + 4), 2)
            pygame.draw.line(surface, color, (cx + 1, cy + 6), (cx + 6, cy + 1), 2)
            pygame.draw.line(surface, color, (cx + 4, cy + 4), (cx + 7, cy + 7), 2)
            # Sword 2: top-right blade to bottom-left hilt
            pygame.draw.line(surface, color, (cx + 6, cy - 6), (cx - 4, cy + 4), 2)
            pygame.draw.line(surface, color, (cx - 1, cy + 6), (cx - 6, cy + 1), 2)
            pygame.draw.line(surface, color, (cx - 4, cy + 4), (cx - 7, cy + 7), 2)
        elif kind == "level":
            cx = left_x + 8
            pygame.draw.polygon(surface, color, [(cx, cy - 7), (cx + 6, cy), (cx, cy + 7), (cx - 6, cy)])
        elif kind == "algo":
            cx = left_x + 8
            pygame.draw.circle(surface, color, (cx, cy), 6, 2)
            pygame.draw.circle(surface, color, (cx, cy), 2)
        elif kind == "skip":
            cx = left_x + 8
            pygame.draw.polygon(surface, color, [(cx - 6, cy - 5), (cx, cy), (cx - 6, cy + 5)])
            pygame.draw.polygon(surface, color, [(cx + 1, cy - 5), (cx + 7, cy), (cx + 1, cy + 5)])

    def draw_menu(self):
        draw_state_background(screen, "MENU", dark_overlay_alpha=85)
        self.snow.draw(screen)
        w, h = screen.get_width(), screen.get_height()
        title = font_title.render("TSARITSA: SEARCHING FOR GNOSIS", True, COLOR_TSARITSA)
        screen.blit(title, (w//2 - title.get_width()//2, 80))

        lbl_text = f"Ukuran Papan (N): {self.n} x {self.n}"
        lbl_size = font_subtitle.render(lbl_text, True, COLOR_TEXT)
        screen.blit(lbl_size, (w//2 - lbl_size.get_width()//2, 160))
        
        half_lbl = lbl_size.get_width() // 2
        left_btn_x = w//2 - half_lbl - 60
        right_btn_x = w//2 + half_lbl + 20
        
        self.draw_button(pygame.Rect(left_btn_x, 155, 40, 40), "<", small_font=False)
        self.draw_button(pygame.Rect(right_btn_x, 155, 40, 40), ">", small_font=False)

        menu_items = [
            ("Solo Player", "solo_avatar", "[1]"),
            ("Solo vs Phanes (Balapan)", "player_vs_ai", "[2]"),
            ("Agent vs Agent (Benchmark)", "ai_vs_ai", "[3]"),
        ]
        for i, (text, icon_kind, badge) in enumerate(menu_items):
            rect = pygame.Rect(w//2 - 175, 240 + i*70, 350, 50)
            self.draw_button(rect, text, icon_kind=icon_kind, badge=badge, orbit_color=(80, 245, 255))

    def draw_button(
        self,
        rect,
        text,
        custom_color=None,
        custom_hover=None,
        disabled=False,
        selected=False,
        small_font=False,
        icon_kind=None,
        badge=None,
        alpha_scale=1.0,
        orbit_color=None,
    ):
        mouse_pos = pygame.mouse.get_pos()
        mouse_down = pygame.mouse.get_pressed()[0]
        is_hovered = (not disabled) and rect.collidepoint(mouse_pos)
        is_pressed = is_hovered and mouse_down

        # 4. Hover & selection animation (smooth, non-flickering pulse)
        key_seed = (rect.x * 31 + rect.y * 17 + rect.width * 7 + rect.height * 3) % 100
        now_s = time.perf_counter()
        pulse_val = 0.5 + 0.5 * math.sin(now_s * 1.4 + key_seed * 0.15)

        if selected and not custom_color:
            base_c = COLOR_BTN_SELECTED
        else:
            base_c = custom_color if custom_color else COLOR_BTN
        hover_c = custom_hover if custom_hover else COLOR_BTN_HOVER
        border_c = COLOR_TSARITSA

        # 3 & 5. Color hierarchy + white icons & keybind badges
        if disabled:
            txt_color = (155, 170, 185)
            accent_color = (210, 220, 230)
            badge_color = (130, 145, 160)
        elif is_hovered or selected:
            txt_color = (255, 255, 255)
            accent_color = (255, 255, 255)
            badge_color = (195, 248, 255)
        else:
            txt_color = (240, 248, 255)
            accent_color = (255, 255, 255)
            badge_color = (175, 232, 250)

        fnt = font_btn_small if small_font else font_btn
        fnt.set_bold(False)
        press_dx = 2 if is_pressed else 0
        press_dy = 3 if is_pressed else (-1 if is_hovered else 0)

        surf, pad = self._build_glossy_button_surface(
            rect.width,
            rect.height,
            base_c,
            hover_c,
            border_c,
            is_hovered,
            is_pressed,
            disabled,
            selected,
            pulse_val,
            alpha_scale=alpha_scale,
            orbit_color=orbit_color,
        )

        if alpha_scale < 0.999:
            clamped = max(0.05, min(1.0, float(alpha_scale)))
            content_layer = pygame.Surface((rect.width + pad * 2, rect.height + pad * 2), pygame.SRCALPHA)
            content_layer.blit(surf, (0, 0))
            self._render_button_content(
                content_layer,
                pygame.Rect(pad, pad, rect.width, rect.height),
                text,
                fnt,
                txt_color,
                accent_color,
                badge_color,
                press_dx,
                press_dy,
                icon_kind,
                badge,
            )
            alpha_mul = pygame.Surface(content_layer.get_size(), pygame.SRCALPHA)
            alpha_mul.fill((255, 255, 255, int(255 * clamped)))
            content_layer.blit(alpha_mul, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            screen.blit(content_layer, (rect.x - pad, rect.y - pad))
            return

        screen.blit(surf, (rect.x - pad, rect.y - pad))
        self._render_button_content(
            screen,
            rect,
            text,
            fnt,
            txt_color,
            accent_color,
            badge_color,
            press_dx,
            press_dy,
            icon_kind,
            badge,
        )

    def _render_button_content(
        self,
        target_surface,
        rect,
        text,
        fnt,
        txt_color,
        accent_color,
        badge_color,
        press_dx,
        press_dy,
        icon_kind,
        badge,
    ):
        txt_surf = fnt.render(text, True, txt_color)
        shadow_surf = fnt.render(text, True, (8, 22, 40))

        icon_w = (self._get_button_icon_width(icon_kind) + 6) if icon_kind else 0
        badge_surf = font_tiny.render(badge, True, badge_color) if badge else None
        badge_w = (badge_surf.get_width() + 10) if badge_surf else 0

        content_w = icon_w + txt_surf.get_width() + badge_w
        start_x = rect.x + (rect.width - content_w) // 2 + press_dx
        center_y = rect.y + rect.height // 2 + press_dy

        if icon_kind:
            self._draw_button_icon(target_surface, icon_kind, start_x, center_y, accent_color)
            start_x += icon_w

        text_x = start_x
        text_y = center_y - txt_surf.get_height() // 2
        target_surface.blit(shadow_surf, (text_x + 1, text_y + 1))
        target_surface.blit(txt_surf, (text_x, text_y))

        if badge_surf:
            bx_badge = text_x + txt_surf.get_width() + 8
            by_badge = center_y - badge_surf.get_height() // 2
            target_surface.blit(badge_surf, (bx_badge, by_badge))

    def draw_grid(self, board_array, offset_x, offset_y, tile_size, highlight_cells=None):
        if highlight_cells is None:
            highlight_cells = []
        conflicts = set()
        for i in range(self.n):
            if board_array[i] == -1: continue
            for j in range(i + 1, self.n):
                if board_array[j] == -1: continue
                if board_array[i] == board_array[j] or abs(board_array[i] - board_array[j]) == j - i:
                    conflicts.add(i); conflicts.add(j)

        for row in range(self.n):
            for col in range(self.n):
                color = COLOR_TILE_LIGHT if (row + col) % 2 == 0 else COLOR_TILE_DARK
                x = offset_x + col * tile_size
                y = offset_y + row * tile_size
                
                is_danger = (col in conflicts) and (board_array[col] == row)
                if is_danger:
                    pygame.draw.rect(screen, COLOR_DANGER, (x, y, tile_size, tile_size))
                else:
                    pygame.draw.rect(screen, color, (x, y, tile_size, tile_size))
                
                if (col, row) in highlight_cells:
                    pygame.draw.rect(screen, COLOR_TSARITSA, (x, y, tile_size, tile_size), 3)
                
                if board_array[col] == row:
                    self.draw_gnosis_piece(x, y, tile_size, col)
                else:
                    self.draw_empty_target(x, y, tile_size)

    def draw_conflict_graph(self, rect, history, line_color, label):
        pygame.draw.rect(screen, (20, 27, 40), rect, border_radius=6)
        pygame.draw.rect(screen, COLOR_TILE_LIGHT, rect, 1, border_radius=6)

        curr_c = history[-1] if history else 0
        max_possible = max(1, (self.n * (self.n - 1)) // 2)
        max_c = max(max_possible, max(history) if history else 1)

        hdr = font_tiny.render(f"{label} | Konflik Saat Ini: {curr_c}", True, line_color)
        screen.blit(hdr, (rect.x + 8, rect.y + 4))

        pad_l, pad_r, pad_t, pad_b = 10, 10, 22, 8
        gx = rect.x + pad_l
        gy = rect.y + pad_t
        gw = max(10, rect.width - pad_l - pad_r)
        gh = max(10, rect.height - pad_t - pad_b)

        pygame.draw.line(screen, (50, 75, 95), (gx, gy + gh), (gx + gw, gy + gh), 1)

        if not history:
            return

        visible = history[-120:] if len(history) > 120 else history
        num_pts = len(visible)

        if num_pts == 1:
            py = gy + gh - int((visible[0] / max_c) * gh)
            pygame.draw.circle(screen, line_color, (gx + gw // 2, py), 3)
            return

        pts = []
        for idx, val in enumerate(visible):
            px = gx + int((idx / (num_pts - 1)) * gw)
            py = gy + gh - int((val / max_c) * gh)
            pts.append((px, py))

        pygame.draw.lines(screen, line_color, False, pts, 2)
        pygame.draw.circle(screen, (255, 255, 255), pts[-1], 3)

    def draw_solo(self):
        draw_state_background(screen, "SOLO", dark_overlay_alpha=105)
        w, h = screen.get_width(), screen.get_height()
        
        board_pixel_size = min(500, h - 150)
        tile_size = max(10, board_pixel_size // self.n) 
        offset_x = 220
        offset_y = (h - (tile_size * self.n)) // 2
        
        self.draw_grid(self.board, offset_x, offset_y, tile_size, highlight_cells=self.last_hint_cells)

        conflicts = self.agent.get_conflicts(self.board)
        is_solved = (-1 not in self.board and conflicts == 0)

        if is_solved:
            p_expr = "Defeat" 
            t_expr = "Murka"       
        elif conflicts > 6:
            p_expr = "Mengejek"    
            t_expr = "Menahan"
        else:
            p_expr = "Santai"
            t_expr = "Santai"
        self.draw_gameplay_characters(p_expr, t_expr, tsaritsa_on_left=True)

        panel_x = 850
        panel_bg = pygame.Surface((max(270, w - panel_x - 10), h - 80), pygame.SRCALPHA)
        panel_bg.fill((12, 18, 28, 175))
        screen.blit(panel_bg, (panel_x - 15, 40))
        pygame.draw.line(screen, COLOR_TILE_LIGHT, (panel_x-20, 50), (panel_x-20, h-50), 2)
        
        raw_lines = self.message.split('\n')
        wrapped_lines = []
        for r_line in raw_lines:
            words = r_line.split(' ')
            curr = ""
            for word in words:
                if font_text.size(curr + word)[0] < (w - panel_x - 20):
                    curr += word + " "
                else:
                    wrapped_lines.append(curr)
                    curr = word + " "
            wrapped_lines.append(curr)

        for i, line in enumerate(wrapped_lines):
            screen.blit(font_text.render(line, True, COLOR_TSARITSA), (panel_x, 45 + (i*23)))

        self.btn_hint_rect = pygame.Rect(panel_x, h - 245, 250, 42)
        hint_disabled = (self.hints_left <= 0 or is_solved)
        self.draw_button(
            self.btn_hint_rect,
            f"Bantuan Tsaritsa ({self.hints_left}/{self.max_hints})",
            custom_color=COLOR_BTN_HINT,
            custom_hover=COLOR_BTN_HINT_HOVER,
            disabled=hint_disabled,
            icon_kind="hint",
            badge="[H]"
        )

        self.btn_acak_rect = pygame.Rect(panel_x, h - 190, 250, 40)
        self.draw_button(self.btn_acak_rect, "Acak Papan", icon_kind="shuffle")
        
        self.btn_reset_rect = pygame.Rect(panel_x, h - 140, 250, 40)
        self.draw_button(self.btn_reset_rect, "Reset Papan", icon_kind="reset")

        self.btn_back_rect = pygame.Rect(panel_x, h - 90, 250, 40)
        self.draw_button(self.btn_back_rect, "Kembali ke Menu Utama", icon_kind="back")

    def draw_clash_menu(self):
        draw_state_background(screen, "CLASH_MENU", dark_overlay_alpha=95)
        w, h = screen.get_width(), screen.get_height()
        
        title = font_title.render("BENCHMARK: AGENT VS AGENT (DUAL BOARD)", True, COLOR_TSARITSA)
        screen.blit(title, (w//2 - title.get_width()//2, 45))
        
        sub = font_text.render(f"Pilih 2 dari 5 algoritma untuk diadu secara real-time pada papan {self.n}x{self.n}:", True, COLOR_TEXT)
        screen.blit(sub, (w//2 - sub.get_width()//2, 90))

        algos = [
            ("DFS", "1. Depth-First Search (DFS)"),
            ("SAHC", "2. Steepest-Ascent HC (SAHC)"),
            ("FCHC", "3. First-Choice HC (FCHC)"),
            ("RHC", "4. Restart Hill Climbing (RHC)"),
            ("MC", "5. Min-Conflicts (MC)")
        ]

        # Kolom Kiri (Papan 1)
        col1_x = w//2 - 360
        lbl1 = font_subtitle.render(f"Papan Kiri: {self.clash_algo1}", True, COLOR_TSARITSA)
        screen.blit(lbl1, (col1_x + 155 - lbl1.get_width()//2, 135))
        
        self.clash_btn_left_rects = {}
        for i, (code, label) in enumerate(algos):
            r = pygame.Rect(col1_x, 170 + i*52, 310, 42)
            self.clash_btn_left_rects[code] = r
            self.draw_button(r, label, selected=(self.clash_algo1 == code), small_font=True, icon_kind="algo", orbit_color=(255, 205, 65))

        # Kolom Kanan (Papan 2)
        col2_x = w//2 + 50
        lbl2 = font_subtitle.render(f"Papan Kanan: {self.clash_algo2}", True, COLOR_DANGER)
        screen.blit(lbl2, (col2_x + 155 - lbl2.get_width()//2, 135))

        self.clash_btn_right_rects = {}
        for i, (code, label) in enumerate(algos):
            r = pygame.Rect(col2_x, 170 + i*52, 310, 42)
            self.clash_btn_right_rects[code] = r
            self.draw_button(r, label, selected=(self.clash_algo2 == code), small_font=True, icon_kind="algo", orbit_color=(255, 205, 65))

        vs_lbl = font_title.render("VS", True, COLOR_TEXT)
        screen.blit(vs_lbl, (w//2 - vs_lbl.get_width()//2, 275))

        self.btn_start_clash_rect = pygame.Rect(w//2 - 175, h - 135, 350, 48)
        self.draw_button(
            self.btn_start_clash_rect,
            f"Mulai Duel ({self.clash_algo1} vs {self.clash_algo2})",
            custom_color=COLOR_BTN_HINT,
            custom_hover=COLOR_BTN_HINT_HOVER,
            icon_kind="clash_swords"
        )

        self.btn_back_rect = pygame.Rect(w//2 - 175, h - 75, 350, 42)
        self.draw_button(self.btn_back_rect, "Kembali ke Menu Utama", icon_kind="back")

    def draw_clash_play(self):
        draw_state_background(screen, "CLASH_PLAY", dark_overlay_alpha=110)
        w, h = screen.get_width(), screen.get_height()
        
        board_pixel_size = min((w - 280) // 2, h - 345)
        tile_size = max(10, board_pixel_size // self.n)
        actual_board_w = tile_size * self.n
        actual_board_h = tile_size * self.n

        # Karakter di Sisi Kiri
        if self.clash_done1 and self.clash_done2:
            p_expr = "Santai"
            t_expr = "Murka" if (self.clash_solved1 or self.clash_solved2) else "Menahan"
        else:
            p_expr = "Bingung"
            t_expr = "Santai"
        self.draw_gameplay_characters(p_expr, t_expr, tsaritsa_on_left=True)

        # --- PAPAN KIRI (ALGORITMA 1) ---
        offset_x1 = 220
        offset_y1 = 110
        curr_s1 = max(0, self.clash_idx1 - 1)
        curr_c1 = self.agent.get_conflicts(self.clash_board1)
        
        header1 = f"Agent 1: {self.clash_algo1}"
        screen.blit(font_subtitle.render(header1, True, COLOR_TSARITSA), (offset_x1, 25))
        
        stat1 = f"Langkah: {curr_s1} | Konflik: {curr_c1} | Restart: {self.clash_restarts1} | {self.clash_elapsed1:.2f}s"
        screen.blit(font_small.render(stat1, True, COLOR_TEXT), (offset_x1, 55))
        
        if self.clash_done1:
            if self.clash_solved1:
                st1_txt = f"SOLUSI DITEMUKAN! (CPU: {self.clash_calc_time1*1000:.2f} ms)"
                st1_col = COLOR_SUCCESS
            else:
                st1_txt = f"MENTOK LOCAL OPTIMUM ({curr_c1} konflik)"
                st1_col = COLOR_DANGER
        else:
            st1_txt = "Sedang mencari solusi..."
            st1_col = COLOR_TSARITSA
        screen.blit(font_small.render(st1_txt, True, st1_col), (offset_x1, 78))
        
        self.draw_grid(self.clash_board1, offset_x1, offset_y1, tile_size)

        graph1_rect = pygame.Rect(offset_x1, offset_y1 + actual_board_h + 10, max(240, actual_board_w), 78)
        self.draw_conflict_graph(graph1_rect, self.clash_conflict_hist1, COLOR_TSARITSA, f"Grafik Konflik {self.clash_algo1}")

        # --- PAPAN KANAN (ALGORITMA 2) ---
        offset_x2 = w - 40 - max(240, actual_board_w)
        offset_y2 = 110
        curr_s2 = max(0, self.clash_idx2 - 1)
        curr_c2 = self.agent.get_conflicts(self.clash_board2)

        header2 = f"Agent 2: {self.clash_algo2}"
        screen.blit(font_subtitle.render(header2, True, COLOR_DANGER), (offset_x2, 25))

        stat2 = f"Langkah: {curr_s2} | Konflik: {curr_c2} | Restart: {self.clash_restarts2} | {self.clash_elapsed2:.2f}s"
        screen.blit(font_small.render(stat2, True, COLOR_TEXT), (offset_x2, 55))

        if self.clash_done2:
            if self.clash_solved2:
                st2_txt = f"SOLUSI DITEMUKAN! (CPU: {self.clash_calc_time2*1000:.2f} ms)"
                st2_col = COLOR_SUCCESS
            else:
                st2_txt = f"MENTOK LOCAL OPTIMUM ({curr_c2} konflik)"
                st2_col = COLOR_DANGER
        else:
            st2_txt = "Sedang mencari solusi..."
            st2_col = COLOR_TSARITSA
        screen.blit(font_small.render(st2_txt, True, st2_col), (offset_x2, 78))

        self.draw_grid(self.clash_board2, offset_x2, offset_y2, tile_size)

        graph2_rect = pygame.Rect(offset_x2, offset_y2 + actual_board_h + 10, max(240, actual_board_w), 78)
        self.draw_conflict_graph(graph2_rect, self.clash_conflict_hist2, COLOR_DANGER, f"Grafik Konflik {self.clash_algo2}")

        lines = self.message.split('\n')
        msg_start_y = h - 102
        for i, line in enumerate(lines):
            screen.blit(font_text.render(line, True, COLOR_TEXT), (220, msg_start_y + (i * 22)))

        self.btn_rematch_clash_rect = pygame.Rect(w - 540, h - 65, 240, 45)
        self.draw_button(
            self.btn_rematch_clash_rect,
            "Ulangi Duel (Acak Baru)",
            custom_color=COLOR_BTN_HINT,
            custom_hover=COLOR_BTN_HINT_HOVER,
            icon_kind="shuffle"
        )

        self.btn_back_rect = pygame.Rect(w - 280, h - 65, 240, 45)
        self.draw_button(self.btn_back_rect, "Ganti Algoritma / Kembali", icon_kind="back")

    def draw_vs_menu(self):
        draw_state_background(screen, "VS_MENU", dark_overlay_alpha=95)
        self.snow.draw(screen)
        w, h = screen.get_width(), screen.get_height()
        title = font_title.render("PILIH TINGKAT KESULITAN LAWAN (PHANES)", True, COLOR_TSARITSA)
        screen.blit(title, (w//2 - title.get_width()//2, 75))
        
        levels = [
            ("Easy", "FCHC", "1. Easy - First-Choice Hill Climbing (FCHC)"),
            ("Medium", "MC", "2. Medium - Min-Conflicts (MC)"),
            ("Hard", "RHC", "3. Hard - Restart Hill Climbing (RHC)"),
            ("Hell", "DFS", "4. Hell - Depth-First Search (DFS)")
        ]

        self.vs_btn_rects = {}
        for i, (lvl, code, label) in enumerate(levels):
            r = pygame.Rect(w//2 - 210, 175 + i*68, 420, 52)
            self.vs_btn_rects[(lvl, code)] = r
            self.draw_button(r, label, icon_kind="level", orbit_color=(155, 18, 28))

        self.btn_back_rect = pygame.Rect(w//2 - 210, h - 95, 420, 50)
        self.draw_button(self.btn_back_rect, "Kembali ke Menu", icon_kind="back")

    def draw_vs_play(self):
        draw_state_background(screen, "VS_AGENT_PLAY", dark_overlay_alpha=110)
        w, h = screen.get_width(), screen.get_height()
        
        board_pixel_size = min((w - 150) // 2, h - 250)
        self.vs_tile_size = max(10, board_pixel_size // self.n) 
        actual_board_w = self.vs_tile_size * self.n
        
        # Papan Pemain (Tengah-Kiri)
        offset_x1 = 220
        offset_y1 = 100
        title_player = f"Papan Tsaritsa (Kamu) - {self.player_timer:.2f}s"
        screen.blit(font_subtitle.render(title_player, True, COLOR_TSARITSA), (offset_x1, 60))
        self.draw_grid(self.board, offset_x1, offset_y1, self.vs_tile_size, highlight_cells=self.last_hint_cells)
        
        # Papan Agent (Kanan)
        offset_x2 = w - 50 - actual_board_w
        offset_y2 = 100
        title_agent = f"Papan Phanes [{self.active_level} - {self.active_algo}]"
        screen.blit(font_subtitle.render(title_agent, True, COLOR_DANGER), (offset_x2, 60))
        self.draw_grid(self.board_agent, offset_x2, offset_y2, self.vs_tile_size)

        if self.vs_winner == "Player":
            p_expr = "Defeat"
            t_expr = "Murka"
        elif self.vs_winner == "Agent":
            p_expr = "Mengejek"
            t_expr = "Defeat"
        else:
            p_expr = "Bingung" 
            t_expr = "Santai"
            
        self.draw_gameplay_characters(p_expr, t_expr, tsaritsa_on_left=True)

        lines = self.message.split('\n')
        for i, line in enumerate(lines):
            screen.blit(font_text.render(line, True, COLOR_TEXT), (220, h - 105 + (i*24)))

        self.btn_hint_rect = pygame.Rect(w - 550, h - 80, 250, 50)
        hint_disabled = (self.hints_left <= 0 or self.vs_winner is not None)
        self.draw_button(
            self.btn_hint_rect,
            f"Bantuan {self.active_algo} ({self.hints_left}/{self.max_hints})",
            custom_color=COLOR_BTN_HINT,
            custom_hover=COLOR_BTN_HINT_HOVER,
            disabled=hint_disabled,
            icon_kind="hint",
            badge="[H]"
        )

        btn_back = pygame.Rect(w - 280, h - 80, 250, 50)
        self.draw_button(btn_back, "Menyerah / Kembali", icon_kind="back")
        self.btn_back_rect = btn_back

    def handle_click(self, pos):
        x, y = pos
        w, h = screen.get_width(), screen.get_height()
        
        if self.state == "VN_STORY":
            if self.btn_skip_vn_rect.collidepoint(pos):
                self.state = "MENU"
                return
            self.dialogue_idx += 1
            if self.dialogue_idx >= len(self.dialogues):
                self.state = "MENU"
            return

        if self.state == "SOLO_VICTORY_FADE":
            return

        if self.state == "SOLO_VICTORY_VN":
            if self.btn_skip_vn_rect.collidepoint(pos):
                self.state = "SOLO"
                return
            self.advance_solo_victory_vn()
            return

        if self.state == "MENU":
            lbl_text = f"Ukuran Papan (N): {self.n} x {self.n}"
            half_lbl = font_subtitle.size(lbl_text)[0] // 2
            left_btn_x = w//2 - half_lbl - 60
            right_btn_x = w//2 + half_lbl + 20
            
            if 155 <= y <= 195:
                if left_btn_x <= x <= left_btn_x + 40 and self.size_index > 0:
                    self.size_index -= 1
                    self.n = self.available_sizes[self.size_index]
                    self.update_board_size()
                elif right_btn_x <= x <= right_btn_x + 40 and self.size_index < len(self.available_sizes) - 1:
                    self.size_index += 1
                    self.n = self.available_sizes[self.size_index]
                    self.update_board_size()
                    
            if w//2 - 175 <= x <= w//2 + 175:
                if 240 <= y <= 290: 
                    self.state = "SOLO"
                    self.solo_victory_shown = False
                    self.board = [random.randint(0, self.n - 1) for _ in range(self.n)]
                    self.hints_left = self.max_hints
                    self.last_hint_cells = []
                    self.message = "Semua Gnosis telah diletakkan secara acak.\nGeser bidak di kolomnya masing-masing\nuntuk mencari posisi aman tanpa konflik."
                elif 310 <= y <= 360: 
                    self.state = "VS_MENU"
                elif 380 <= y <= 430: 
                    self.state = "CLASH_MENU"
            return

        if self.state == "VS_MENU":
            if self.btn_back_rect.collidepoint(pos):
                self.state = "MENU"
                return
            for (lvl, code), rect in self.vs_btn_rects.items():
                if rect.collidepoint(pos):
                    self.start_vs_agent(lvl, code)
                    return
            return

        if self.state == "CLASH_MENU":
            if self.btn_back_rect.collidepoint(pos):
                self.state = "MENU"
                return
            for code, rect in self.clash_btn_left_rects.items():
                if rect.collidepoint(pos):
                    self.clash_algo1 = code
                    return
            for code, rect in self.clash_btn_right_rects.items():
                if rect.collidepoint(pos):
                    self.clash_algo2 = code
                    return
            if self.btn_start_clash_rect.collidepoint(pos):
                self.start_agent_clash()
                return
            return

        if self.state == "CLASH_PLAY":
            if self.btn_back_rect.collidepoint(pos):
                self.state = "CLASH_MENU"
                return
            if self.btn_rematch_clash_rect.collidepoint(pos):
                self.start_agent_clash()
                return
            return

        if self.state == "SOLO" and self.btn_hint_rect.collidepoint(pos):
            self.apply_tsaritsa_hint()
            return

        if self.state == "VS_AGENT_PLAY" and not self.vs_winner and self.btn_hint_rect.collidepoint(pos):
            self.apply_tsaritsa_hint()
            return

        # Handle Tombol Acak, Reset, dan Kembali
        if self.btn_back_rect.collidepoint(pos):
            self.state = "MENU"
            return
            
        if self.state == "SOLO":
            if self.btn_acak_rect.collidepoint(pos):
                self.board = [random.randint(0, self.n - 1) for _ in range(self.n)]
                self.solo_victory_shown = False
                self.hints_left = self.max_hints
                self.last_hint_cells = []
                self.message = "Papan pemain telah diacak ulang!"
                return

            if self.btn_reset_rect.collidepoint(pos):
                self.board = [0] * self.n  
                self.solo_victory_shown = False
                self.hints_left = self.max_hints
                self.last_hint_cells = []
                self.message = "Papan pemain telah di-reset!"
                return

            board_pixel_size = min(500, h - 150)
            tile_size = max(10, board_pixel_size // self.n) 
            offset_x = 220
            offset_y = (h - (tile_size * self.n)) // 2
            
            if offset_x <= x <= offset_x + tile_size*self.n and offset_y <= y <= offset_y + tile_size*self.n:
                col = (x - offset_x) // tile_size
                row = (y - offset_y) // tile_size
                
                self.board[col] = row 
                self.last_hint_cells = []
                
                c = self.agent.get_conflicts(self.board)
                if c == 0:
                    self.message = "Kemenangan Mutlak!\nSemua Gnosis telah dikumpulkan!"
                    self.trigger_solo_victory_if_ready()
                else:
                    self.message = f"Jumlah Konflik saat ini: {c}"

        # Klik Papan Kiri di Mode VS_AGENT_PLAY
        if self.state == "VS_AGENT_PLAY" and not self.vs_winner:
            board_pixel_size = min((w - 150) // 2, h - 250)
            self.vs_tile_size = max(10, board_pixel_size // self.n) 
            
            offset_x1 = 220
            offset_y1 = 100
            
            if offset_x1 <= x <= offset_x1 + self.vs_tile_size*self.n and offset_y1 <= y <= offset_y1 + self.vs_tile_size*self.n:
                col = (x - offset_x1) // self.vs_tile_size
                row = (y - offset_y1) // self.vs_tile_size
                
                self.board[col] = row 
                self.last_hint_cells = []
                
                if self.agent.get_conflicts(self.board) == 0:
                    self.vs_winner = "Player"
                    self.message = f"KAMU MENANG! Berhasil menaklukkan Phanes ({self.active_level})!"

    def start_vs_agent(self, level, algo):
        self.state = "VS_AGENT_PLAY"
        self.active_level = level
        self.active_algo = algo
        self.board = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.board_agent = [random.randint(0, self.n - 1) for _ in range(self.n)]
        self.vs_winner = None
        self.hints_left = self.max_hints
        self.last_hint_cells = []
        self.message = f"Level {level}: Geser bidakmu dan kalahkan {algo} Phanes!"
        
        self.player_start_time = time.perf_counter()
        self.player_timer = 0.0
        
        self.animation_steps, _, self.anim_speed = self.get_algo_steps_and_speed(algo)
        self.anim_index = 0
        self.last_update_time = pygame.time.get_ticks()


# --- GAME LOOP ---
try:
    game = GameGUI()
    clock = pygame.time.Clock()
    running = True

    while running:
        current_time = pygame.time.get_ticks()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: 
                    game.handle_click(event.pos)
            elif event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_SPACE, pygame.K_RETURN]:
                    if game.state == "VN_STORY":
                        game.dialogue_idx += 1
                        if game.dialogue_idx >= len(game.dialogues):
                            game.state = "MENU"
                    elif game.state == "SOLO_VICTORY_VN":
                        game.advance_solo_victory_vn()
                elif event.key == pygame.K_1 and game.state == "MENU":
                    game.state = "SOLO"
                    game.solo_victory_shown = False
                    game.board = [random.randint(0, game.n - 1) for _ in range(game.n)]
                    game.hints_left = game.max_hints
                    game.last_hint_cells = []
                    game.message = "Semua Gnosis telah diletakkan secara acak.\nGeser bidak di kolomnya masing-masing\nuntuk mencari posisi aman tanpa konflik."
                elif event.key == pygame.K_2 and game.state == "MENU":
                    game.state = "VS_MENU"
                elif event.key == pygame.K_3 and game.state == "MENU":
                    game.state = "CLASH_MENU"
                elif event.key == pygame.K_h:
                    if game.state == "SOLO" or (game.state == "VS_AGENT_PLAY" and not game.vs_winner):
                        game.apply_tsaritsa_hint()
                elif event.key == pygame.K_F11:
                    is_fullscreen = not is_fullscreen
                    if is_fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((1200, 700), pygame.RESIZABLE)
                    game.snow.resize(screen.get_width(), screen.get_height())
                elif event.key == pygame.K_ESCAPE and is_fullscreen:
                    is_fullscreen = False
                    screen = pygame.display.set_mode((1200, 700), pygame.RESIZABLE)
                    game.snow.resize(screen.get_width(), screen.get_height())
            elif event.type == pygame.VIDEORESIZE:
                if not is_fullscreen:
                    screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                    game.snow.resize(screen.get_width(), screen.get_height())

        # Update Salju di Semua Situasi
        game.snow.update()

        # --- UPDATE TRANSISI FADE 2 DETIK MENUJU OUTRO SOLO ---
        if game.state == "SOLO_VICTORY_FADE":
            if time.perf_counter() - game.solo_victory_fade_start >= game.solo_victory_fade_duration:
                game.state = "SOLO_VICTORY_VN"
                game.outro_fade_in_start = time.perf_counter()

        # --- UPDATE ANIMASI & TIMER DUAL BOARD (AGENT VS AGENT) ---
        if game.state == "CLASH_PLAY":
            now_perf = time.perf_counter()
            
            # Update Agent 1 (Kiri)
            if not game.clash_done1:
                game.clash_elapsed1 = now_perf - game.clash_start_time
                if current_time - game.clash_last_tick1 > game.clash_speed1:
                    if game.clash_idx1 < len(game.clash_steps1):
                        game.clash_board1 = game.clash_steps1[game.clash_idx1]
                        if game.clash_restart_flags1[game.clash_idx1]:
                            game.clash_restarts1 += 1
                        game.clash_conflict_hist1.append(game.agent.get_conflicts(game.clash_board1))
                        game.clash_idx1 += 1
                        game.clash_last_tick1 = current_time
                    else:
                        game.clash_done1 = True
                        game.clash_solved1 = (-1 not in game.clash_board1 and game.agent.get_conflicts(game.clash_board1) == 0)
                        if game.clash_solved1 and not game.clash_first_winner:
                            game.clash_first_winner = f"{game.clash_algo1} (Kiri)"

            # Update Agent 2 (Kanan)
            if not game.clash_done2:
                game.clash_elapsed2 = now_perf - game.clash_start_time
                if current_time - game.clash_last_tick2 > game.clash_speed2:
                    if game.clash_idx2 < len(game.clash_steps2):
                        game.clash_board2 = game.clash_steps2[game.clash_idx2]
                        if game.clash_restart_flags2[game.clash_idx2]:
                            game.clash_restarts2 += 1
                        game.clash_conflict_hist2.append(game.agent.get_conflicts(game.clash_board2))
                        game.clash_idx2 += 1
                        game.clash_last_tick2 = current_time
                    else:
                        game.clash_done2 = True
                        game.clash_solved2 = (-1 not in game.clash_board2 and game.agent.get_conflicts(game.clash_board2) == 0)
                        if game.clash_solved2 and not game.clash_first_winner:
                            game.clash_first_winner = f"{game.clash_algo2} (Kanan)"

            # Evaluasi Pesan Hasil Duel
            if game.clash_done1 and game.clash_done2:
                if game.clash_first_winner:
                    game.message = f"DUEL SELESAI! Pemenang tercepat: {game.clash_first_winner}!"
                else:
                    game.message = "DUEL SELESAI! Kedua algoritma terjebak di Local Optimum."
            elif game.clash_first_winner:
                game.message = f"{game.clash_first_winner} sudah menemukan solusi! Menunggu lawan..."

        elif game.state == "VS_AGENT_PLAY" and not game.vs_winner:
            game.player_timer = time.perf_counter() - game.player_start_time
            
            if current_time - game.last_update_time > game.anim_speed:
                if game.anim_index < len(game.animation_steps):
                    game.board_agent = game.animation_steps[game.anim_index]
                    game.anim_index += 1
                    game.last_update_time = current_time
                else:
                    if -1 not in game.board_agent and game.agent.get_conflicts(game.board_agent) == 0:
                        game.vs_winner = "Agent"
                        game.message = f"PHANES MENANG! Level {game.active_level} ({game.active_algo}) terlalu cepat."
                    else:
                        c_agent = game.agent.get_conflicts(game.board_agent)
                        game.vs_winner = "Player"
                        game.message = f"KAMU MENANG! Phanes [{game.active_level} - {game.active_algo}] terjebak Local Optimum ({c_agent} konflik)!"

        if game.state == "VN_STORY":
            game.draw_vn_scene()
        elif game.state == "SOLO_VICTORY_FADE":
            game.draw_solo_victory_fade()
        elif game.state == "SOLO_VICTORY_VN":
            game.draw_solo_victory_vn()
        elif game.state == "MENU":
            game.draw_menu()
        elif game.state == "VS_MENU":
            game.draw_vs_menu()
        elif game.state == "VS_AGENT_PLAY":
            game.draw_vs_play()
        elif game.state == "CLASH_MENU":
            game.draw_clash_menu()
        elif game.state == "CLASH_PLAY":
            game.draw_clash_play()
        else:
            game.draw_solo()

        pygame.display.flip()
        clock.tick(60)

except Exception as e:
    import traceback
    print("\n" + "="*40)
    print("TERJADI ERROR TERSEMBUNYI:")
    traceback.print_exc()
    print("="*40)
    input("\nTekan Enter di terminal untuk keluar...")
finally:
    pygame.quit()
    sys.exit()