import os
import sys
import time

os.system('cls' if os.name == 'nt' else 'clear')
print("=== NEXT-GEN DATA ARCHITECT ===")
print("(System initializing... please wait)") 
start_time = time.time()

class SembunyikanSampah:
    def __enter__(self):
        self._original_stderr = sys.stderr
        self._original_stdout = sys.stdout
        sys.stderr = open(os.devnull, 'w')
        sys.stdout = open(os.devnull, 'w')

    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stderr.close()
        sys.stdout.close()
        sys.stderr = self._original_stderr
        sys.stdout = self._original_stdout

with SembunyikanSampah():
    import json
    import warnings
    import logging
    
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 
    os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    
    from qdrant_client import QdrantClient
    from qdrant_client.http import models
    from sentence_transformers import SentenceTransformer

print("\n[1] INITIALIZATION: Connecting to Qdrant Docker...")
try:
    client = QdrantClient(url="http://localhost:6333", timeout=5)
    client.get_collections()
    print(" -> Connection to Qdrant: SUCCESS")
except:
    print(" -> ERROR: Pastikan Docker Desktop menyala!")
    sys.exit()

print(" -> Loading AI Model (Multilingual)...")
path_offline = "./model_ai_offline"

with SembunyikanSampah():
    if os.path.exists(path_offline):
        encoder = SentenceTransformer(path_offline)
    else:
        encoder = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        encoder.save(path_offline)
print(" -> Model AI Loaded.")

print("\n[2] DATABASE PREPARATION")
collection_name = "perpustakaan_pintar"

try:
    with SembunyikanSampah():
        client.delete_collection(collection_name)
    print(" -> Collection lama dihapus (System Reset).")
except:
    pass

client.create_collection(
    collection_name=collection_name,
    vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE)
)
print(" -> Collection baru berhasil dibuat.")

print("\n[3] DATA MIGRATION: Ingesting Data...")

try:
    with open('dataset_buku.json', 'r', encoding='utf-8') as file:
        data_buku = json.load(file)
    
    texts = [f"{buku['judul']}. {buku.get('deskripsi', '')} Kategori: {buku['kategori']}" 
             for buku in data_buku]
    
    with SembunyikanSampah():
        vectors = encoder.encode(texts, batch_size=32, show_progress_bar=False)
    
    points = [
        models.PointStruct(
            id=i+1, 
            vector=vectors[i].tolist(),
            payload={
                "judul": buku['judul'],
                "kategori": buku['kategori']
            }
        )
        for i, buku in enumerate(data_buku)
    ]
    
    client.upsert(collection_name=collection_name, points=points)
    
    print(f" -> Success: {len(data_buku)} records migrated to Vector DB.")
    durasi_real = time.time() - start_time
    print(f" (System Ready in {durasi_real:.2f} seconds)")

except Exception as e:
    print(f" -> ERROR Data: {e}")
    sys.exit()

print("") 
query_text = "Saya ingin belajar sejarah"
print(f"User Query: '{query_text}'")

with SembunyikanSampah():
    query_vector = encoder.encode(query_text, show_progress_bar=False).tolist()

search_result = client.query_points(
    collection_name=collection_name,
    query=query_vector,
    limit=5
).points

print("[DB OUTPUT RESULTS]")

found = False
for result in search_result:
    if result.score > 0.30:
        print(f"* Judul: {result.payload['judul']}")
        print(f"  Kategori: {result.payload['kategori']} | Score: {result.score:.4f}")
        found = True

if not found:
    print("Tidak ditemukan hasil relevan.")

print("\nTekan Enter untuk keluar...")
input()