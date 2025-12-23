# core/generate.py
from openai import OpenAI
import os
from typing import Optional
from core.logging_config import get_logger, log_performance

logger = get_logger(__name__)

# Initialize OpenAI client with proper error handling
try:
    client = OpenAI()
    logger.info("OpenAI client initialized successfully", extra={
        'operation': 'openai_client_init',
        'api_key_present': bool(os.getenv('OPENAI_API_KEY'))
    })
except Exception as e:
    logger.error("Failed to initialize OpenAI client", extra={
        'error': str(e),
        'operation': 'openai_client_init_failed'
    }, exc_info=True)
    client = None

@log_performance(logger)
def generate_answer(context: str, question: str, model: str = 'gpt-4') -> str:
    """Generate an answer using OpenAI's chat completion API"""
    
    if not client:
        error_msg = "OpenAI client not initialized. Please check API key."
        logger.error(error_msg, extra={
            'operation': 'answer_generation_failed',
            'error': 'client_not_initialized'
        })
        raise RuntimeError(error_msg)
    
    logger.info(f"Generating answer using model: {model}", extra={
        'model': model,
        'context_length': len(context),
        'question_length': len(question),
        'operation': 'answer_generation_start'
    })
    
    try:
        prompt = f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
        
        logger.debug(f"Generated prompt", extra={
            'prompt_length': len(prompt),
            'context_length': len(context),
            'question': question[:100] + "..." if len(question) > 100 else question,
            'operation': 'prompt_generation'
        })
        
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.7
        )
        
        answer = response.choices[0].message.content.strip()
        
        logger.info(f"Successfully generated answer", extra={
            'model': model,
            'answer_length': len(answer),
            'tokens_used': response.usage.total_tokens if response.usage else 'unknown',
            'prompt_tokens': response.usage.prompt_tokens if response.usage else 'unknown',
            'completion_tokens': response.usage.completion_tokens if response.usage else 'unknown',
            'operation': 'answer_generation_complete'
        })
        
        return answer
        
    except Exception as e:
        logger.error(f"Failed to generate answer", extra={
            'model': model,
            'error': str(e),
            'operation': 'answer_generation_failed'
        }, exc_info=True)
        raise
