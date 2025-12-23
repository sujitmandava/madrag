from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union
from core.logging_config import get_logger, log_performance

logger = get_logger(__name__)

@log_performance(logger)
def get_embedder(model_name: str = 'all-MiniLM-L6-v2'):
    """Initialize and return a sentence transformer model"""
    logger.info(f"Initializing embedding model: {model_name}", extra={
        'model_name': model_name,
        'operation': 'model_initialization'
    })
    
    try:
        model = SentenceTransformer(model_name)
        logger.info(f"Successfully loaded embedding model: {model_name}", extra={
            'model_name': model_name,
            'model_type': 'SentenceTransformer',
            'operation': 'model_loaded'
        })
        return model
    except Exception as e:
        logger.error(f"Failed to load embedding model: {model_name}", extra={
            'model_name': model_name,
            'error': str(e),
            'operation': 'model_load_failed'
        }, exc_info=True)
        raise

@log_performance(logger)
def generate_embeddings(model: SentenceTransformer, texts: Union[str, List[str]]):
    """Generate embeddings for given texts"""
    if isinstance(texts, str):
        texts = [texts]
    
    logger.info(f"Generating embeddings for {len(texts)} texts", extra={
        'text_count': len(texts),
        'model_name': model.get_sentence_embedding_dimension() if hasattr(model, 'get_sentence_embedding_dimension') else 'unknown',
        'operation': 'embedding_generation'
    })
    
    try:
        embeddings = model.encode(texts, show_progress_bar=True)
        
        logger.info(f"Successfully generated embeddings", extra={
            'text_count': len(texts),
            'embedding_shape': embeddings.shape if hasattr(embeddings, 'shape') else 'unknown',
            'embedding_dimension': embeddings.shape[1] if hasattr(embeddings, 'shape') and len(embeddings.shape) > 1 else 'unknown',
            'operation': 'embedding_generation_complete'
        })
        
        return embeddings
    except Exception as e:
        logger.error(f"Failed to generate embeddings", extra={
            'text_count': len(texts),
            'error': str(e),
            'operation': 'embedding_generation_failed'
        }, exc_info=True)
        raise
