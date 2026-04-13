import os
import sys
import time

os.system('cls' if os.name == 'nt' else 'clear')
print("=== NEXT-GEN DATA ARCHITECT SIMULATION ===")
print("(System initializing... please wait)")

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
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 
    os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    
    from qdrant_client import QdrantClient
    from qdrant_client.http import models
    from sentence_transformers import SentenceTransformer

start_time = time.time()

print("\n[1] INITIALIZATION: Connecting to Qdrant Docker...")
try:
    client = QdrantClient(url="http://localhost:6333", timeout=10)
    client.get_collections()
    print("    -> Connection to Qdrant: SUCCESS")
except Exception as e:
    print(f"    -> ERROR: Pastikan Docker Desktop menyala! {e}")
    sys.exit()

print("    -> Loading AI Model (Multilingual)...")
with SembunyikanSampah():
    encoder = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

collection_name = "perpustakaan_pintar"

print("\n[2] DATABASE PREPARATION")
try:
    with SembunyikanSampah():
        client.delete_collection(collection_name)
    print("    -> Collection lama dihapus (System Reset).")
except:
    pass

client.create_collection(
    collection_name=collection_name,
    vectors_config=models.VectorParams(
        size=384, 
        distance=models.Distance.COSINE
    )
)
print("    -> Collection baru berhasil dibuat.")

print("\n[3] DATA MIGRATION: Ingesting Data...")
try:
    with open('dataset_buku.json', 'r') as file:
        data_buku = json.load(file)
    
    points = []
    for i, buku in enumerate(data_buku):
        text = f"{buku['judul']}. {buku['deskripsi']} Kategori: {buku['kategori']}"
        
        with SembunyikanSampah():
            vector = encoder.encode(text).tolist()
        
        points.append(models.PointStruct(
            id=i+1, 
            vector=vector,
            payload={
                "judul": buku['judul'],
                "kategori": buku['kategori']
            }
        ))
    
    client.upsert(collection_name=collection_name, points=points)
    print(f"    -> Success: {len(data_buku)} records migrated to Vector DB.")

except Exception as e:
    print(f"    -> ERROR Migrasi: {e}")
    sys.exit()

print(f"\n    (System Ready in {time.time() - start_time:.2f} seconds)")

print("\n[4] SEARCH TRANSACTION TEST")
print("--------------------------------------------------")

query_text = "Saya ingin belajar memasak"
print(f"User Query: '{query_text}'\n")

with SembunyikanSampah():
    query_vector = encoder.encode(query_text).tolist()

search_result = client.query_points(
    collection_name=collection_name,
    query=query_vector,
    limit=5
).points

print("[DB OUTPUT RESULTS]")
found_relevant = False

for result in search_result:
    judul = result.payload['judul']
    kategori = result.payload['kategori']
    score = result.score
    
    if score > 0.30:
        print(f"* Judul: {judul}")
        print(f"  Kategori: {kategori} | Score: {score:.4f}")
        print("--------------------------------------------------")
        found_relevant = True

if not found_relevant:
    print("Maaf, tidak ditemukan buku yang relevan.")

input("\nTekan Enter untuk keluar...")