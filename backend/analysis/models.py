from django.db import models


class LunarAnalysis(models.Model):
    REGION_CHOICES = (
        ("north", "North polar region"),
        ("south", "South polar region"),
        ("unknown", "Unknown"),
    )

    region = models.CharField(max_length=16, choices=REGION_CHOICES, default="unknown")
    original_image = models.ImageField(upload_to="uploads/")
    annotated_image = models.ImageField(upload_to="results/")
    heatmap_image = models.ImageField(upload_to="heatmaps/", blank=True)
    confidence = models.FloatField(default=0)
    detected_regions = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Lunar analysis"
        verbose_name_plural = "Lunar analyses"

    def __str__(self):
        return f"Analysis #{self.pk} - {self.region} - {self.confidence:.2f}"
