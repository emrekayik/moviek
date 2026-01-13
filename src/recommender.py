import numpy as np
import pandas as pd
from lightfm import LightFM
from scipy.sparse import coo_matrix
from sklearn.metrics.pairwise import cosine_similarity


class MovieRecommender:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.model = None
        self.user_id_map = {}  # Gerçek UserID -> Model UserID (0,1,2...)
        self.item_id_map = {}  # Gerçek MovieID -> Model MovieID (0,1,2...)
        self.item_id_map_reverse = {}  # Model ID -> Gerçek ID
        self.movies_df = None
        self.interactions = None
        self.item_embeddings = None  # Film embeddings (LightFM'den)

    def load_and_filter_data(self, min_reviews=50, limit=1000000):
        """
        ratings.csv dosyasını okur ve filtreler.
        limit: RAM şişmemesi için şimdilik sadece ilk 1 Milyon satırı okuyacağız.
        min_reviews: Çok az oylanmış filmleri çıkaracağız.
        """
        print("Veri okunuyor...")

        # 1. Filmleri Oku
        self.movies_df = pd.read_csv(f"{self.data_dir}/movies.csv")
        self.movies_df.set_index("movieId", inplace=True)

        # 2. Oyları Oku (RAM Tasarrufu için nrows kullanıyoruz)
        # ML-25M çok büyük, başlangıçta sadece ilk 1 Milyon satırı alalım.
        ratings = pd.read_csv(f"{self.data_dir}/ratings.csv", nrows=limit)

        # 3. Sadece 4.0 ve üzeri puanları "beğeni" olarak kabul edelim (Implicit Feedback)
        ratings = ratings[ratings["rating"] >= 4.0]

        # 4. ID Mapping (LightFM 0'dan başlayan sıralı ID ister)
        # Benzersiz kullanıcı ve filmleri bul
        unique_users = ratings["userId"].unique()
        unique_movies = ratings["movieId"].unique()

        # Sözlükleri oluştur: {GerçekID: 0, GerçekID2: 1, ...}
        self.user_id_map = {u: i for i, u in enumerate(unique_users)}
        self.item_id_map = {m: i for i, m in enumerate(unique_movies)}
        self.item_id_map_reverse = {i: m for m, i in self.item_id_map.items()}

        # DataFrame'deki ID'leri 0-N arasına çevir
        ratings["user_id_internal"] = ratings["userId"].map(self.user_id_map)
        ratings["item_id_internal"] = ratings["movieId"].map(self.item_id_map)

        # 5. Etkileşim Matrisi Oluştur (COO Matrix)
        # Bu matris LightFM'in anlayacağı dildir.
        self.interactions = coo_matrix(
            (
                np.ones(len(ratings)),  # Her etkileşim 1 kabul edilir
                (ratings["user_id_internal"], ratings["item_id_internal"]),
            ),
            shape=(len(unique_users), len(unique_movies)),
        )

        print(f"Matris Hazır! Boyut: {self.interactions.shape}")
        return self.interactions

    def train_model(self, epochs=10, no_components=30):
        """Modeli eğitir."""
        if self.interactions is None:
            raise ValueError("Önce veriyi yüklemelisiniz!")

        print("Model eğitiliyor...")
        # WARP loss: Sıralama başarısını (ranking) optimize eder, öneri sistemleri için en iyisidir.
        self.model = LightFM(loss="warp", no_components=no_components)
        self.model.fit(self.interactions, epochs=epochs, num_threads=2)

        # Item embeddings'leri çıkar (film bazlı öneriler için)
        self.item_embeddings = self.model.item_embeddings
        print("Eğitim tamamlandı!")

    def recommend(self, user_id, n_items=5):
        """
        user_id: Veri setindeki gerçek User ID (örneğin 1)
        """
        # Kullanıcı bizde kayıtlı mı?
        if user_id not in self.user_id_map:
            return None, "Bu kullanıcı eğitim setinde yok."

        # İç ID'yi bul
        internal_user_id = self.user_id_map[user_id]

        # Tüm filmler için skor üret
        n_users, n_items_model = self.interactions.shape
        scores = self.model.predict(internal_user_id, np.arange(n_items_model))

        # En yüksek skorlu filmleri bul (numpy argsort)
        top_items_indices = np.argsort(-scores)[:n_items]

        # İç ID'leri gerçek Film İsimlerine çevir
        recommended_movies = []
        for item_idx in top_items_indices:
            real_movie_id = self.item_id_map_reverse[item_idx]
            try:
                title = self.movies_df.loc[real_movie_id, "title"]
                genre = self.movies_df.loc[real_movie_id, "genres"]
                recommended_movies.append(
                    {"title": title, "genres": genre, "score": scores[item_idx]}
                )
            except KeyError:
                continue  # Bazı filmler movies.csv'de olmayabilir (nadir)

        return recommended_movies, None

    def get_movie_list(self):
        """Tüm filmlerin listesini döndürür."""
        if self.movies_df is None:
            return []

        # Sadece eğitim setinde olan filmleri döndür
        available_movie_ids = set(self.item_id_map.keys())
        movies = []

        for movie_id in available_movie_ids:
            try:
                title = self.movies_df.loc[movie_id, "title"]
                genres = self.movies_df.loc[movie_id, "genres"]
                movies.append(
                    {"id": movie_id, "title": title, "genres": genres}
                )
            except KeyError:
                continue

        # Başlığa göre sırala
        movies.sort(key=lambda x: x["title"])
        return movies

    def recommend_similar_movies(self, movie_id, n_items=10, method="hybrid"):
        """
        Bir filme benzer filmleri önerir.

        movie_id: Film ID'si
        n_items: Kaç film önerilecek
        method: "embedding", "genre", veya "hybrid"
        """
        # Film bizde kayıtlı mı?
        if movie_id not in self.item_id_map:
            return None, "Bu film eğitim setinde yok."

        if method == "embedding":
            return self._recommend_by_embedding(movie_id, n_items)
        elif method == "genre":
            return self._recommend_by_genre(movie_id, n_items)
        else:  # hybrid
            return self._recommend_hybrid(movie_id, n_items)

    def _recommend_by_embedding(self, movie_id, n_items):
        """LightFM embedding'lerini kullanarak benzer filmleri bulur."""
        if self.item_embeddings is None:
            return None, "Model henüz eğitilmedi!"

        # İç ID'yi bul
        internal_movie_id = self.item_id_map[movie_id]

        # Seçilen filmin embedding'i
        target_embedding = self.item_embeddings[internal_movie_id].reshape(
            1, -1
        )

        # Tüm film embeddings'leri ile cosine similarity hesapla
        similarities = cosine_similarity(
            target_embedding, self.item_embeddings
        )[0]

        # Kendisi hariç en benzer filmleri bul
        similar_indices = np.argsort(-similarities)[1 : n_items + 1]

        # Sonuçları hazırla
        recommended_movies = []
        for item_idx in similar_indices:
            real_movie_id = self.item_id_map_reverse[item_idx]
            try:
                title = self.movies_df.loc[real_movie_id, "title"]
                genres = self.movies_df.loc[real_movie_id, "genres"]
                recommended_movies.append(
                    {
                        "title": title,
                        "genres": genres,
                        "score": float(similarities[item_idx]),
                        "method": "Embedding Benzerliği",
                    }
                )
            except KeyError:
                continue

        return recommended_movies, None

    def _recommend_by_genre(self, movie_id, n_items):
        """Tür (genre) benzerliğine göre film önerir."""
        try:
            target_genres = set(
                self.movies_df.loc[movie_id, "genres"].split("|")
            )
        except KeyError:
            return None, "Film bilgisi bulunamadı."

        # Tüm filmleri tara ve tür benzerliği hesapla
        movie_scores = []
        for mid in self.item_id_map.keys():
            if mid == movie_id:
                continue  # Kendisini atla

            try:
                genres = set(self.movies_df.loc[mid, "genres"].split("|"))
                # Jaccard benzerliği: kesişim / birleşim
                intersection = len(target_genres & genres)
                union = len(target_genres | genres)
                similarity = intersection / union if union > 0 else 0

                if similarity > 0:
                    movie_scores.append((mid, similarity))
            except KeyError:
                continue

        # En yüksek skorlu filmleri sırala
        movie_scores.sort(key=lambda x: x[1], reverse=True)
        top_movies = movie_scores[:n_items]

        # Sonuçları hazırla
        recommended_movies = []
        for mid, score in top_movies:
            try:
                title = self.movies_df.loc[mid, "title"]
                genres = self.movies_df.loc[mid, "genres"]
                recommended_movies.append(
                    {
                        "title": title,
                        "genres": genres,
                        "score": float(score),
                        "method": "Tür Benzerliği",
                    }
                )
            except KeyError:
                continue

        return recommended_movies, None

    def _recommend_hybrid(self, movie_id, n_items):
        """Embedding ve tür benzerliğini birleştirerek öneri yapar."""
        if self.item_embeddings is None:
            # Model eğitilmemişse sadece genre-based kullan
            return self._recommend_by_genre(movie_id, n_items)

        # Her iki yöntemi de uygula
        embedding_recs, _ = self._recommend_by_embedding(movie_id, n_items * 2)
        genre_recs, _ = self._recommend_by_genre(movie_id, n_items * 2)

        if not embedding_recs or not genre_recs:
            return embedding_recs or genre_recs, None

        # Skorları normalize et ve birleştir
        movie_scores = {}

        # Embedding skorları
        for rec in embedding_recs:
            title = rec["title"]
            movie_scores[title] = {
                "title": title,
                "genres": rec["genres"],
                "embedding_score": rec["score"],
                "genre_score": 0,
            }

        # Genre skorları
        for rec in genre_recs:
            title = rec["title"]
            if title in movie_scores:
                movie_scores[title]["genre_score"] = rec["score"]
            else:
                movie_scores[title] = {
                    "title": title,
                    "genres": rec["genres"],
                    "embedding_score": 0,
                    "genre_score": rec["score"],
                }

        # Hybrid skor hesapla (ağırlıklı ortalama)
        for movie in movie_scores.values():
            movie["score"] = (
                0.6 * movie["embedding_score"] + 0.4 * movie["genre_score"]
            )
            movie["method"] = "Hibrit (Embedding + Tür)"

        # Skorlara göre sırala
        sorted_movies = sorted(
            movie_scores.values(), key=lambda x: x["score"], reverse=True
        )

        # İlk n_items'i al
        recommended_movies = sorted_movies[:n_items]

        return recommended_movies, None
