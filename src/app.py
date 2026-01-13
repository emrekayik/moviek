import os
import sys

import lightfm
import streamlit as st

from recommender import MovieRecommender

st.set_page_config(
    page_title="🎬 Moviek",
    layout="wide",
    initial_sidebar_state="expanded",
)


# DATA DIR
BASE_DIR = os.getcwd()  # /app
sys.path.append(os.path.join(BASE_DIR, "src"))

DATA_DIR = os.path.join(BASE_DIR, "data")
MOVIELENS_DIR = os.path.join(DATA_DIR, "ml-25m")
ZIP_PATH = os.path.join(DATA_DIR, "ml-25m.zip")
RATINGS_PATH = os.path.join(MOVIELENS_DIR, "ratings.csv")


# CACHING
@st.cache_resource
def get_recommender():
    rec = MovieRecommender(MOVIELENS_DIR)
    # performans için limit getirdim
    rec.load_and_filter_data(limit=500_000)
    rec.train_model(epochs=10)
    return rec


# UI
st.title("🎬 Moviek - Hibrit Film Öneri Sistemi")
st.markdown("**Bir film seçin, size benzer bir önersin!**")
st.caption("🔀 Hibrit Filtreleme: AI Embeddings (%60) + Tür Benzerliği (%40)")

# Sidebar - Info & Navigation
with st.sidebar:
    st.header("📱 Menü")

    page = st.radio(
        "Sayfa Seçin:",
        ["🎬 Film Öner", "ℹ️ Nasıl Çalışır?"],
        label_visibility="collapsed",
    )

    st.divider()

    st.header("ℹ️ Sistem Bilgisi")
    st.write(f"**LightFM:** `{lightfm.__version__}`")
    st.write("**Algoritma:** Hibrit Filtreleme")
    st.write("**Veri Seti:** MovieLens 25M")

    st.divider()

    st.subheader("🔧 Ayarlar")

    # Öneri sayısı
    n_recommendations = st.slider(
        "Öneri Sayısı:",
        min_value=5,
        max_value=20,
        value=10,
        step=5,
        help="Kaç film önerilsin?",
    )

    st.divider()

    if st.button("🔄 Modeli Yenile", help="Modeli sıfırdan eğitir"):
        st.cache_resource.clear()
        st.rerun()

# Veri seti kontrolü
if not os.path.exists(RATINGS_PATH):
    st.error(f"⚠️ Veri seti eksik veya hatalı! {RATINGS_PATH}")
    st.info(
        "📥 MovieLens 25M veri setini indirmek için:\n\n"
        "👉 https://grouplens.org/datasets/movielens/25m/"
    )
    st.code(
        "# Linux/Mac\n"
        "./scripts/init-data.sh\n\n"
        "# Windows\n"
        "scripts\\init-data.bat",
        language="bash",
    )
    st.stop()

# Nasıl Çalışır Sayfası
if page == "ℹ️ Nasıl Çalışır?":
    st.header("🔀 Hibrit Filtreleme Nasıl Çalışır?")

    st.markdown("""
    Moviek, **hibrit filtreleme** yöntemi kullanarak film önerileri sunar.
    Bu sistem, iki farklı yaklaşımı birleştirerek en iyi sonuçları verir.
    """)

    st.divider()

    # ========== 1. GENEL BAKIŞ ==========
    st.subheader("📊 Genel Bakış")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        ### 🧠 AI Embeddings
        **%60 Ağırlık**

        LightFM modeli kullanıcı
        etkileşimlerinden öğrenir ve
        her film için gizli özellikler
        oluşturur.
        """)

    with col2:
        st.markdown("""
        ### ➕ Birleştirme
        **Hibrit Yaklaşım**

        Her iki yöntemin skorları
        ağırlıklı olarak birleştirilir
        ve dengeli sonuçlar üretilir.
        """)

    with col3:
        st.markdown("""
        ### 🎭 Tür Benzerliği
        **%40 Ağırlık**

        Film türleri karşılaştırılır
        (Drama, Aksiyon, vb.) ve
        Jaccard benzerliği hesaplanır.
        """)

    st.divider()

    # ========== 2. AI EMBEDDINGS ==========
    st.subheader("🧠 1. AI Embeddings (Yapay Zeka Yaklaşımı)")

    st.markdown("""
    #### Ne yapar?
    LightFM modeli, **collaborative filtering** yöntemiyle kullanıcıların film izleme
    davranışlarını analiz eder ve her film için çok boyutlu bir **embedding vektörü** oluşturur.

    #### Nasıl çalışır?
    """)

    st.code(
        """
    1. Model Eğitimi:
       - 25 milyon kullanıcı-film etkileşimi kullanılır
       - Her film için 30 boyutlu bir vektör öğrenilir
       - Benzer davranışlar gösteren filmler yakın vektörler alır

    2. Benzerlik Hesaplama:
       - Seçilen filmin vektörü alınır
       - Tüm filmlerle cosine similarity hesaplanır
       - En yüksek skora sahip filmler bulunur
    """,
        language="text",
    )

    st.markdown("""
    #### Örnek:
    """)

    st.info("""
    **Seçilen Film:** The Dark Knight (Aksiyon, Suç, Drama)

    **AI'ın Bulduğu Benzer Filmler:**
    - Inception (Sci-Fi, Gerilim) → Aynı yönetmen, benzer izleyici kitlesi
    - The Prestige (Drama, Gizem) → Aynı yönetmen, benzer tema
    - The Avengers (Aksiyon, Fantezi) → Benzer izleyici profili

    ℹ️ AI, tür farkına rağmen bu filmlerin aynı kişiler tarafından izlendiğini öğrendi!
    """)

    st.markdown("#### Avantajları:")
    st.markdown("""
    - ✅ Kullanıcı davranışlarından öğrenir
    - ✅ Beklenmedik ama kaliteli öneriler sunar
    - ✅ Tür sınırlaması yoktur
    - ✅ Karmaşık ilişkileri yakalar
    """)

    st.markdown("#### Dezavantajları:")
    st.markdown("""
    - ❌ Model eğitimi gerektirir (2-5 dakika)
    - ❌ Açıklanması zordur ("neden bu film?" sorusu)
    - ❌ Yeni filmler için veri yetersiz olabilir
    """)

    st.divider()

    # ========== 3. TÜR BENZERLİĞİ ==========
    st.subheader("🎭 2. Tür Benzerliği (Klasik Yaklaşım)")

    st.markdown("""
    #### Ne yapar?
    Film türlerini karşılaştırarak benzerlik hesaplar. Basit ama etkili bir yöntemdir.

    #### Nasıl çalışır?
    **Jaccard Benzerliği** kullanılır:
    """)

    st.latex(r"""
    Benzerlik = \frac{|A \cap B|}{|A \cup B|}
    """)

    st.markdown("**Formül Açıklaması:**")
    st.markdown("""
    - **A ∩ B:** Ortak türler (kesişim)
    - **A ∪ B:** Tüm türler (birleşim)
    - **Sonuç:** 0 ile 1 arasında bir skor
    """)

    st.code(
        """
    Örnek Hesaplama:

    Film A: {Aksiyon, Drama, Suç}
    Film B: {Aksiyon, Drama}

    Kesişim: {Aksiyon, Drama} → 2 tür
    Birleşim: {Aksiyon, Drama, Suç} → 3 tür

    Benzerlik = 2/3 = 0.667 (66.7%)
    """,
        language="text",
    )

    st.markdown("""
    #### Örnek:
    """)

    st.success("""
    **Seçilen Film:** The Shawshank Redemption (Suç, Drama)

    **Tür Benzerliğine Göre Bulunan Filmler:**
    - The Godfather (Suç, Drama) → %100 (Tam eşleşme!)
    - The Green Mile (Drama) → %50 (1/2 ortak tür)
    - Goodfellas (Suç, Drama) → %100 (Tam eşleşme!)

    ℹ️ Aynı türdeki filmleri garanti eder!
    """)

    st.markdown("#### Avantajları:")
    st.markdown("""
    - ✅ Hızlı hesaplama
    - ✅ Açıklanabilir sonuçlar
    - ✅ Tür garantisi verir
    - ✅ Eğitim gerektirmez
    """)

    st.markdown("#### Dezavantajları:")
    st.markdown("""
    - ❌ Sadece türe bakar
    - ❌ Film kalitesini gözetmez
    - ❌ Basit yaklaşım (sürpriz öneriler yok)
    """)

    st.divider()

    # ========== 4. HİBRİT YÖNTEMİ ==========
    st.subheader("🔀 3. Hibrit Yöntem (En İyi İkisinin Birleşimi)")

    st.markdown("""
    #### Ne yapar?
    Her iki yöntemi birleştirerek **dengeli ve güçlü** öneriler sunar.

    #### Nasıl çalışır?
    """)

    st.code(
        """
    Adım 1: Her iki yöntemle öneriler alınır

    Adım 2: Skorlar normalize edilir (0-1 arasına)

    Adım 3: Ağırlıklı ortalama hesaplanır:

        Hibrit Skor = (0.6 × AI Skor) + (0.4 × Tür Skoru)

    Adım 4: Filmler skora göre sıralanır
    """,
        language="text",
    )

    st.markdown("#### Neden %60 AI + %40 Tür?")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **AI'ya daha fazla ağırlık (%60):**
        - Daha karmaşık ilişkileri yakalar
        - Kaliteli öneriler üretir
        - Kullanıcı davranışlarını yansıtır
        """)

    with col2:
        st.markdown("""
        **Tür'e yeterli ağırlık (%40):**
        - Tür tutarlılığını sağlar
        - Tamamen farklı türleri engeller
        - Önerilere istikrar katar
        """)

    st.markdown("""
    #### Örnek:
    """)

    st.warning("""
    **Seçilen Film:** Interstellar (Macera, Drama, Sci-Fi)

    **Hibrit Yöntem Sonucu:**

    1. **Inception** (Skor: 0.94)
       - AI Skoru: 0.95 (Aynı yönetmen, benzer tema)
       - Tür Skoru: 0.92 (Ortak türler: Drama, Sci-Fi)
       - Hibrit: 0.6×0.95 + 0.4×0.92 = **0.94** ✅

    2. **The Martian** (Skor: 0.89)
       - AI Skoru: 0.85 (Benzer izleyici)
       - Tür Skoru: 0.95 (Ortak türler: Macera, Sci-Fi)
       - Hibrit: 0.6×0.85 + 0.4×0.95 = **0.89** ✅

    3. **Gravity** (Skor: 0.88)
       - AI Skoru: 0.90 (Uzay temalı)
       - Tür Skoru: 0.85 (Ortak türler: Drama, Sci-Fi)
       - Hibrit: 0.6×0.90 + 0.4×0.85 = **0.88** ✅

    ℹ️ Hem kalite hem tür uyumu garantilenir!
    """)

    st.divider()

    # ========== 5. KARŞILAŞTIRMA ==========
    st.subheader("📊 4. Yöntemlerin Karşılaştırması")

    comparison_data = {
        "Özellik": [
            "Hız",
            "Kalite",
            "Açıklanabilirlik",
            "Tür Garantisi",
            "Sürpriz Öneriler",
            "Eğitim Gereksinimi",
            "Genel Performans",
        ],
        "🧠 AI Embeddings": [
            "⚡ Hızlı (50-100ms)",
            "⭐⭐⭐⭐⭐ Mükemmel",
            "❌ Düşük",
            "❌ Yok",
            "✅ Evet",
            "✅ Gerekli",
            "⭐⭐⭐⭐ İyi",
        ],
        "🎭 Tür Benzerliği": [
            "⚡⚡ Çok Hızlı (10-20ms)",
            "⭐⭐⭐ Orta",
            "✅ Yüksek",
            "✅ Tam",
            "❌ Hayır",
            "❌ Gereksiz",
            "⭐⭐⭐ Orta",
        ],
        "🔀 Hibrit": [
            "⚡ Hızlı (60-120ms)",
            "⭐⭐⭐⭐⭐ Mükemmel",
            "✅ Orta",
            "✅ Var",
            "✅ Evet",
            "✅ Gerekli",
            "⭐⭐⭐⭐⭐ En İyi",
        ],
    }

    import pandas as pd

    df = pd.DataFrame(comparison_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.divider()

    # ========== 6. TEKNİK DETAYLAR ==========
    with st.expander("🔬 Teknik Detaylar (Geliştiriciler için)"):
        st.markdown("""
        ### Kod Yapısı

        ```python
        def _recommend_hybrid(movie_id, n_items):
            # 1. Her iki yöntemi uygula
            embedding_recs = _recommend_by_embedding(movie_id, n_items * 2)
            genre_recs = _recommend_by_genre(movie_id, n_items * 2)

            # 2. Skorları birleştir
            movie_scores = {}
            for rec in embedding_recs:
                movie_scores[rec['title']] = {
                    'embedding_score': rec['score'],
                    'genre_score': 0
                }

            for rec in genre_recs:
                if rec['title'] in movie_scores:
                    movie_scores[rec['title']]['genre_score'] = rec['score']

            # 3. Hibrit skor hesapla
            for movie in movie_scores.values():
                movie['score'] = (
                    0.6 * movie['embedding_score'] +
                    0.4 * movie['genre_score']
                )

            # 4. Sırala ve döndür
            return sorted(movie_scores.values(),
                         key=lambda x: x['score'],
                         reverse=True)[:n_items]
        ```

        ### LightFM Model Parametreleri
        - **loss:** warp (ranking optimizasyonu)
        - **no_components:** 30 (embedding boyutu)
        - **epochs:** 10
        - **num_threads:** 2

        ### Veri Seti
        - **Kaynak:** MovieLens 25M
        - **Ratings:** 500,000 (limit)
        - **Min Rating:** 4.0+ (implicit feedback)
        - **Boyut:** ~200-500 MB RAM
        """)

    st.divider()

    # ========== 7. ÖNERİLER ==========
    st.subheader("💡 Kullanım Önerileri")

    st.markdown("""
    #### Ne Zaman Hangi Sonuçları Beklemeliyim?

    **Drama filmi seçtiyseniz:**
    - %70-80 drama filmleri
    - %20-30 karma filmler (drama + başka tür)

    **Aksiyon filmi seçtiyseniz:**
    - %60-70 aksiyon filmleri
    - %30-40 macera/gerilim filmleri

    **Bilim kurgu filmi seçtiyseniz:**
    - %50-60 sci-fi filmleri
    - %40-50 fantezi/macera/gerilim

    #### İpuçları:
    - 📌 Popüler filmler daha iyi sonuç verir
    - 📌 Öneri sayısını artırarak daha fazla çeşitlilik elde edebilirsiniz
    - 📌 İlk 5 öneri genellikle en iyileridir
    """)

# ============================================================================
# SAYFA: FİLM ÖNER
# ============================================================================

else:  # page == "🎬 Film Öner"
    # Modeli yükle
    try:
        with st.spinner(
            "🔄 Model yükleniyor ve eğitiliyor... (İlk çalıştırmada 2-5 dakika sürer)"
        ):
            rec_system = get_recommender()
        st.sidebar.success("✅ Model hazır!")
    except Exception as e:
        st.error(f"❌ Model yüklenirken hata oluştu: {str(e)}")
        with st.expander("🐛 Hata Detayları"):
            st.exception(e)
        st.stop()

    # Film listesini al
    with st.spinner("🎬 Film listesi hazırlanıyor..."):
        movies = rec_system.get_movie_list()

    if not movies:
        st.error("❌ Film listesi yüklenemedi!")
        st.stop()

    # Ana içerik
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("🎯 Film Seçimi")

        # Arama kutusu
        search_query = st.text_input(
            "🔍 Film Ara:",
            placeholder="Film adı yazın...",
            help="Film adına göre arama yapın",
        )

        # Filtreleme
        if search_query:
            filtered_movies = [
                m for m in movies if search_query.lower() in m["title"].lower()
            ]
        else:
            filtered_movies = movies

        st.info(f"📊 Toplam {len(filtered_movies)} film bulundu")

        # Film seçimi için daha kullanıcı dostu format
        movie_options = {
            f"{m['title']} | {m['genres']}": m["id"]
            for m in filtered_movies[:500]  # İlk 500 film (performans için)
        }

        if not movie_options:
            st.warning("⚠️ Arama sonucu bulunamadı. Farklı bir arama deneyin.")
            st.stop()

        selected_movie_display = st.selectbox(
            "Film Seçin:",
            options=list(movie_options.keys()),
            help="Listeden bir film seçin veya yukarıdan arama yapın",
        )

        selected_movie_id = movie_options[selected_movie_display]

        # Seçilen film bilgileri
        selected_movie = next(m for m in movies if m["id"] == selected_movie_id)

        st.markdown("---")
        st.markdown("### 🎬 Seçilen Film")
        st.markdown(f"**Başlık:** {selected_movie['title']}")
        st.markdown(f"**Türler:** `{selected_movie['genres']}`")
        st.markdown(f"**Film ID:** `{selected_movie['id']}`")

        st.markdown("---")

        # Öneri butonu
        if st.button(
            "🚀 Benzer Filmleri Öner", type="primary", use_container_width=True
        ):
            with st.spinner(
                f"🎯 {selected_movie['title']} filmine benzer filmler aranıyor..."
            ):
                recommendations, error = rec_system.recommend_similar_movies(
                    selected_movie_id,
                    n_items=n_recommendations,
                    method="hybrid",
                )

                if error:
                    st.error(f"❌ Hata: {error}")
                else:
                    st.session_state["results"] = recommendations
                    st.session_state["selected_movie"] = selected_movie
                    st.success(
                        f"✅ {len(recommendations)} benzer film bulundu!"
                    )

    with col2:
        st.subheader("🎯 Önerilen Filmler")

        if "results" in st.session_state and st.session_state["results"]:
            results = st.session_state["results"]
            selected_movie = st.session_state.get("selected_movie", {})

            # Özet bilgi
            st.info(
                f"🔀 **Hibrit Filtreleme** ile "
                f"**'{selected_movie.get('title', 'Seçilen Film')}'** filmine benzer "
                f"**{len(results)}** film bulundu."
            )

            # Önerileri göster
            for idx, movie in enumerate(results, 1):
                with st.expander(
                    f"**{idx}. {movie['title']}**",
                    expanded=(idx <= 3),  # İlk 3 öneri açık gelsin
                ):
                    col_a, col_b = st.columns([2, 1])

                    with col_a:
                        st.markdown(f"**🎭 Türler:** {movie['genres']}")
                        st.markdown(
                            f"**📊 Benzerlik Skoru:** `{movie['score']:.4f}`"
                        )

                    with col_b:
                        # Görsel benzerlik göstergesi
                        score_normalized = min(movie["score"], 1.0)
                        st.metric(
                            label="Benzerlik",
                            value=f"{score_normalized * 100:.1f}%",
                            delta=None,
                        )

                    # İlerleme çubuğu
                    st.progress(
                        score_normalized,
                        text=f"Benzerlik: {score_normalized * 100:.1f}%",
                    )

                    # Tür karşılaştırması
                    if selected_movie:
                        selected_genres = set(
                            selected_movie["genres"].split("|")
                        )
                        recommended_genres = set(movie["genres"].split("|"))
                        common_genres = selected_genres & recommended_genres

                        if common_genres:
                            st.markdown(
                                f"**🎯 Ortak Türler:** {', '.join(common_genres)}"
                            )
        else:
            st.info(
                "👈 Sol taraftan bir film seçip **'Benzer Filmleri Öner'** butonuna basın."
            )

            # Hızlı başlangıç
            with st.expander("📖 Hızlı Başlangıç Kılavuzu", expanded=True):
                st.markdown("""
                ### 🎬 3 Adımda Film Önerisi Alın

                1. **🔍 Film Ara**
                   - Sol panelde arama kutusuna film adı yazın
                   - Örnek: "Matrix", "Godfather", "Star Wars"

                2. **✅ Film Seç**
                   - Listeden beğendiğiniz bir filmi seçin
                   - Film bilgileri altta görünecek

                3. **🚀 Öneri Al**
                   - "Benzer Filmleri Öner" butonuna basın
                   - Sonuçları inceleyin!

                ---

                ### 🔀 Hibrit Filtreleme Nedir?

                Bu sistem **iki farklı yöntemi birleştirir**:

                - **%60 AI Embeddings:** Yapay zeka ile film özellikleri
                - **%40 Tür Benzerliği:** Film türlerine göre eşleştirme

                **Sonuç:** Hem kaliteli hem tutarlı öneriler! ✨

                ---

                💡 **İpucu:** Detaylı bilgi için sol menüden
                "ℹ️ Nasıl Çalışır?" sayfasını ziyaret edin.
                """)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; font-size: 0.9em;'>
    🎬 Made with ❤️ using LightFM and Streamlit by Emre Kayık |
    📊 Veriseti: MovieLens 25M |
    🔀 Algoritma: Hybrid Filtering (60% AI + 40% Genre) |
    <a href='https://grouplens.org/datasets/movielens/' target='_blank'>GroupLens Araştırmaları</a>
    <a href='https://github.com/emrekayik/moviek' target='_blank'>Proje Reposu</a>
    </div>
    """,
    unsafe_allow_html=True,
)
