from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404, HttpResponse, HttpResponseRedirect


def _frontend_dist():
    """
    Locate the built React app (frontend/dist).

    Tries the common layouts in order:
      * source checkout:  <backend>/../frontend/dist
      * docker dev:       <backend>/frontend/dist  (mounted into the app dir)
    """
    base = Path(settings.BASE_DIR)
    candidates = [
        base.parent / "frontend" / "dist",
        base / "frontend" / "dist",
    ]
    for candidate in candidates:
        if (candidate / "index.html").is_file():
            return candidate.resolve()
    return None


def serve_frontend(request, path=""):
    """
    Serve the built React SPA (frontend/dist) in development so the app
    is reachable at the Django dev server root (http://localhost:8000/).

    API routes are matched by the URLconf before this catch-all, and any
    missed /api/ or /admin/ path is still a real 404 (never the SPA).
    When no frontend build exists, redirect to the API docs instead.
    """
    if request.path.startswith(("/api/", "/admin/")):
        raise Http404()

    dist_root = _frontend_dist()
    if dist_root is None:
        return HttpResponseRedirect("/api/docs/")

    index_path = dist_root / "index.html"
    if path:
        candidate = (dist_root / path.lstrip("/")).resolve()
        if candidate.is_file() and candidate.is_relative_to(dist_root):
            return FileResponse(candidate.open("rb"))

    return HttpResponse(
        index_path.read_text(encoding="utf-8"),
        content_type="text/html",
    )