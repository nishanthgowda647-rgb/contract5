from django.core.management.base import BaseCommand
from scanner.models import Competitor, ScanHistory

class Command(BaseCommand):
    help = 'Seeds dummy data for UI testing'

    def handle(self, *args, **kwargs):
        # Create a dummy competitor
        comp, created = Competitor.objects.get_or_create(
            name="Tesla (Demo)", 
            url="https://tesla.com"
        )
        
        # Create a dummy scan history
        ScanHistory.objects.create(
            competitor=comp,
            detected_title="Tesla Model 3 - Highland Update",
            detected_price="$38,990",
            raw_text_snapshot="Dummy text...",
            ai_summary="**Strategic Shift Detected:**\n- Price dropped by $2k.\n- New emphasis on 'Stealth Grey' colorway.\n- Financing APR reduced to 1.99% for Q4 push."
        )
        
        self.stdout.write(self.style.SUCCESS('Dummy data created successfully.'))