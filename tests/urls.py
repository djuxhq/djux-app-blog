from django.urls import include, path

urlpatterns = [path("api/blog/", include("blog.urls"))]
