from sentence_transformers import SentenceTransformer
import os

# Nama folder untuk menyimpan model offline
FOLDER_MODEL = "./model_ai_offline"

print("--- PERSIAPAN DEMO ---")
print("Sedang mendownload model AI ke laptop...")
print("(Proses ini butuh internet, tunggu sebentar...)")

# Download model
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

# Simpan ke folder lokal
model.save_pretrained(FOLDER_MODEL)

print(f"\n[SUKSES] Model tersimpan di folder '{FOLDER_MODEL}'")