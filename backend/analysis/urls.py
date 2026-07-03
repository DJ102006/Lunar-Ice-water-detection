from django.urls import path

from analysis.views import AnalyzeLunarImageView


urlpatterns = [
    path("analyze/", AnalyzeLunarImageView.as_view(), name="analyze-lunar-image"),
]
