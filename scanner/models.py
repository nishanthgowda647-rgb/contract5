# scanner/models.py
from django.db import models

class Competitor(models.Model):
    name = models.CharField(max_length=200)
    url = models.URLField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class ScanHistory(models.Model):
    competitor = models.ForeignKey(Competitor, on_delete=models.CASCADE, related_name='scans')
    timestamp = models.DateTimeField(auto_now_add=True)
    detected_title = models.CharField(max_length=500, blank=True)
    detected_price = models.CharField(max_length=100, blank=True)
    raw_text_snapshot = models.TextField(help_text="The raw text scraped for comparison.")
    
    # AI Analysis
    ai_summary = models.TextField(blank=True, null=True, help_text="Gemini's analysis of this update.")
    strategic_alert = models.BooleanField(default=False, help_text="True if AI detects a major pivot.")

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.competitor.name} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"