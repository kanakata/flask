import gzip
import re
from typing import Iterable, Sequence

from flask import Flask, Response, request

class HeadersMiddleware:
  """Registers Flask response hooks for compression, CORS, security headers, and caching."""

  _TAG_GAP_RE = re.compile(r">\s+<")
  _MULTI_SPACE_RE = re.compile(r"\s{2,}")
  _SKIP_HTML_BLOCKS_RE = re.compile(
      r"(<(?:pre|textarea|script)\b[^>]*>.*?</(?:pre|textarea|script)>)",
      re.IGNORECASE | re.DOTALL,
  )

  def __init__(
      self,
      application: Flask,
      allowed_origins: str | Sequence[str] = "*",
      allowed_methods: str = "GET, POST, OPTIONS",
      allowed_headers: str = "Content-Type, Authorization",
      allow_credentials: bool = False,
      expose_headers: str | None = None,
      max_age_seconds: int = 600,
      compress_min_bytes: int = 500,
      compress_level: int = 6,
      minify_html: bool = True,
      minify_css: bool = True,
      static_cache_max_age: int = 86400,
      content_security_policy: str | None = (
          "default-src 'self'; img-src 'self' data:; style-src 'self'"
          " 'unsafe-inline'; script-src 'self' 'unsafe-inline'; object-src"
          " 'none'; frame-ancestors 'none'"
      ),
      compressible_mimetypes: Iterable[str] = (
          "application/json",
          "text/html",
          "text/plain",
          "text/css",
          "application/javascript",
          "text/javascript",
      ),
  ) -> None:
    self.app = application
    self.allowed_origins = allowed_origins
    self.allowed_methods = allowed_methods
    self.allowed_headers = allowed_headers
    self.allow_credentials = allow_credentials
    self.expose_headers = expose_headers
    self.max_age_seconds = max_age_seconds
    self.compress_min_bytes = compress_min_bytes
    self.compress_level = max(1, min(9, compress_level))
    self.minify_html = minify_html
    self.minify_css = minify_css
    self.static_cache_max_age = static_cache_max_age
    self.content_security_policy = content_security_policy
    self.compressible_mimetypes = frozenset(compressible_mimetypes)

    self._register_hooks()

  def _register_hooks(self) -> None:
    self.app.after_request(self._apply_cors_headers)
    self.app.after_request(self._strip_server_headers)
    self.app.after_request(self._apply_security_headers)
    self.app.after_request(self._apply_cache_headers)
    self.app.after_request(self._compress_response)

  def _resolve_cors_origin(self) -> str | None:
    origin = request.headers.get("Origin")
    if isinstance(self.allowed_origins, str):
      if self.allowed_origins == "*":
        # Browsers reject '*' when Access-Control-Allow-Credentials is true
        return origin if (self.allow_credentials and origin) else "*"
      allowed_list = [
          o.strip() for o in self.allowed_origins.split(",") if o.strip()
      ]
    else:
      allowed_list = [o.strip() for o in self.allowed_origins if o.strip()]

    if origin and origin in allowed_list:
      return origin
    return None

  def _append_vary(self, response: Response, header_value: str) -> None:
    existing = response.headers.get("Vary", "")
    parts = [p.strip() for p in existing.split(",") if p.strip()]
    if header_value.lower() not in {p.lower() for p in parts}:
      parts.append(header_value)
      response.headers["Vary"] = ", ".join(parts)

  def _apply_cors_headers(self, response: Response) -> Response:
    resolved_origin = self._resolve_cors_origin()
    if resolved_origin:
      response.headers.setdefault("Access-Control-Allow-Origin", resolved_origin)
      if resolved_origin != "*":
        self._append_vary(response, "Origin")

    response.headers.setdefault("Access-Control-Allow-Methods", self.allowed_methods)
    response.headers.setdefault("Access-Control-Allow-Headers", self.allowed_headers)

    if self.allow_credentials and resolved_origin != "*":
      response.headers.setdefault("Access-Control-Allow-Credentials", "true")

    if self.expose_headers:
      response.headers.setdefault("Access-Control-Expose-Headers", self.expose_headers)

    if request.method == "OPTIONS":
      response.headers.setdefault("Access-Control-Max-Age", str(self.max_age_seconds))

    return response

  def _strip_server_headers(self, response: Response) -> Response:
    # Remove all matching Server headers if Werkzeug/server added more than one
    while "Server" in response.headers:
      response.headers.remove("Server")
    response.headers.pop("X-Powered-By", None)
    return response

  def _apply_security_headers(self, response: Response) -> Response:
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy",
        "camera=(), microphone=(), geolocation=()",
    )
    if self.content_security_policy:
      response.headers.setdefault(
          "Content-Security-Policy", self.content_security_policy
      )
    return response

  def _apply_cache_headers(self, response: Response) -> Response:
    if "Cache-Control" in response.headers:
      return response

    path = request.path or ""
    if path.startswith("/static/") and response.status_code == 200:
      response.headers["Cache-Control"] = (
          f"public, max-age={self.static_cache_max_age}"
      )
    else:
      response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
      response.headers.setdefault("Pragma", "no-cache")
    return response

  def _minify_text_payload(self, body: bytes, mimetype: str) -> bytes:
    if mimetype == "text/html" and self.minify_html:
      text = body.decode("utf-8", errors="ignore")
      protected: list[str] = []

      def _protect(match: re.Match[str]) -> str:
        protected.append(match.group(0))
        return f"__PROTECTED_BLOCK_{len(protected) - 1}__"

      masked = self._SKIP_HTML_BLOCKS_RE.sub(_protect, text)
      collapsed = self._TAG_GAP_RE.sub("><", masked).strip()

      for idx, block in enumerate(protected):
        collapsed = collapsed.replace(f"__PROTECTED_BLOCK_{idx}__", block)

      return collapsed.encode("utf-8")

    if mimetype == "text/css" and self.minify_css:
      css_text = body.decode("utf-8", errors="ignore")
      css_text = re.sub(r"/\*.*?\*/", "", css_text, flags=re.DOTALL)
      css_text = self._MULTI_SPACE_RE.sub(" ", css_text).strip()
      return css_text.encode("utf-8")

    return body

  def _client_accepts_gzip(self) -> bool:
    accept_encoding = request.headers.get("Accept-Encoding", "").lower()
    return "gzip" in accept_encoding

  def _compress_response(self, response: Response) -> Response:
    if (
        response.direct_passthrough
        or "Content-Encoding" in response.headers
        or response.status_code < 200
        or response.status_code in (204, 304)
        or response.mimetype not in self.compressible_mimetypes
    ):
      return response

    body = response.get_data()
    body = self._minify_text_payload(body, response.mimetype or "")

    if len(body) < self.compress_min_bytes or not self._client_accepts_gzip():
      response.set_data(body)
      response.headers["Content-Length"] = str(len(body))
      return response

    compressed = gzip.compress(body, compresslevel=self.compress_level)
    response.set_data(compressed)
    response.headers["Content-Encoding"] = "gzip"
    response.headers["Content-Length"] = str(len(compressed))
    self._append_vary(response, "Accept-Encoding")
    return response