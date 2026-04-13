from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer
import json
import time
import sys

print("=== NEXT-GEN DATA ARCHITECT SIMULATION ===")
start_time = time.time()

# 1. KONEKSI KE DOCKER
print("\n[1] INITIALIZATION: Connecting to Qdrant Docker...")
try:
    client = QdrantClient(url="http://localhost:6333", timeout=10)
    client.get_collections() # Cek koneksi
    print("    -> Connection to Qdrant: SUCCESS")
except Exception as e:
    print(f"    -> ERROR: Pastikan Docker Desktop menyala! {e}")
    sys.exit()

# 2. LOAD MODEL AI
print("    -> Loading AI Model (Multilingual)...")
encoder = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

collection_name = "perpustakaan_pintar"

# 3. RESET DATABASE
print("\n[2] DATABASE PREPARATION")
try:
    client.delete_collection(collection_name)
    print("    -> Collection lama dihapus (System Reset).")
except:
    pass

# Buat Collection Baru
client.create_collection(
    collection_name=collection_name,
    vectors_config=models.VectorParams(
        size=384, 
        distance=models.Distance.COSINE
    )
)
print("    -> Collection baru berhasil dibuat.")

# 4. MIGRASI DATA
print("\n[3] DATA MIGRATION: Ingesting Data...")
try:
    with open('dataset_buku.json', 'r') as file:
        data_buku = json.load(file)
    
    points = []
    for i, buku in enumerate(data_buku):
        text = f"{buku['judul']}. {buku['deskripsi']} Kategori: {buku['kategori']}"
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

# 5. PENCARIAN (SEARCH TRANSACTION)
print("\n[4] SEARCH TRANSACTION TEST")
print("--------------------------------------------------")

query_text = "Saya ingin belajar memasak"
print(f"User Query: '{query_text}'\n")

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
    
    # Filter hasil dengan score di atas threshold 0.40
    if score > 0.30:
        print(f"* Judul: {judul}")
        print(f"  Kategori: {kategori} | Score: {score:.4f}")
        print("--------------------------------------------------")
        found_relevant = True

if not found_relevant:
    print("Maaf, tidak ditemukan buku yang relevan.")

input("\nTekan Enter untuk keluar...")