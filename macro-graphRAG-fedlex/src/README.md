
http://localhost:7474
MATCH (n) DETACH DELETE n;

uvicorn src.backend.main:app --reload --port 8000