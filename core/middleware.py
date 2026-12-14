from django.http import HttpResponsePermanentRedirect


class CanonicalDomainMiddleware:
    CANONICAL_HOST = "debastiani.dev"
    WWW_HOST = "www.debastiani.dev"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.get_host().split(":", 1)[0].rstrip(".").lower()
        if host == self.WWW_HOST:
            return HttpResponsePermanentRedirect(
                f"https://{self.CANONICAL_HOST}{request.get_full_path()}"
            )
        return self.get_response(request)
