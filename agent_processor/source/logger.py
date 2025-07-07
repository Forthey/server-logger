import logging
from functools import lru_cache
from logging import Logger


@lru_cache
def get_logger() -> Logger:
    logger = logging.getLogger("default_logger")

    logger.propagate = False
    logger.setLevel(logging.INFO)

    fh = logging.FileHandler("agent_processor.log")
    fh.setLevel(logging.INFO)

    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)

    formatter = logging.Formatter("%(asctime)s %(levelname)s: %(message)s")
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger


logger = get_logger()
