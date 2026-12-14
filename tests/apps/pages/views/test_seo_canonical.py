import pytest
from django.urls import reverse
from model_bakery import baker

from apps.portfolio.models import Project


@pytest.mark.django_db
class TestCanonicalSeo:
    """Test www-to-apex 301 redirect and canonical URL tags."""

    @pytest.fixture(autouse=True)
    def configure_seo_settings(self, settings):
        settings.ALLOWED_HOSTS = [
            "debastiani.dev",
            "www.debastiani.dev",
            "testserver",
        ]
        settings.SECURE_SSL_REDIRECT = False

    def test_www_host_redirects_permanently_to_apex(self, client):
        response = client.get(
            "/portfolio/?ref=peerlist",
            HTTP_HOST="www.debastiani.dev",
        )
        assert response.status_code == 301
        assert response["Location"] == "https://debastiani.dev/portfolio/?ref=peerlist"

    def test_home_canonical_strips_query_parameters(self, client):
        response = client.get(
            f"{reverse('pages:home')}?ref=peerlist",
            HTTP_HOST="debastiani.dev",
        )
        assert response.status_code == 200
        html = response.content.decode()
        assert '<link rel="canonical" href="https://debastiani.dev/">' in html
        assert '<meta property="og:url" content="https://debastiani.dev/">' in html
        assert '<meta property="twitter:url" content="https://debastiani.dev/">' in html

    def test_project_detail_canonical_uses_clean_apex_path(self, client):
        project = baker.make(
            Project,
            is_featured=True,
            cover_image="projects/cover.jpg",
        )
        detail_path = reverse("portfolio:detail", kwargs={"pk": project.pk})
        response = client.get(
            f"{detail_path}?ref=peerlist",
            HTTP_HOST="debastiani.dev",
        )
        assert response.status_code == 200
        html = response.content.decode()
        canonical_url = f"https://debastiani.dev{detail_path}"
        assert f'<link rel="canonical" href="{canonical_url}">' in html
