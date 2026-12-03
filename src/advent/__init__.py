import logging

LOGGER_NAME = "aoc-2026"

logger = logging.getLogger(LOGGER_NAME)
handler = logging.StreamHandler()
handler.setLevel(logging.DEBUG)
logger.addHandler(handler)
logger.setLevel(logging.INFO)
