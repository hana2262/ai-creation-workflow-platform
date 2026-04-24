from __future__ import annotations

from typing import Optional

import redis
from flask import Flask


redis_client: Optional[redis.Redis] = None


def initialize_redis(app: Flask) -> None:
    global redis_client

    try:
        redis_client = redis.from_url(app.config["REDIS_URL"], decode_responses=True)
        redis_client.ping()
        app.logger.info("Redis initialized")
    except Exception as error:
        redis_client = None
        app.logger.warning("Redis unavailable, continuing without cache: %s", error)
