import os
from typing import List
from core.logging_config import get_logger, log_performance

logger = get_logger(__name__)

@log_performance(logger)
def load_documents(data_path: str) -> List[str]:
    """Load documents from the specified data path"""
    
    logger.info(f"Loading documents from: {data_path}", extra={
        'data_path': data_path,
        'operation': 'document_loading_start'
    })
    
    if not os.path.exists(data_path):
        error_msg = f"Data path does not exist: {data_path}"
        logger.error(error_msg, extra={
            'data_path': data_path,
            'operation': 'document_loading_failed'
        })
        raise FileNotFoundError(error_msg)
    
    docs = []
    txt_files = []
    other_files = []
    
    try:
        for file in os.listdir(data_path):
            file_path = os.path.join(data_path, file)
            
            if os.path.isfile(file_path):
                if file.endswith('.txt'):
                    txt_files.append(file)
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        docs.append(content)
                        
                        logger.debug(f"Loaded document: {file}", extra={
                            'filename': file,
                            'content_length': len(content),
                            'operation': 'document_loaded'
                        })
                else:
                    other_files.append(file)
        
        logger.info(f"Successfully loaded documents", extra={
            'data_path': data_path,
            'total_documents': len(docs),
            'txt_files_count': len(txt_files),
            'other_files_count': len(other_files),
            'total_content_length': sum(len(doc) for doc in docs),
            'operation': 'document_loading_complete'
        })
        
        if other_files:
            logger.warning(f"Found non-txt files in data path", extra={
                'other_files': other_files,
                'operation': 'non_txt_files_found'
            })
        
        return docs
        
    except Exception as e:
        logger.error(f"Failed to load documents from: {data_path}", extra={
            'data_path': data_path,
            'error': str(e),
            'operation': 'document_loading_failed'
        }, exc_info=True)
        raise