from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from opensearchpy import OpenSearch, RequestsHttpConnection
from sentence_transformers import SentenceTransformer
import urllib3
from search_keyword import keyword_search   # 🆕 added import


# -----------------------------
# Disable SSL warnings
# -----------------------------
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# -----------------------------
# OpenSearch client
# -----------------------------
client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=("admin", "admin"),
    use_ssl=True,
    verify_certs=False,
    connection_class=RequestsHttpConnection
)

INDEX_NAME = "abpd_products_vector"

# -----------------------------
# Load embedding model
# -----------------------------
model = SentenceTransformer('all-MiniLM-L6-v2')

# -----------------------------
# FastAPI app
# -----------------------------
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Serve frontend HTML
# -----------------------------
@app.get("/", response_class=HTMLResponse)
async def home():
    return FileResponse("templates/index.html")

# -----------------------------
# Chatbot query endpoint
# -----------------------------
@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    query_text = data.get("message", "")
    if not query_text:
        return JSONResponse({"error": "Message cannot be empty"}, status_code=400)

    # Encode query to vector
    query_vector = model.encode(query_text).tolist()

    # Vector search query
    vector_query = {
        "size": 5,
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

    # Format results
    messages = []
    for hit in response["hits"]["hits"]:
        source = hit["_source"]
        messages.append({
            "name": source.get("abpd_name"),
            "description": source.get("abpd_descri"),
            "score": hit["_score"]
        })

    return {"messages": messages}

@app.get("/search")
async def search_products(q: str = Query(..., description="Product search term")):
    results = keyword_search(q)
    return {"products": results}