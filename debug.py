import os
import sys
import time

os.system('cls' if os.name == 'nt' else 'clear')
print("=== NEXT-GEN DATA ARCHITECT SIMULATION ===")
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

t1 = time.time()
with SembunyikanSampah():
    import json
    import warnings
    import logging
    
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 
    os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ['TRANSFORMERS_NO_ADVISORY_WARNINGS'] = '1'
    
    from qdrant_client import QdrantClient
    from qdrant_client.http import models
    from sentence_transformers import SentenceTransformer
print(f"DEBUG: Import libraries = {time.time()-t1:.2f}s")

print("\n[1] INITIALIZATION: Connecting to Qdrant Docker...")
t2 = time.time()
try:
    client = QdrantClient(url="http://localhost:6333", timeout=5)
    client.get_collections()
    print(f" -> Connection to Qdrant: SUCCESS ({time.time()-t2:.2f}s)")
except:
    print(" -> ERROR: Pastikan Docker Desktop menyala!")
    sys.exit()

print(" -> Loading AI Model (Lightweight)...")
t3 = time.time()
path_offline = "./model_ai_offline"

with SembunyikanSampah():
    if os.path.exists(path_offline):
        encoder = SentenceTransformer(path_offline)
    else:
        encoder = SentenceTransformer('all-MiniLM-L6-v2')
        encoder.save(path_offline)

print(f" -> Model AI Loaded. ({time.time()-t3:.2f}s)")

print("\n[2] DATABASE PREPARATION")
t4 = time.time()
collection_name = "perpustakaan_pintar"

try:
    with SembunyikanSampah():
        client.delete_collection(collection_name)
    print(f" -> Collection lama dihapus (System Reset). ({time.time()-t4:.2f}s)")
except:
    pass

t5 = time.time()
client.create_collection(
    collection_name=collection_name,
    vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE)
)
print(f" -> Collection baru berhasil dibuat. ({time.time()-t5:.2f}s)")

print("\n[3] DATA MIGRATION: Ingesting Data...")
t6 = time.time()

try:
    with open('dataset_buku.json', 'r', encoding='utf-8') as file:
        data_buku = json.load(file)
    print(f"DEBUG: Load JSON = {time.time()-t6:.2f}s")
    
    t7 = time.time()
    texts = [f"{buku['judul']}. {buku.get('deskripsi', '')} Kategori: {buku['kategori']}" 
             for buku in data_buku]
    print(f"DEBUG: Prepare texts = {time.time()-t7:.2f}s")
    
    t8 = time.time()
    with SembunyikanSampah():
        vectors = encoder.encode(texts, batch_size=32, show_progress_bar=False)
    print(f"DEBUG: Encoding vectors = {time.time()-t8:.2f}s")
    
    t9 = time.time()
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
    print(f"DEBUG: Create points = {time.time()-t9:.2f}s")
    
    t10 = time.time()
    client.upsert(collection_name=collection_name, points=points)
    print(f"DEBUG: Upsert to DB = {time.time()-t10:.2f}s")
    
    print(f" -> Success: {len(data_buku)} records migrated to Vector DB.")
    durasi_real = time.time() - start_time
    print(f" (System Ready in {durasi_real:.2f} seconds)")

except Exception as e:
    print(f" -> ERROR Data: {e}")
    sys.exit()

print("") 
query_text = "Saya ingin belajar coding"
print(f"User Query: '{query_text}'")

t11 = time.time()
with SembunyikanSampah():
    query_vector = encoder.encode(query_text, show_progress_bar=False).tolist()
print(f"DEBUG: Query encoding = {time.time()-t11:.2f}s")

t12 = time.time()
search_result = client.query_points(
    collection_name=collection_name,
    query=query_vector,
    limit=5
).points
print(f"DEBUG: Search query = {time.time()-t12:.2f}s")

print("[DB OUTPUT RESULTS]")

found = False
for result in search_result:
    if result.score > 0.40:
        print(f"* Judul: {result.payload['judul']}")
        print(f"  Kategori: {result.payload['kategori']} | Score: {result.score:.4f}")
        found = True

if not found:
    print("Tidak ditemukan hasil relevan.")

print("\nTekan Enter untuk keluar...")
input()