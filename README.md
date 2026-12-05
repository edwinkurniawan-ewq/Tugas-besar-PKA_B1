
# Tsaritsa: Searching for Gnosis

**Tsaritsa: Searching for Gnosis** merupakan permainan berbasis *Artificial Intelligence* (AI) yang mengimplementasikan penyelesaian permasalahan **N-Queens Problem** menggunakan beberapa algoritma pencarian (*Search Algorithms*). Game ini dikembangkan menggunakan Python dan Pygame dengan mengadaptasi karakter serta latar cerita dari Genshin Impact, khususnya konflik antara Tsaritsa dan Phanes.

Proyek ini dibuat untuk memenuhi Tugas Besar mata kuliah **Pengantar Kecerdasan Artifisial (PKA) – Kelompok B1**.

---

## 👥 Anggota Kelompok B1

| No. | Nama | NIM |
|---|---|---|
| 1 | Ghithrif Asyraf | 11251008 |
| 2 | Dzaky Icksan Kastara | 11251070 |
| 3 | Abdul Mutalif | 11251038 |
| 4 | Edwin Kurniawan Eka Julianda | 11251082 |
| 5 | Kenzo Faeyza Xavier | 11251058 |

---

## 📖 Latar Belakang Cerita

Game ini mengangkat konflik antara **Tsaritsa dan Phanes** yang dikemas dalam bentuk *Visual Novel* dan permainan N-Queens.

### Intro Story – The Beginning

Cerita dimulai ketika Phanes berhasil membagi tubuh Descender Ketiga menjadi delapan bagian. Setiap bagian tersebut disebarkan ke berbagai penjuru Teyvat dan direpresentasikan melalui papan permainan.

Phanes menjelaskan bahwa kekuatan yang tersimpan di dalam setiap bagian terlalu besar sehingga bagian-bagian tersebut harus ditempatkan pada posisi tertentu.

Di sisi lain, Tsaritsa yang telah dibangkitkan kembali oleh Phanes menyadari bahwa kebangkitan tersebut memiliki harga yang sangat besar. Phanes sebelumnya telah membunuh suami dan anaknya.

Tsaritsa menentang tindakan Phanes yang menganggap perbuatannya sebagai bentuk cinta terhadap manusia. Menurut Tsaritsa, tindakan Phanes justru menjadi sumber penderitaan manusia.

Dengan tekad untuk mengumpulkan seluruh bagian Descender Ketiga, Tsaritsa memulai perjalanannya untuk mengalahkan Phanes dan membuktikan arti cinta yang sebenarnya.

### Outro Story – The Final Confrontation

Outro merupakan kelanjutan cerita yang hanya dapat dibuka melalui kemenangan pemain dalam mode **Solo Player**.

Setelah berhasil mengumpulkan seluruh bagian Descender Ketiga, Tsaritsa menggunakannya untuk menciptakan sebuah senjata yang mampu memperkuat kekuatannya.

Phanes menyadari bahwa senjata tersebut memiliki kekuatan yang berasal dari bagian-bagian Descender Ketiga.

Ketika Phanes mempertanyakan apakah kekuatan tersebut cukup untuk mengalahkannya, Tsaritsa menegaskan bahwa tujuannya bukan sekadar membunuh Phanes.

Tsaritsa ingin mengubah aturan dan sistem yang mengendalikan dunia untuk membuktikan arti cinta yang sebenarnya.

Cerita ditutup dengan tantangan Phanes kepada Tsaritsa untuk membuktikan cinta mana yang akan menang.

---

## 🎮 Game Modes

Game memiliki tiga mode permainan utama yang dapat dipilih melalui Main Menu.

### 1. Solo Player

Mode permainan utama yang memungkinkan pemain menyelesaikan permasalahan N-Queens secara mandiri.

**Gameplay:**
- Pemain akan diberikan sebuah papan catur berukuran N × N.
- Seluruh bidak Gnosis sudah ditempatkan secara acak.
- Pemain harus memindahkan bidak ke posisi yang tepat hingga tidak terdapat konflik.
- Pemain dapat menggunakan bantuan Tsaritsa untuk memperoleh petunjuk perpindahan bidak.
- Tersedia fitur Acak Papan dan Reset Papan.

**Tujuan permainan:**

Menempatkan seluruh bidak Gnosis sehingga tidak ada dua bidak yang saling menyerang.

**Kondisi kemenangan:**

- Seluruh bidak harus sudah ditempatkan.
- Tidak boleh ada dua bidak pada baris yang sama.
- Tidak boleh ada dua bidak pada kolom yang sama.
- Tidak boleh ada dua bidak yang berada pada diagonal yang sama.

Apabila seluruh kondisi tersebut terpenuhi, pemain dinyatakan menang.

**Fitur khusus:**

Kemenangan dalam mode ini akan memicu animasi transisi dan membuka Outro Story yang memperlihatkan kelanjutan konflik antara Tsaritsa dan Phanes.

### 2. Solo vs Phanes (Balapan)

Mode kompetitif yang mempertemukan pemain melawan AI Phanes dalam perlombaan menyelesaikan N-Queens Problem.

Pemain dan AI akan mendapatkan papan masing-masing dan harus mencari solusi secara bersamaan.

**Tingkat Kesulitan:**

| Level | Algoritma AI | Keterangan |
|---|---|---|
| Easy | First-Choice Hill Climbing (FCHC) | Memilih tetangga pertama yang memberikan hasil lebih baik. |
| Medium | Min-Conflicts (MC) | Memperbaiki posisi bidak berdasarkan jumlah konflik. |
| Hard | Restart Hill Climbing (RHC) | Mengulangi pencarian ketika terjebak pada local optimum. |
| Hell | Depth-First Search (DFS) | Melakukan pencarian secara mendalam menggunakan backtracking. |

**Gameplay:**
- Pemain memilih tingkat kesulitan Phanes.
- Pemain dan Phanes memulai pencarian solusi pada papan masing-masing.
- Pemain harus menyelesaikan papan sebelum AI Phanes.
- Pergerakan AI ditampilkan secara otomatis melalui animasi.
- Pemain dapat menggunakan Bantuan Tsaritsa selama pertandingan.

**Kondisi kemenangan:**

Pemain menang apabila:
- Berhasil menemukan susunan N-Queens tanpa konflik sebelum Phanes.
- Phanes gagal menemukan solusi dan terjebak pada kondisi Local Optimum.

Phanes menang apabila berhasil menemukan solusi terlebih dahulu sebelum pemain.

Mode ini digunakan untuk memperlihatkan perbandingan kemampuan pencarian antara pemain dan algoritma AI.

### 3. Agent vs Agent (Benchmark)

Mode ini digunakan untuk membandingkan performa dua algoritma AI secara langsung melalui dua papan permainan.

Pemain dapat memilih dua algoritma berbeda maupun algoritma yang sama untuk dipertandingkan.

**Algoritma yang tersedia:**

| No. | Algoritma | Penjelasan |
|---|---|---|
| 1 | DFS (Depth-First Search) | Melakukan pencarian secara mendalam dengan pendekatan backtracking. |
| 2 | SAHC (Steepest-Ascent Hill Climbing) | Memeriksa seluruh kemungkinan tetangga dan memilih perpindahan dengan konflik paling rendah. |
| 3 | FCHC (First-Choice Hill Climbing) | Memilih perpindahan pertama yang menghasilkan pengurangan konflik. |
| 4 | RHC (Random-Restart Hill Climbing) | Mengulangi pencarian menggunakan konfigurasi awal baru ketika terjebak pada local optimum. |
| 5 | MC (Min-Conflicts) | Memilih bidak yang mengalami konflik dan mencari posisi dengan konflik paling sedikit. |

**Informasi yang ditampilkan:**
- Jumlah langkah pencarian.
- Jumlah konflik pada papan.
- Jumlah restart yang dilakukan.
- Waktu pencarian.
- Waktu komputasi algoritma (CPU Time).
- Grafik perubahan jumlah konflik selama pencarian.

**Kondisi kemenangan:**

Algoritma yang pertama kali menemukan solusi tanpa konflik dinyatakan sebagai pemenang.

Apabila kedua algoritma selesai tanpa menemukan solusi, keduanya dinyatakan terjebak pada Local Optimum.

Mode ini bertujuan untuk mengamati dan membandingkan karakteristik serta performa masing-masing algoritma dalam menyelesaikan permasalahan N-Queens.

---

## 🏆 Cara Mendapatkan Kemenangan dan Membuka Outro

Untuk membuka cerita Outro, pemain harus menyelesaikan permainan melalui mode **Solo Player**.

Berikut langkah-langkahnya:

1. Jalankan game dan tunggu Intro Story selesai.
2. Pada Main Menu, pilih ukuran papan yang diinginkan.
3. Pilih mode **Solo Player**.
4. Pemain akan diberikan papan berisi bidak Gnosis yang posisinya diacak.
5. Klik kotak pada papan untuk memindahkan bidak pada kolom tersebut.
6. Atur seluruh bidak hingga tidak terdapat konflik horizontal maupun diagonal.
7. Pastikan seluruh posisi bidak sudah aman.
8. Ketika jumlah konflik mencapai **0**, kemenangan akan terdeteksi secara otomatis.
9. Tunggu animasi transisi selama kurang lebih 2 detik.
10. Outro Story akan terbuka dan pemain dapat mengikuti dialog hingga selesai.

**Catatan penting:**

- Outro hanya dipicu melalui kemenangan pada mode Solo Player.
- Menang pada mode Solo vs Phanes maupun Agent vs Agent tidak memicu Outro Story.
- Pemain dapat menggunakan Bantuan Tsaritsa maksimal 3 kali dalam satu sesi permainan.
- Pemain juga dapat menyelesaikan puzzle tanpa menggunakan bantuan sama sekali.

---

## 🎛️ Fitur dan Kontrol Permainan

| Kontrol | Fungsi |
|---|---|
| Klik kiri | Memilih menu atau memindahkan bidak pada papan. |
| Space | Melanjutkan dialog Intro dan Outro. |
| Enter | Melanjutkan dialog Intro dan Outro. |
| H | Menggunakan Bantuan Tsaritsa pada mode Solo dan Solo vs Phanes. |
| F11 | Mengaktifkan atau menonaktifkan Fullscreen. |
| Escape | Keluar dari Fullscreen. |
| Skip | Melewati dialog Intro atau Outro. |

### Fitur Tambahan

**1. Dynamic Board Size**

Pemain dapat mengatur ukuran papan melalui Main Menu dengan pilihan ukuran:

- 4 × 4
- 5 × 5
- 6 × 6
- 7 × 7
- 8 × 8
- 9 × 9
- 10 × 10
- 11 × 11
- 12 × 12

Ukuran awal yang digunakan adalah 8 × 8.

**2. Bantuan Tsaritsa (Hint System)**

Fitur bantuan yang memberikan petunjuk perpindahan bidak berdasarkan strategi algoritma yang digunakan.

Bantuan tersedia maksimal tiga kali dalam satu sesi permainan.

**3. Animated Algorithm Visualization**

Setiap proses pencarian algoritma divisualisasikan melalui animasi perpindahan bidak sehingga pemain dapat mengamati bagaimana AI mencari solusi.

**4. Conflict Graph**

Khusus pada mode Agent vs Agent, tersedia grafik yang memperlihatkan perubahan jumlah konflik selama proses pencarian berlangsung.

**5. Responsive Window**

Game mendukung perubahan ukuran jendela dan mode Fullscreen.

**6. Visual Novel System**

Intro dan Outro menggunakan dialog karakter, ekspresi sprite, pergantian latar belakang, serta animasi transisi.

**7. Cryo Snowfall Effect**

Efek salju yang memberikan suasana visual sesuai dengan tema Cryo dan wilayah Snezhnaya.

---

## 🧠 Algoritma yang Digunakan

Program mengimplementasikan lima algoritma pencarian untuk menyelesaikan N-Queens Problem.

### 1. Depth-First Search (DFS)
Melakukan eksplorasi solusi secara mendalam. Algoritma akan mencoba menempatkan bidak pada posisi yang aman dan melakukan backtracking apabila ditemukan konflik.

### 2. Steepest-Ascent Hill Climbing (SAHC)
Memeriksa seluruh kemungkinan perpindahan bidak dan memilih konfigurasi yang memberikan penurunan jumlah konflik paling besar.

### 3. First-Choice Hill Climbing (FCHC)
Memeriksa kemungkinan perpindahan secara acak dan langsung memilih posisi pertama yang menghasilkan jumlah konflik lebih rendah.

### 4. Random-Restart Hill Climbing (RHC)
Menggunakan pendekatan Hill Climbing dengan melakukan pengacakan konfigurasi awal kembali apabila pencarian mengalami local optimum.

### 5. Min-Conflicts (MC)
Memilih bidak yang mengalami konflik kemudian memindahkannya ke posisi dengan jumlah konflik paling sedikit hingga ditemukan solusi atau proses pencarian berakhir.

---

## 🛠️ Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman utama. |
| Pygame | Framework untuk GUI, rendering, animasi, dan interaksi permainan. |
| Random | Menghasilkan konfigurasi papan dan variasi pencarian secara acak. |
| Time | Mengukur waktu komputasi dan mengatur animasi. |
| Math | Mendukung perhitungan efek visual. |
| OS | Mengelola direktori dan pemanggilan aset. |
| Sys | Mendukung pengelolaan program dan proses keluar aplikasi. |

---

## 📁 Struktur Repository

```text
Tugas-besar-PKA_B1/
│
├── Assets/
│   ├── Background Intro
│   ├── Background Menu
│   ├── Background Outro
│   ├── Background Gameplay
│   ├── Sprite Phanes
│   ├── Sprite Tsaritsa
│   ├── Gnosis Anemo
│   ├── Gnosis Cryo
│   ├── Gnosis Dendro
│   ├── Gnosis Electro
│   ├── Gnosis Geo
│   ├── Gnosis Hydro
│   ├── Gnosis Pyro
│   └── zhcn.ttf
│
├── N-quenn.py
├── README.md
└── .gitignore
```

---

## 🚀 Cara Menjalankan Program

### 1. Persiapan

Pastikan perangkat sudah memiliki:

- Python 3.x
- Pip (Python Package Installer)

Python dapat diunduh melalui:

https://www.python.org/downloads/

### 2. Clone Repository

Buka terminal atau Git Bash, kemudian jalankan:

```bash
git clone https://github.com/edwinkurniawan-ewq/Tugas-besar-PKA_B1.git
```

Masuk ke direktori repository:

```bash
cd Tugas-besar-PKA_B1
```

### 3. Install Dependency

Install library Pygame menggunakan perintah:

```bash
pip install pygame
```

Pastikan instalasi berhasil:

```bash
python -m pygame.examples.aliens
```

Perintah tersebut hanya untuk menguji instalasi Pygame. Tutup jendela demo setelah pengujian.

### 4. Jalankan Game

Jalankan file utama menggunakan perintah:

```bash
python N-quenn.py
```

Jika menggunakan Windows dan perintah `python` tidak dikenali, gunakan:

```bash
py N-quenn.py
```

### 5. Mulai Bermain

Setelah program dijalankan:

1. Intro Story akan ditampilkan.
2. Klik layar atau tekan Space/Enter untuk melanjutkan dialog.
3. Setelah cerita selesai, Main Menu akan terbuka.
4. Pilih ukuran papan dan mode permainan.
5. Mulai permainan!

**Penting:** Pastikan folder `Assets` tetap berada dalam direktori yang sama dengan `N-quenn.py` karena seluruh gambar, sprite, dan font yang digunakan game dimuat dari folder tersebut.

---

## 🎯 Tujuan Pengembangan

Melalui proyek ini, diharapkan mahasiswa dapat:

1. Memahami penerapan konsep Artificial Intelligence dalam penyelesaian masalah.
2. Mengimplementasikan algoritma pencarian dalam permasalahan N-Queens.
3. Membandingkan karakteristik dan performa beberapa algoritma AI.
4. Memvisualisasikan proses pencarian solusi melalui antarmuka interaktif.
5. Mengembangkan aplikasi berbasis Python dengan GUI menggunakan Pygame.

---

## 👨‍💻 Contributors

Developed by **Kelompok B1 – Pengantar Kecerdasan Artifisial**

- Ghithrif Asyraf
- Dzaky Icksan Kastara
- Abdul Mutalif
- Edwin Kurniawan Eka Julianda
- Kenzo Faeyza Xavier

---

<p align="center">
  <b>Tsaritsa: Searching for Gnosis</b><br>
  "Mari kita lihat cinta mana yang akan menang."
</p>
