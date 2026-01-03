from django.core.management.base import BaseCommand
from scanner.models import Competitor, ScanHistory
from scanner.services.scraper import scrape_competitor
from scanner.services.ai_agent import analyze_market_data
import time

class Command(BaseCommand):
    help = 'Scans all competitors sequentially'

    def handle(self, *args, **kwargs):
        competitors = Competitor.objects.all()
        self.stdout.write(f"Found {competitors.count()} competitors to scan.")

        for comp in competitors:
            self.stdout.write(f"🚀 Scanning {comp.name}...")
            
            # 1. Get History
            last_scan = comp.scans.first()
            prev_text = last_scan.raw_text_snapshot if last_scan else None

            # 2. Scrape
            data = scrape_competitor(comp.url)
            if not data:
                self.stdout.write(self.style.ERROR(f"❌ Failed to scrape {comp.name}"))
                continue

            # 3. Analyze
            analysis = analyze_market_data(comp.name, data['raw_text'], prev_text)

            # 4. Save
            ScanHistory.objects.create(
                competitor=comp,
                detected_title=data['title'],
                detected_price=data['price_text'],
                raw_text_snapshot=data['raw_text'],
                ai_summary=analysis
            )
            
            self.stdout.write(self.style.SUCCESS(f"✅ Finished {comp.name}"))
            time.sleep(2) # Polite delay between requests

        self.stdout.write(self.style.SUCCESS("🎉 All scans completed!"))