import logging 
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.core.config import (
    APP_TITLE, APP_VERSION, APP_DESCRIPTION, ALLOWED_ORIGINS,
    SPACY_MODEL_PRIMARY, SPACY_MODEL_SECONDARY, SENTENCE_TRANSFORMER_MODEL,
)
from backend.api.routes import router

logger = logging.getLogger('ats_resume_scorer')

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting ATS resume Analyzer API...")

    logger.info("Loading Spacy NLP model: {SPACY_MODEL_PRIMARY}")

    import spacy
    try:
        app.state.nlp = spacy.load(SPACY_MODEL_PRIMARY)
        logger.info("Spacy NLP model {SPACY_MODEL_PRIMARY} loaded successfully")


    except OSError:
        logger.warning("Spacy NLP model {SPACY_MODEL_PRIMARY} not found - falling back to {SPACY_MODEL_SECONDARY} instead")
        app.state.nlp = spacy.load(SPACY_MODEL_SECONDARY)
        logger.info("Loaded {SPACY_MODEL_SECONDARY} (fallback)")

    # Loading the sentance transformer
    logger.info("Loading Sentence Transformer: {SENTENCE_TRANSFORMER_MODEL}")

    from sentence_transformers import SentenceTransformer
    app.state.embedder = SentenceTransformer(SENTENCE_TRANSFORMER_MODEL)
    logger.info("Sentence Transformer {SENTENCE_TRANSFORMER_MODEL} loaded successfully")

    yield
    logger.info("All AI models loaded successfully. API is ready to serve requests")

    logger.info("Shutting down Analyzer API...")


app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

            #   Root endpoint

@app.get('/')
async def root():
    return{
        'name':'ATS Resume Analyzer API',
        'version':APP_VERSION,
        'endpoints':{
            'POST/api/v1/analyze-resume': 'Analyze a resume',
            'GET/api/v1/history': 'Get user history',
            'DELETE/api/v1/history/:id': 'Delete user history',
            'GET/api/v1/health': 'Health check',
            'POST/api/v1/generate-pdf': 'Generate PDF report from data',
        },
    }

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        'backend.main:app',
        host='0.0.0.0',
        port=8000,
        reload=True,   #Auto restart only on code changes
           
       )






