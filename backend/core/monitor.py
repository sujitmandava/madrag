import time
import logging

logging.basicConfig(level=logging.INFO)

def log_metric(name, value):
    logging.info(f"{name}: {value}")

def time_it(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        log_metric('latency', end - start)
        return result
    return wrapper