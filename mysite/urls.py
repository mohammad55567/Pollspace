"""
URL configuration for mysite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""



from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView


# Define the main URL routes for the PollSpace project.
urlpatterns = [
    # Redirect the website's root URL to the polls homepage.
    path(
        "",
        RedirectView.as_view(
            pattern_name="polls:index",
            permanent=False
        ),
        name="home"
    ),

    # Include all URLs defined in the polls application.
    path("polls/", include("polls.urls")),

    # Provide access to Django's administration dashboard.
    path("admin/", admin.site.urls),

    # Include Django's built-in login, logout, and password management URLs.
    path("accounts/", include("django.contrib.auth.urls")),
]


# Serve uploaded media files during development only.
# Production servers must handle media files separately.
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
