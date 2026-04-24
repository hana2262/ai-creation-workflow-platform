import logging

from flask import Flask


def configure_logging(app: Flask) -> None:
    logging.basicConfig(
        level=logging.INFO if not app.config["DEBUG"] else logging.DEBUG,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
