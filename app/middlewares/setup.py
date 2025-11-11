from app.middlewares.context_headers_middleware import context_headers_middleware
from app.middlewares.cors import add_cors_middleware
from app.middlewares.gzip import add_gzip_middleware
from app.middlewares.https_redirect import add_https_redirect_middleware
from app.middlewares.logging import add_logging_middleware
from app.middlewares.security_headers import add_security_headers_middleware
from app.middlewares.trusted_host import add_trusted_host_middleware


def setup_middlewares(app):
    add_logging_middleware(app)
    add_cors_middleware(app)
    add_gzip_middleware(app)
    add_https_redirect_middleware(app)
    add_security_headers_middleware(app)
    context_headers_middleware(app)
    add_trusted_host_middleware(app)
