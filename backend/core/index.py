import faiss
import numpy as np
from typing import Tuple
from core.logging_config import get_logger, log_performance

logger = get_logger(__name__)

@log_performance(logger)
def create_index(embeddings: np.ndarray):
    """Create a FAISS index from embeddings"""
    
    logger.info(f"Creating FAISS index", extra={
        'embedding_count': embeddings.shape[0],
        'embedding_dimension': embeddings.shape[1],
        'index_type': 'IndexFlatL2',
        'operation': 'index_creation_start'
    })
    
    try:
        dim = embeddings.shape[1]
        index = faiss.IndexFlatL2(dim)
        index.add(embeddings)
        
        logger.info(f"Successfully created FAISS index", extra={
            'embedding_count': embeddings.shape[0],
            'embedding_dimension': dim,
            'index_size': index.ntotal,
            'operation': 'index_creation_complete'
        })
        
        return index
        
    except Exception as e:
        logger.error(f"Failed to create FAISS index", extra={
            'embedding_shape': embeddings.shape if hasattr(embeddings, 'shape') else 'unknown',
            'error': str(e),
            'operation': 'index_creation_failed'
        }, exc_info=True)
        raise

@log_performance(logger)
def retrieve(query_vec: np.ndarray, index: faiss.Index, k: int = 3) -> Tuple[np.ndarray, np.ndarray]:
    """Retrieve similar embeddings from the index"""
    
    logger.info(f"Retrieving {k} similar embeddings", extra={
        'query_count': query_vec.shape[0],
        'query_dimension': query_vec.shape[1],
        'k': k,
        'index_size': index.ntotal,
        'operation': 'retrieval_start'
    })
    
    try:
        distances, indices = index.search(query_vec, k)
        
        logger.info(f"Successfully retrieved embeddings", extra={
            'query_count': query_vec.shape[0],
            'k': k,
            'results_shape': indices.shape,
            'min_distance': float(np.min(distances)) if distances.size > 0 else 'N/A',
            'max_distance': float(np.max(distances)) if distances.size > 0 else 'N/A',
            'avg_distance': float(np.mean(distances)) if distances.size > 0 else 'N/A',
            'operation': 'retrieval_complete'
        })
        
        return indices, distances
        
    except Exception as e:
        logger.error(f"Failed to retrieve embeddings", extra={
            'query_shape': query_vec.shape if hasattr(query_vec, 'shape') else 'unknown',
            'k': k,
            'index_size': index.ntotal,
            'error': str(e),
            'operation': 'retrieval_failed'
        }, exc_info=True)
        raise
