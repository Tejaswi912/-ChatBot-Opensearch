## Agribegri Semantic Search Chatbot

A FastAPI application that provides semantic product search over agricultural products using OpenSearch and sentence-transformer embeddings. Users can ask natural-language questions about pesticides, fertilizers, and agricultural products to find the most relevant matches.

## 🎯 Target Users
- **Farmers & Agricultural Professionals**: Looking for specific products based on crop needs or pest problems
- **Agricultural Consultants**: Researching product recommendations for clients
- **Agricultural Students**: Learning about available products and their applications
- **Agricultural Retailers**: Helping customers find appropriate products

## ✨ Key Features
- **Semantic Search**: Find products using natural language instead of exact keywords
- **Agricultural Focus**: Specialized for agricultural products and terminology
- **Real-time Results**: Instant search results with similarity scores
- **Multiple Interfaces**: Web UI and CLI search options
- **Vector-based Matching**: Uses `all-MiniLM-L6-v2` (384-dim) embeddings for intelligent matching

## 🏗️ Repository Structure
- `app.py` — FastAPI service (serves UI and `/chat` endpoint)
- `main1.py` — Data ingestion script (creates index and embeds products)
- `search_vector.py` — CLI helper for terminal-based semantic search
- `templates/index.html` — Web-based chat interface
- `ab_product.json` — Agricultural product database
- `README.md` — This documentation
- `ARCHITECTURE.md` — Technical architecture details

## 📋 Prerequisites
- **Python 3.9+** (recommended: Python 3.11+)
- **OpenSearch** running locally on `https://localhost:9200`
- **Internet access** (required for first-time model download)
- **8GB+ RAM** (recommended for embedding model and OpenSearch)

## 🚀 Quickstart Guide

### Step 1: Start OpenSearch (Docker)
```bash
docker run -p 9200:9200 -p 9600:9600 \
  -e "discovery.type=single-node" \
  -e "plugins.security.disabled=false" \
  -e "OPENSEARCH_INITIAL_ADMIN_PASSWORD=admin" \
  opensearchproject/opensearch:2.11.1
```

### Step 2: Install Dependencies
```bash
pip install fastapi uvicorn opensearch-py sentence-transformers torch urllib3
```

### Step 3: Build the Search Index
```bash
python main1.py
```
*This creates the vector index and embeds all product descriptions (may take a few minutes)*

### Step 4: Start the API Server
```bash
uvicorn app:app --reload
```

### Step 5: Use the Application
- **Web Interface**: Open `http://127.0.0.1:8000/`
- **CLI Interface**: Run `python search_vector.py` in another terminal

## 🔍 Example Queries
Try these agricultural product searches:
- "organic pest control for aphids"
- "fertilizer for tomato plants"
- "herbicide for weed control"
- "fungicide for powdery mildew"
- "insecticide for whiteflies"

## 🔄 How It Works

### Data Ingestion Workflow (`main1.py`)
1. **Index Creation**: Creates OpenSearch index `abpd_products_vector` with k-NN vector field
2. **Data Loading**: Reads agricultural products from `ab_product.json`
3. **Embedding Generation**: Computes 384-dimensional embeddings for each product description
4. **Indexing**: Stores products with their vector embeddings in OpenSearch

### Search Workflow (`app.py`)
1. **Query Processing**: Receives natural language query from user
2. **Embedding**: Converts query to 384-dimensional vector using same model
3. **Vector Search**: Performs k-NN search (k=5) against product vectors
4. **Results**: Returns top matching products with similarity scores

### User Interface (`templates/index.html`)
1. **Input**: User types agricultural product query
2. **API Call**: Sends query to `/chat` endpoint
3. **Display**: Shows matching products with names and descriptions

## 📊 System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Web Interface<br/>templates/index.html]
        CLI[CLI Search<br/>search_vector.py]
    end
    
    subgraph "Backend Layer"
        API[FastAPI Service<br/>app.py]
        MODEL[Sentence Transformer<br/>all-MiniLM-L6-v2]
    end
    
    subgraph "Data Layer"
        INGEST[Data Ingestion<br/>main1.py]
        JSON[Product Data<br/>ab_product.json]
    end
    
    subgraph "Vector Store"
        OS[OpenSearch<br/>abpd_products_vector]
        VECTORS[384-dim Vectors<br/>HNSW Index]
    end
    
    UI --> API
    CLI --> API
    API --> MODEL
    API --> OS
    INGEST --> JSON
    INGEST --> MODEL
    INGEST --> OS
    OS --> VECTORS
    
    style UI fill:#e1f5fe
    style CLI fill:#e1f5fe
    style API fill:#f3e5f5
    style MODEL fill:#f3e5f5
    style INGEST fill:#e8f5e9
    style JSON fill:#e8f5e9
    style OS fill:#fff3e0
    style VECTORS fill:#fff3e0
```

## 🔄 Data Flow Process

```mermaid
graph TD
    START([Start]) --> DOCKER["Start OpenSearch<br/>Docker Container"]
    DOCKER --> RUN["Run main1.py"]
    RUN --> CHECK{"Index Exists?"}
    CHECK -->|Yes| DELETE["Delete Existing Index"]
    CHECK -->|No| CREATE["Create New Index"]
    DELETE --> CREATE
    CREATE --> LOAD["Load ab_product.json"]
    LOAD --> INIT["Initialize Model<br/>all-MiniLM-L6-v2"]
    INIT --> LOOP["For Each Product"]
    LOOP --> VALIDATE{"Description<br/>Exists?"}
    VALIDATE -->|Yes| EMBED["Generate 384-dim<br/>Embedding"]
    VALIDATE -->|No| ZERO["Use Zero Vector<br/>384 zeros"]
    EMBED --> INDEX["Index Product<br/>with Vector"]
    ZERO --> INDEX
    INDEX --> MORE{"More Products?"}
    MORE -->|Yes| LOOP
    MORE -->|No| COMPLETE["Index Complete"]
    COMPLETE --> READY["System Ready"]
    
    style START fill:#4caf50
    style READY fill:#4caf50
    style VALIDATE fill:#ff9800
    style MORE fill:#ff9800
```

## 🔍 Search Query Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as FastAPI
    participant M as Model
    participant O as OpenSearch
    
    U->>F: Enter Query<br/>"organic pest control"
    F->>A: POST /chat<br/>{message: "organic pest control"}
    A->>A: Validate Input
    A->>M: Encode Query<br/>to 384-dim vector
    M-->>A: Return Query Vector
    A->>O: k-NN Search<br/>k=5, L2 distance
    O-->>A: Return Top 5<br/>Similar Products
    A->>A: Format Results<br/>[{name, description, score}]
    A-->>F: JSON Response
    F->>F: Render Product Cards
    F-->>U: Display Results
    
    Note over A,O: Vector similarity search<br/>using HNSW algorithm
```

## ⚙️ Configuration

### Current Development Settings
- **OpenSearch URL**: `https://localhost:9200`
- **Authentication**: `admin` / `admin`
- **SSL Verification**: Disabled (development only)
- **CORS**: Allow all origins (development only)

### Production Considerations
⚠️ **Security Warning**: Current settings are for development only. For production:
- Use environment variables for credentials and URLs
- Enable SSL certificate verification
- Restrict CORS to specific domains
- Implement proper authentication and authorization

## 🛠️ Troubleshooting

### Common Issues

**"Connection refused" errors**
- Ensure OpenSearch is running on `localhost:9200`
- Check if Docker container is running: `docker ps`
- Verify OpenSearch logs for startup errors

**"Index not found" errors**
- Run `python main1.py` to create the index
- Check if `ab_product.json` exists and is readable
- Verify OpenSearch is accessible before running ingestion

**Slow first-time startup**
- Model download can take 5-10 minutes on first run
- Ensure stable internet connection
- Consider downloading model separately for offline use

**Empty or poor search results**
- Check if product descriptions exist in `ab_product.json`
- Verify embedding model loaded correctly
- Try different query phrasings

**Memory issues**
- Ensure 8GB+ RAM available
- Close other memory-intensive applications
- Consider using smaller embedding model for resource-constrained environments

## 📈 Future Enhancements

### Short-term Improvements
- **Product Details**: Display price, quantity, and availability information
- **Search Analytics**: Track popular queries and user behavior
- **Error Handling**: Better error messages and loading states
- **Mobile Support**: Responsive design for mobile devices

### Medium-term Features
- **User Authentication**: Personal search history and saved searches
- **Advanced Filtering**: Filter by price range, category, or availability
- **Product Recommendations**: Suggest related products
- **Multi-language Support**: Support for different languages

### Long-term Vision
- **Integration APIs**: Connect with agricultural databases
- **Machine Learning**: Improve search relevance with user feedback
- **Real-time Updates**: Live product availability and pricing
- **Mobile App**: Native mobile application

## 📄 License
MIT License - See LICENSE file for details

## 🤝 Contributing
Contributions are welcome! Please read our contributing guidelines and submit pull requests for any improvements.

## 📞 Support
For issues and questions:
- Check the troubleshooting section above
- Review the ARCHITECTURE.md for technical details
- Open an issue on GitHub for bugs or feature requests
