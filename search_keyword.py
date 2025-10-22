# search_keyword.py
from opensearchpy import OpenSearch, RequestsHttpConnection
import urllib3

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

def keyword_search(query_text):
    """Performs normal text-based search"""
    search_query = {
        "size": 10,
        "query": {
            "multi_match": {
                "query": query_text,
                "fields": ["abpd_name^3", "abpd_descri"],  # Boost name field
                "fuzziness": "AUTO"
            }
        }
    }

    response = client.search(index=INDEX_NAME, body=search_query)

    results = []
    for hit in response["hits"]["hits"]:
        src = hit["_source"]
        results.append({
            "name": src.get("abpd_name"),
            "description": src.get("abpd_descri"),
            "score": hit["_score"]
        })

    return results
