

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class Settings(BaseSettings):

    DATABASE_URL: str

    DOCUMENT_STORAGE_PATH: str = "storage/documents"

    MAX_UPLOAD_SIZE_MB: int = 25

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )
    CHUNK_SIZE: int = 1000

    CHUNK_OVERLAP: int = 200

    EMBEDDING_MODEL: str = "gemini-embedding-001"

    MAX_PDF_PAGES: int = 500
    VECTOR_STORAGE_PATH: str = "storage/vectors"

    RETRIEVAL_CANDIDATE_K: int = 10

    MAX_CONTEXT_CHUNKS: int = 5

    MAX_L2_DISTANCE: float = 0.70
    MMR_LAMBDA: float = 0.70

    HYBRID_DENSE_K: int = 10

    HYBRID_SPARSE_K: int = 10

    RRF_CONSTANT: int = 60

    DENSE_WEIGHT: float = 0.5

    SPARSE_WEIGHT: float = 0.5
    ENABLE_RERANKER: bool = True

    RERANK_MODEL: str = "cross-encoder/ms-marco-MiniLM-L6-v2"

    RERANK_CANDIDATE_K: int = 20

    RERANK_BATCH_SIZE: int = 8

    MIN_RERANK_SCORE: float = -5.0
    RERANK_MODEL: str = "cross-encoder/ms-marco-MiniLM-L6-v2"

    RERANK_CANDIDATE_K: int = 20

    RERANK_BATCH_SIZE: int = 8

    MIN_RERANK_SCORE: float = -5.0

    MAX_AGENT_STEPS: int = 12

    MAX_AGENT_REVISIONS: int = 2

    MAX_RESEARCH_QUERIES: int = 5

    MAX_AGENT_EVIDENCE: int = 15

    MAX_INITIAL_RESEARCH_QUERIES: int = 3

    MAX_INITIAL_AGENT_EVIDENCE: int = 10

    LLM_MODEL: str = "gemini-3.5-flash"
    MAX_ANALYSIS_ATTEMPTS: int = 2

    MAX_VERIFICATION_ATTEMPTS: int = 2

    MULTI_AGENT_RECURSION_LIMIT: int = 40

    APP_NAME: str = "NexusAI"

    APP_VERSION: str = "1.0.0"

    API_PREFIX: str = "/api/v1"

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    MAX_UPLOAD_SIZE_MB: int = 20

    FRONTEND_URL: str = "http://localhost:5173"
    CHECKPOINT_BACKEND: str = "sqlite"

    STORAGE_BACKEND: str = "local"

    S3_ENDPOINT_URL: str = ""
    S3_REGION: str = ""
    S3_ACCESS_KEY_ID: str = ""
    S3_SECRET_ACCESS_KEY: str = ""

    S3_BUCKET_NAME: str = "nexusai-storage"
settings = Settings()