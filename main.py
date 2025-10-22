import json
from opensearchpy import OpenSearch, RequestsHttpConnection
import urllib3
from sentence_transformers import SentenceTransformer

# ----------------------------
# Disable SSL warnings
# ----------------------------
print("🔧 Disabling SSL warnings...")
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ----------------------------
# OpenSearch client
# ----------------------------
print("🚀 Connecting to OpenSearch...")
client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=("admin", "admin"),
    use_ssl=True,
    verify_certs=False,
    connection_class=RequestsHttpConnection
)
print("✅ OpenSearch client initialized successfully.")

INDEX_NAME = "abpd_products_vector"

# ----------------------------
# Define index mapping with vector
# ----------------------------
INDEX_MAPPING = {
    "settings": {
        "index.knn": True  # Enable k-NN search
    },
    "mappings": {
        "properties": {
            "abpd_id": {"type": "integer"},
            "abpd_name": {"type": "text"},
            "abpd_descri": {"type": "text"},
            "abpd_qty": {"type": "integer"},
            "abpd_price": {"type": "float"},
            "product_vector": {
                "type": "knn_vector",
                "dimension": 384,
                "method": {
                    "name": "hnsw",
                    "space_type": "l2",
                    "engine": "nmslib"
                }
            }
        }
    }
}

# ----------------------------
# Delete existing index (if any)
# ----------------------------
print("🧩 Checking if index exists...")
if client.indices.exists(INDEX_NAME):
    client.indices.delete(index=INDEX_NAME)
    print(f"🗑️ Deleted existing index: {INDEX_NAME}")
else:
    print(f"ℹ️ No existing index found. Creating new one...")

# ----------------------------
# Create new index
# ----------------------------
client.indices.create(index=INDEX_NAME, body=INDEX_MAPPING)
print(f"✅ Created fresh index: {INDEX_NAME}")

# ----------------------------
# Load JSON products
# ----------------------------
print("📂 Loading product data from ab_product.json...")
with open("ab_product.json", encoding="utf-8") as f:
    products = json.load(f)
print(f"📦 Loaded {len(products)} products from JSON file.")

# ----------------------------
# Initialize embedding model
# ----------------------------
print("🤖 Loading sentence-transformer model...")
model = SentenceTransformer('all-MiniLM-L6-v2')  # 384-dim vectors
print("✅ Model loaded successfully.")

# ----------------------------
# Index products with vectors
# ----------------------------
print("📤 Starting product indexing process...")
indexed_count = 0

for i, product in enumerate(products, start=1):
    print(f"🔹 Processing product {i}/{len(products)} (ID: {product.get('abpd_id')})...")

    # Fix invalid dates
    if product.get("abpd_approved_date") == "0000-00-00":
        product["abpd_approved_date"] = None

    # Generate embedding for product description
    if product.get("abpd_descri"):
        product_vector = model.encode(product["abpd_descri"]).tolist()
    else:
        product_vector = [0.0] * 384  # fallback if description is empty

    product["product_vector"] = product_vector

    # Index into OpenSearch
    client.index(
        index=INDEX_NAME,
        id=product["abpd_id"],
        body=product
    )

    indexed_count += 1
    print(f"✅ Indexed product {i} successfully.")

print(f"\n🎉 Done! Indexed {indexed_count} products with vectors successfully.")
