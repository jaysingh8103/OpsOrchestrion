# Memory Store Design

## Table of Contents
- [Overview](#overview)
- [Architecture](#architecture)
- [Incident Pattern Learning](#incident-pattern-learning)
- [Similarity Matching](#similarity-matching)
- [Data Storage](#data-storage)
- [Performance Optimization](#performance-optimization)

---

## Overview

The **Memory Store** is OpsOrchestrion's learning system that stores historical incident data and uses pattern recognition to improve future incident resolution. It enables the platform to "remember" past incidents and apply proven solutions to similar problems.

### Key Capabilities

- **Pattern Recognition** - Identify similar incidents from history
- **Solution Reuse** - Apply proven remediation strategies
- **Continuous Learning** - Improve accuracy over time
- **Context Awareness** - Consider environment and context
- **Fast Retrieval** - Sub-second similarity search

---

## Architecture

```mermaid
graph TB
    subgraph "Incident Processing"
        A[New Incident] --> B[Extract Features]
        B --> C[Generate Embedding]
    end
    
    subgraph "Similarity Search"
        C --> D[Vector Search]
        D --> E[PostgreSQL pgvector]
        D --> F[Redis Cache]
    end
    
    subgraph "Pattern Matching"
        E --> G[Find Similar Incidents]
        G --> H[Rank by Similarity]
        H --> I[Return Top Matches]
    end
    
    subgraph "Learning"
        J[Execution Result] --> K[Update Success Rate]
        K --> L[Refine Patterns]
        L --> E
    end
    
    I --> M[Agent Analysis]
    M --> J
```

---

## Incident Pattern Learning

### Feature Extraction

```python
def extract_features(incident: Incident) -> dict:
    """Extract relevant features from incident."""
    
    return {
        "event_type": incident.event_type,
        "environment": incident.environment,
        "error_pattern": extract_error_pattern(incident.logs),
        "affected_services": incident.metadata.get("services", []),
        "root_cause_category": categorize_root_cause(incident.root_cause),
        "time_of_day": incident.created_at.hour,
        "day_of_week": incident.created_at.weekday()
    }
```

### Pattern Generation

```python
class IncidentPattern(BaseModel):
    """Incident pattern for memory store."""
    
    pattern_id: str
    event_type: str
    environment: str
    error_signature: str  # Normalized error pattern
    root_cause_template: str
    solution_template: str
    success_count: int = 0
    failure_count: int = 0
    avg_resolution_time: float = 0.0
    last_seen: datetime
    embedding: List[float]  # Vector embedding
```

### Embedding Generation

```python
from openai import OpenAI

def generate_embedding(incident: Incident) -> List[float]:
    """Generate vector embedding for incident."""
    
    client = OpenAI()
    
    # Create text representation
    text = f"""
    Event Type: {incident.event_type}
    Environment: {incident.environment}
    Error: {incident.error_message}
    Logs: {incident.logs[:500]}
    Root Cause: {incident.root_cause}
    """
    
    # Generate embedding using OpenAI
    response = client.embeddings.create(
        model="text-embedding-ada-002",
        input=text
    )
    
    return response.data[0].embedding
```

---

## Similarity Matching

### Vector Similarity Search

```sql
-- PostgreSQL with pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE memory_store (
    memory_id UUID PRIMARY KEY,
    pattern_id VARCHAR(100) UNIQUE,
    event_type VARCHAR(50),
    environment VARCHAR(20),
    error_signature TEXT,
    root_cause_template TEXT,
    solution_template TEXT,
    success_count INTEGER DEFAULT 0,
    failure_count INTEGER DEFAULT 0,
    avg_resolution_time FLOAT,
    embedding vector(1536),  -- OpenAI ada-002 dimension
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Create index for fast similarity search
CREATE INDEX ON memory_store USING ivfflat (embedding vector_cosine_ops);
```

### Finding Similar Incidents

```python
def find_similar_incidents(
    incident: Incident,
    limit: int = 10,
    similarity_threshold: float = 0.75
) -> List[IncidentPattern]:
    """Find similar incidents from memory store."""
    
    # Generate embedding for current incident
    embedding = generate_embedding(incident)
    
    # Vector similarity search
    query = """
    SELECT 
        *,
        1 - (embedding <=> %s::vector) AS similarity
    FROM memory_store
    WHERE 
        event_type = %s
        AND environment = %s
        AND 1 - (embedding <=> %s::vector) > %s
    ORDER BY embedding <=> %s::vector
    LIMIT %s
    """
    
    results = db.execute(
        query,
        (embedding, incident.event_type, incident.environment,
         embedding, similarity_threshold, embedding, limit)
    )
    
    return [IncidentPattern(**row) for row in results]
```

### Similarity Scoring

```python
def calculate_similarity_score(
    incident1: Incident,
    incident2: Incident
) -> float:
    """Calculate similarity between two incidents."""
    
    # Cosine similarity of embeddings (0.0 - 1.0)
    embedding_similarity = cosine_similarity(
        incident1.embedding,
        incident2.embedding
    )
    
    # Exact match bonuses
    exact_match_bonus = 0.0
    
    if incident1.event_type == incident2.event_type:
        exact_match_bonus += 0.05
    
    if incident1.environment == incident2.environment:
        exact_match_bonus += 0.05
    
    if incident1.error_signature == incident2.error_signature:
        exact_match_bonus += 0.10
    
    total_similarity = min(embedding_similarity + exact_match_bonus, 1.0)
    
    return total_similarity
```

---

## Data Storage

### Hybrid Storage Strategy

**PostgreSQL (Persistent Storage)**
- Complete incident history
- Vector embeddings for similarity search
- Success/failure statistics
- Audit trail

**Redis (Cache Layer)**
- Recent incidents (last 24 hours)
- Frequently accessed patterns
- Similarity search results
- Session state

### Data Model

```python
class MemoryStore:
    """Memory store for incident patterns."""
    
    def __init__(self, db: Database, cache: Redis):
        self.db = db
        self.cache = cache
    
    def store_incident(self, incident: Incident, result: ExecutionResult):
        """Store incident and result in memory."""
        
        # Generate pattern
        pattern = self.create_pattern(incident, result)
        
        # Store in PostgreSQL
        self.db.insert_or_update(pattern)
        
        # Cache in Redis
        self.cache.setex(
            f"incident:{incident.event_id}",
            86400,  # 24 hours
            pattern.json()
        )
    
    def retrieve_similar(
        self,
        incident: Incident,
        limit: int = 10
    ) -> List[IncidentPattern]:
        """Retrieve similar incidents."""
        
        # Check cache first
        cache_key = f"similar:{incident.hash()}"
        cached = self.cache.get(cache_key)
        
        if cached:
            return [IncidentPattern.parse_raw(p) for p in cached]
        
        # Query database
        similar = find_similar_incidents(incident, limit)
        
        # Cache results
        self.cache.setex(
            cache_key,
            3600,  # 1 hour
            [p.json() for p in similar]
        )
        
        return similar
```

---

## Performance Optimization

### Indexing Strategy

```sql
-- Indexes for fast queries
CREATE INDEX idx_event_type ON memory_store(event_type);
CREATE INDEX idx_environment ON memory_store(environment);
CREATE INDEX idx_created_at ON memory_store(created_at DESC);
CREATE INDEX idx_success_rate ON memory_store((success_count::float / NULLIF(success_count + failure_count, 0)) DESC);

-- Composite index for common queries
CREATE INDEX idx_type_env ON memory_store(event_type, environment);

-- Vector index for similarity search
CREATE INDEX idx_embedding ON memory_store USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

### Caching Strategy

```python
# Multi-level cache
class CachedMemoryStore:
    def __init__(self):
        self.l1_cache = {}  # In-memory (process-local)
        self.l2_cache = Redis()  # Redis (shared)
        self.l3_store = PostgreSQL()  # Database (persistent)
    
    def get_similar(self, incident: Incident) -> List[IncidentPattern]:
        key = incident.hash()
        
        # L1: Process cache
        if key in self.l1_cache:
            return self.l1_cache[key]
        
        # L2: Redis cache
        cached = self.l2_cache.get(f"similar:{key}")
        if cached:
            self.l1_cache[key] = cached
            return cached
        
        # L3: Database query
        results = self.l3_store.find_similar(incident)
        
        # Populate caches
        self.l2_cache.setex(f"similar:{key}", 3600, results)
        self.l1_cache[key] = results
        
        return results
```

### Data Retention

```python
# Retention policy
RETENTION_POLICY = {
    "hot": 30,    # Last 30 days in Redis + PostgreSQL
    "warm": 90,   # 30-90 days in PostgreSQL only
    "cold": 365,  # 90-365 days in archive storage
    "delete": 730 # Delete after 2 years
}

def cleanup_old_data():
    """Clean up old data based on retention policy."""
    
    now = datetime.utcnow()
    
    # Remove from Redis (hot storage)
    hot_cutoff = now - timedelta(days=RETENTION_POLICY["hot"])
    redis.delete_older_than(hot_cutoff)
    
    # Archive to cold storage
    cold_cutoff = now - timedelta(days=RETENTION_POLICY["cold"])
    archive_to_s3(cold_cutoff)
    
    # Delete very old data
    delete_cutoff = now - timedelta(days=RETENTION_POLICY["delete"])
    db.delete_older_than(delete_cutoff)
```

---

## Usage Examples

### Example 1: Store New Incident

```python
# After successful remediation
memory_store.store_incident(
    incident=incident,
    result=ExecutionResult(
        success=True,
        action_taken="Added requests==2.31.0 to requirements.txt",
        duration_seconds=127.5
    )
)
```

### Example 2: Find Similar Incidents

```python
# Before analyzing new incident
similar_incidents = memory_store.retrieve_similar(
    incident=new_incident,
    limit=5
)

if similar_incidents:
    best_match = similar_incidents[0]
    logger.info(
        "found_similar_incident",
        similarity=best_match.similarity,
        success_rate=best_match.success_rate,
        avg_resolution_time=best_match.avg_resolution_time
    )
    
    # Use historical solution as starting point
    suggested_action = best_match.solution_template
```

### Example 3: Update Success Statistics

```python
# After execution
if execution_result.success:
    memory_store.increment_success(pattern_id)
else:
    memory_store.increment_failure(pattern_id)

memory_store.update_avg_resolution_time(
    pattern_id,
    execution_result.duration_seconds
)
```

---

## Monitoring

### Memory Store Metrics

```python
# Prometheus metrics
memory_store_size = Gauge(
    'memory_store_total_patterns',
    'Total number of incident patterns'
)

memory_store_hit_rate = Gauge(
    'memory_store_cache_hit_rate',
    'Cache hit rate for similarity searches'
)

memory_store_avg_similarity = Histogram(
    'memory_store_similarity_score',
    'Similarity scores for matched incidents'
)
```

---

**Next Steps:**
- [Troubleshooting Guide](troubleshooting.md)
- [Monitoring & Observability](monitoring.md)
- [Tool Development](tools.md)
