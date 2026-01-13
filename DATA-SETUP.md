# MovieLens Dataset Kurulumu

25M veriseti üzerine anlatılmıştır diğer veri setlerinde de çalışacaktır.

## Genel Bakış

The Moviek application requires the **MovieLens 25M** dataset, which contains:

- 25 million ratings
- 62,000 film
- 162,000 kullanıcı

**Veriseti Boyutu:** ~265 MB (sıkıştırılmış), ~1.5 GB (uncompress edilmiş)

## Hızlı kurulum

### 1. Yol: Otomatik Kurulum (Önerilen)

**Linux/Mac:**

```bash
chmod +x scripts/init-data.sh
./scripts/init-data.sh
```

**Windows:**

```cmd
scripts\init-data.bat
```

### 2. Yol: Manual Kurulum

1. **Verisetini İndir:**
   - https://grouplens.org/datasets/movielens/25m/
   - "Download" butonuna tıkla ve zipi indir `ml-25m.zip` (~265 MB)

2. **Zipi Klasöre Çıkar:**

   **Linux/Mac:**

   ```bash
   cd data
   curl -L -O https://files.grouplens.org/datasets/movielens/ml-25m.zip
   unzip ml-25m.zip
   ```

   **Windows (PowerShell):**

   ```powershell
   cd data
   Invoke-WebRequest -Uri "https://files.grouplens.org/datasets/movielens/ml-25m.zip" -OutFile "ml-25m.zip"
   Expand-Archive -Path "ml-25m.zip" -DestinationPath "."
   ```

3. **Doğrulama:**
   ```
   data/
   └── ml-25m/
       ├── movies.csv
       ├── ratings.csv
       ├── tags.csv
       ├── links.csv
       ├── genome-scores.csv
       ├── genome-tags.csv
       └── README.txt
   ```

## Docker Kurulumu

### With Existing Dataset

If you already have the dataset downloaded:

```bash
# Ensure dataset is in the data directory
ls data/ml-25m/ratings.csv  # Should exist

# Start Docker
docker compose up --build
```

### Veriseti Dışında

```bash
# Docker'ı başlat
docker compose up -d --build

# docker'ı initialize et
docker exec -it moviek_app bash /app/scripts/init-data.sh

# Yeniden Başlat
docker compose restart
```

## Veriseti Dosyaları

### Gerekli Dosyalar

- **`ratings.csv`** (Gerekli!!!) - User ratings
  - Format: `userId,movieId,rating,timestamp`
  - Size: ~700 MB
  - 25,000,095 ratings

- **`movies.csv`** (Gerekli!!!) - Movie metadata
  - Format: `movieId,title,genres`
  - Size: ~2 MB
  - 62,423 movies

### Opsiyonel Datalar

- `tags.csv` - User-generated tags (1.1 million tags)
- `links.csv` - Links to IMDb and TMDb
- `genome-scores.csv` - Tag relevance scores
- `genome-tags.csv` - Tag descriptions

## Veriseti Lisansı

The MovieLens Veriseti, GroupLens Araştırmalarından alınmıştır.

**Citation:**

```
F. Maxwell Harper and Joseph A. Konstan. 2015.
The MovieLens Datasets: History and Context.
ACM Transactions on Interactive Intelligent Systems (TiiS) 5, 4: 19:1–19:19.
https://doi.org/10.1145/2827872
```

**Lisans:** Ücretsiz, genel kullanım

**Terms of Use:** https://grouplens.org/datasets/movielens/25m/

## Alternatif Verisetleri

### MovieLens 1M (Daha küçük ve hızlı)

- **Size:** ~6 MB sıkıştırılmış
- **Ratings:** 1 milyon
- **Download:** https://grouplens.org/datasets/movielens/1m/

### MovieLens 100K (Test için)

- **Size:** ~5 MB sıkıştırılmış
- **Ratings:** 100,000
- **Download:** https://grouplens.org/datasets/movielens/100k/

## Kaynaklar

- **MovieLens Homepage:** https://movielens.org/
- **GroupLens Research:** https://grouplens.org/
- **Dataset Documentation:** See `data/ml-25m/README.txt` after download
- **LightFM Documentation:** https://making.lyst.com/lightfm/docs/home.html
- **Project Documentation:** See main `README.md`
