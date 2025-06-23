from starlette.middleware.gzip import GZipMiddleware


def add_gzip_middleware(app):
    # Add GZip compression for responses larger than 500 bytes
    app.add_middleware(GZipMiddleware, minimum_size=500)
