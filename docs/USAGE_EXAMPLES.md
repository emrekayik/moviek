# 🎬 Moviek Kullanım Örnekleri

Bu dokümanda Moviek film öneri sisteminin nasıl kullanılacağına dair detaylı örnekler bulabilirsiniz.

## 📋 İçindekiler

1. [Temel Kullanım](#temel-kullanım)
2. [Algoritma Karşılaştırması](#algoritma-karşılaştırması)
3. [Örnek Senaryolar](#örnek-senaryolar)
4. [İpuçları ve Püf Noktaları](#ipuçları-ve-püf-noktaları)
5. [API Kullanımı (Programatik)](#api-kullanımı-programatik)

---

## Temel Kullanım

### Adım 1: Uygulamayı Başlatın

```bash
# Docker ile
docker compose up --build

# Veya lokal olarak
uv run streamlit run src/app.py
```

Tarayıcınızda http://localhost:8501 adresine gidin.

### Adım 2: Film Arama ve Seçimi

1. **Sol panelde** arama kutusunu bulun
2. İlgilendiğiniz film türünü veya adını yazın
3. Listeden bir film seçin

**Örnek Aramalar:**
- "Matrix" → Matrix serisi filmlerini bulur
- "Star Wars" → Star Wars filmlerini listeler
- "Godfather" → Godfather filmlerini gösterir

### Adım 3: Öneri Algoritması Seçin

Sidebar'da (sol üst menü) 3 seçenek vardır:

- **🔀 Hibrit (Önerilen):** En dengeli sonuçlar için
- **🧠 AI Embeddings:** AI tabanlı öneriler için
- **🎭 Tür Benzerliği:** Aynı türdeki filmler için

### Adım 4: Önerileri Alın

"🚀 Benzer Filmleri Öner" butonuna basın ve sonuçları inceleyin!

---

## Algoritma Karşılaştırması

### Senaryo: "The Dark Knight" Filmi Seçildi

#### 1. Hibrit Algoritma (Önerilen)

**Özellik:**
- %60 AI Embeddings + %40 Tür Benzerliği
- En dengeli sonuçlar

**Beklenen Öneriler:**
```
1. The Dark Knight Rises - Aksiyon|Suç|Drama|IMAX (98.5%)
2. Batman Begins - Aksiyon|Suç|Drama|IMAX (96.2%)
3. Inception - Aksiyon|Suç|Drama|Gizem|Sci-Fi (94.8%)
4. The Prestige - Drama|Gizem|Sci-Fi|Gerilim (91.3%)
5. Interstellar - Macera|Drama|Sci-Fi (89.7%)
```

**Ne zaman kullanılır:** Çoğu durumda en iyi seçimdir.

#### 2. AI Embeddings

**Özellik:**
- LightFM modelinin öğrendiği gizli özellikler
- Kullanıcı davranışlarına dayalı
- Tür sınırlaması yok

**Beklenen Öneriler:**
```
1. The Dark Knight Rises - (99.2%)
2. Inception - (95.6%)
3. The Avengers - (92.1%)
4. Iron Man - (90.8%)
5. The Matrix - (89.5%)
```

**Ne zaman kullanılır:** 
- Farklı türlerden öneriler istediğinizde
- AI'ın öğrendiği kalıpları merak ettiğinizde

#### 3. Tür Benzerliği

**Özellik:**
- Sadece film türlerine bakar
- Basit ama etkili
- Hızlı sonuçlar

**Beklenen Öneriler:**
```
1. Batman Begins - Aksiyon|Suç|Drama (100%)
2. The Dark Knight Rises - Aksiyon|Suç|Drama (100%)
3. Batman v Superman - Aksiyon|Macera|Fantezi (66.7%)
4. Man of Steel - Aksiyon|Macera|Fantezi|Sci-Fi (50%)
5. Watchmen - Aksiyon|Drama|Gizem (66.7%)
```

**Ne zaman kullanılır:**
- Sadece belirli türdeki filmler istediğinizde
- Hızlı sonuç istediğinizde

---

## Örnek Senaryolar

### Senaryo 1: Drama Filmi Arıyorum

**Seçilen Film:** "The Shawshank Redemption (1994)"
**Tür:** Suç|Drama

**Adımlar:**
1. Arama kutusuna "Shawshank" yazın
2. Listeden filmi seçin
3. Algoritma: **Hibrit** (önerilen)
4. Öneri sayısı: **10**
5. "Benzer Filmleri Öner" butonuna basın

**Beklenen Sonuçlar:**
- The Green Mile
- The Godfather
- Schindler's List
- Forrest Gump
- Pulp Fiction

**Neden bu filmler?**
- Aynı türde (Drama)
- Benzer IMDB puanları
- Benzer kullanıcı beğenileri

---

### Senaryo 2: Bilim Kurgu Severim

**Seçilen Film:** "Interstellar (2014)"
**Tür:** Macera|Drama|Sci-Fi

**Adımlar:**
1. Arama: "Interstellar"
2. Algoritma: **AI Embeddings**
3. Öneri sayısı: **15**

**Beklenen Sonuçlar:**
- Inception
- The Matrix
- Blade Runner 2049
- Arrival
- Ex Machina
- 2001: A Space Odyssey

**Neden AI Embeddings?**
- Farklı türlerden ama benzer temalarda filmler
- Derin anlamsal benzerlikler
- Kullanıcı tercihlerine dayalı

---

### Senaryo 3: Sadece Korku Filmleri

**Seçilen Film:** "The Conjuring (2013)"
**Tür:** Korku|Gerilim

**Adımlar:**
1. Arama: "Conjuring"
2. Algoritma: **Tür Benzerliği**
3. Öneri sayısı: **10**

**Beklenen Sonuçlar:**
- The Conjuring 2
- Insidious
- Sinister
- The Exorcist
- The Ring

**Neden Tür Benzerliği?**
- Sadece korku filmlerini istiyorsunuz
- Tür garantisi
- Hızlı ve tutarlı sonuçlar

---

### Senaryo 4: Klasik Filmler

**Seçilen Film:** "Casablanca (1942)"
**Tür:** Drama|Romantik

**Adımlar:**
1. Arama: "Casablanca"
2. Algoritma: **Hibrit**
3. Öneri sayısı: **10**

**Beklenen Sonuçlar:**
- Gone with the Wind
- It's a Wonderful Life
- Roman Holiday
- Sunset Boulevard
- The Philadelphia Story

---

## İpuçları ve Püf Noktaları

### 🎯 En İyi Sonuçlar İçin

#### 1. Doğru Algoritmayı Seçin

| İstediğiniz | Algoritma | Neden |
|-------------|-----------|-------|
| Dengeli öneriler | Hibrit | Her iki yöntemin avantajı |
| Sürpriz öneriler | AI Embeddings | Beklenmedik ama kaliteli öneriler |
| Aynı tür filmler | Tür Benzerliği | Tür garantisi |

#### 2. Öneri Sayısını Ayarlayın

- **5 öneri:** Çok seçici, sadece en iyiler
- **10 öneri:** Dengeli (önerilen)
- **15-20 öneri:** Çok seçenek, keşfetmek için

#### 3. Popüler Filmlerle Başlayın

İlk kullanımda popüler filmler daha iyi sonuç verir:
- ✅ The Dark Knight, Inception, Matrix
- ⚠️ Çok niş veya az bilinen filmler

#### 4. Arama İpuçları

```
✅ İyi aramalar:
- "Matrix" → Spesifik
- "Star Wars" → Seri adı
- "Godfather" → Ana kelime

❌ Kötü aramalar:
- "iyi film" → Çok genel
- "aksiyon" → Sadece tür
- "2020" → Sadece yıl
```

### 🚀 Performans İyileştirme

#### Hızlı Sonuç İstiyorsanız

```python
# src/app.py dosyasında
rec.load_and_filter_data(limit=100_000)  # Daha az veri
rec.train_model(epochs=5)  # Daha az epoch
```

#### Daha İyi Kalite İstiyorsanız

```python
# src/app.py dosyasında
rec.load_and_filter_data(limit=1_000_000)  # Daha fazla veri
rec.train_model(epochs=15, no_components=50)  # Daha fazla epoch
```

### 🔍 Sonuçları Yorumlama

#### Benzerlik Skorları

- **90-100%:** Çok benzer, neredeyse aynı türde
- **80-89%:** Benzer, iyi bir öneri
- **70-79%:** Orta benzerlik, denemeye değer
- **60-69%:** Az benzer, farklı ama ilginç olabilir

#### Ortak Türler

Eğer önerilen filmle seçtiğiniz film arasında ortak türler varsa, bu iyi bir göstergedir:

```
Seçilen: The Dark Knight (Aksiyon|Suç|Drama)
Önerilen: Inception (Aksiyon|Suç|Drama|Gizem)
Ortak: Aksiyon, Suç, Drama → Güçlü öneri!
```

---

## API Kullanımı (Programatik)

### Python ile Doğrudan Kullanım

```python
from recommender import MovieRecommender

# Öneri sistemini başlat
rec = MovieRecommender("/app/data/ml-25m")
rec.load_and_filter_data(limit=500_000)
rec.train_model(epochs=10)

# Film listesini al
movies = rec.get_movie_list()
print(f"Toplam {len(movies)} film")

# İlk 5 filmi göster
for movie in movies[:5]:
    print(f"{movie['title']} - {movie['genres']}")

# Benzer film öner
movie_id = 1  # Toy Story
recommendations, error = rec.recommend_similar_movies(
    movie_id,
    n_items=10,
    method="hybrid"
)

if error:
    print(f"Hata: {error}")
else:
    print(f"\n{recommendations[0]['title']} filmine benzer filmler:\n")
    for idx, movie in enumerate(recommendations, 1):
        print(f"{idx}. {movie['title']}")
        print(f"   Tür: {movie['genres']}")
        print(f"   Skor: {movie['score']:.4f}")
        print(f"   Yöntem: {movie['method']}\n")
```

### Algoritma Karşılaştırması

```python
movie_id = 260  # Star Wars

print("=== ALGORITMALAR KARŞILAŞTIRMASI ===\n")

for method in ["embedding", "genre", "hybrid"]:
    recommendations, _ = rec.recommend_similar_movies(
        movie_id,
        n_items=5,
        method=method
    )
    
    print(f"{method.upper()} Algoritması:")
    for rec_movie in recommendations:
        print(f"  - {rec_movie['title']} ({rec_movie['score']:.2f})")
    print()
```

### Batch İşleme

```python
# Birden fazla film için öneri al
movie_ids = [1, 260, 858, 2571]  # Toy Story, Star Wars, Godfather, Matrix

all_recommendations = {}

for mid in movie_ids:
    recs, error = rec.recommend_similar_movies(mid, n_items=5)
    if not error:
        all_recommendations[mid] = recs

# Sonuçları kaydet
import json
with open("recommendations.json", "w", encoding="utf-8") as f:
    json.dump(all_recommendations, f, ensure_ascii=False, indent=2)
```

### CSV'ye Aktarma

```python
import pandas as pd

# Önerileri al
movie_id = 260  # Star Wars
recommendations, _ = rec.recommend_similar_movies(movie_id, n_items=20)

# DataFrame'e çevir
df = pd.DataFrame(recommendations)

# CSV olarak kaydet
df.to_csv("star_wars_recommendations.csv", index=False, encoding="utf-8")
print("Öneriler star_wars_recommendations.csv dosyasına kaydedildi!")
```

---

## Sık Sorulan Sorular

### S: Neden bazı filmler bulunamıyor?

**C:** Film, eğitim setinde olmayabilir. Veri seti limiti 500,000 rating ile sınırlıdır. Daha fazla film için `limit` parametresini artırın.

### S: Öneriler neden değişiyor?

**C:** Model her eğitimde biraz farklı sonuçlar üretebilir. Tutarlı sonuçlar için `random_state` parametresi eklenebilir.

### S: Hangi algoritma en iyisi?

**C:** Genellikle **Hibrit**. Ancak:
- Sadece aynı türdeki filmler istiyorsanız: **Tür Benzerliği**
- Farklı türlerden öneriler istiyorsanız: **AI Embeddings**

### S: Sonuçlar çok yavaş geliyor

**C:** 
```python
# Veri boyutunu küçült
rec.load_and_filter_data(limit=100_000)

# Epoch sayısını azalt
rec.train_model(epochs=5)
```

### S: Öneri listesi boş geliyor

**C:** 
- Farklı bir algoritma deneyin
- Öneri sayısını artırın
- Daha popüler bir film seçin

---

## Gelişmiş Kullanım

### Özel Model Parametreleri

```python
# Daha fazla latent factor
rec.train_model(epochs=10, no_components=50)

# Daha fazla thread
rec.model.fit(rec.interactions, epochs=10, num_threads=4)
```

### Filtreleme

```python
# Sadece belirli türdeki filmleri al
drama_movies = [
    m for m in rec.get_movie_list()
    if "Drama" in m['genres']
]

print(f"{len(drama_movies)} drama filmi bulundu")
```

### Özel Benzerlik Fonksiyonu

```python
from sklearn.metrics.pairwise import euclidean_distances

# Öklid mesafesi ile benzerlik
distances = euclidean_distances(
    target_embedding,
    rec.item_embeddings
)

# En yakın filmleri bul
similar_indices = np.argsort(distances[0])[1:11]
```

---

## Sonuç

Moviek film öneri sistemi, güçlü algoritmaları kullanıcı dostu bir arayüzle birleştiriyor. Bu kılavuzdaki örnekleri takip ederek sistemi en verimli şekilde kullanabilirsiniz.

**Mutlu film keşifleri! 🎬🍿**

---

## Ek Kaynaklar

- **Ana README:** [README.md](../README.md)
- **Docker Kurulumu:** [README.Docker.md](../README.Docker.md)
- **Veri Seti Kurulumu:** [DATA-SETUP.md](../DATA-SETUP.md)
- **Docker Komutları:** [DOCKER-CHEATSHEET.md](../DOCKER-CHEATSHEET.md)
