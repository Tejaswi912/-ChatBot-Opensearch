from opensearchpy import OpenSearch, RequestsHttpConnection
from sentence_transformers import SentenceTransformer
import urllib3
import json

# Disable warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Connect to OpenSearch
client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=("admin", "admin"),
    use_ssl=True,
    verify_certs=False,
    connection_class=RequestsHttpConnection
)

INDEX_NAME = "abpd_products_vector"

# Load same embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')

# User query
query_text = input("🔎 Enter your search phrase: ")

# Encode to vector
query_vector = model.encode(query_text).tolist()

# Vector search query
vector_query = {
    "size": 5,  # top 5 results
    "query": {
        "knn": {
            "product_vector": {
                "vector": query_vector,
                "k": 5
            }
        }
    }
}

# Perform search
response = client.search(index=INDEX_NAME, body=vector_query)

# Display results
print("\n🧠 Top 5 similar products:")
for hit in response["hits"]["hits"]:
    source = hit["_source"]
    print(f"🔹 {source.get('abpd_name')} (score={hit['_score']:.2f})")
    print(f"   {source.get('abpd_descri')}\n")
