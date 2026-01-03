from django.shortcuts import render, redirect, get_object_or_404
from .models import Competitor, ScanHistory
from .services.scraper import scrape_competitor
# THE FIX: Importing both functions here
from .services.ai_agent import analyze_market_data, generate_comparative_report

def dashboard(request):
    competitors = Competitor.objects.all()
    # Get the latest scan for every competitor to display summaries
    latest_scans = {c.id: c.scans.first() for c in competitors}
    
    context = {
        'competitors': competitors,
        'latest_scans': latest_scans
    }
    return render(request, 'scanner/dashboard.html', context)

def add_competitor(request):
    if request.method == "POST":
        url = request.POST.get('url')
        name = request.POST.get('name')
        if url and name:
            Competitor.objects.get_or_create(url=url, defaults={'name': name})
        return redirect('dashboard')
    return redirect('dashboard')

def trigger_scan(request, competitor_id):
    competitor = get_object_or_404(Competitor, id=competitor_id)
    
    # 1. Get previous scan for comparison
    previous_scan = competitor.scans.first()
    previous_text = previous_scan.raw_text_snapshot if previous_scan else None

    # 2. Scrape
    scrape_data = scrape_competitor(competitor.url)
    
    if scrape_data:
        # 3. AI Analysis
        ai_result = analyze_market_data(
            competitor.name, 
            scrape_data['raw_text'], 
            previous_text
        )

        # 4. Save to DB
        ScanHistory.objects.create(
            competitor=competitor,
            detected_title=scrape_data['title'],
            detected_price=scrape_data['price_text'],
            raw_text_snapshot=scrape_data['raw_text'],
            ai_summary=ai_result
        )
    
    return redirect('dashboard')

def compare_competitors(request):
    if request.method == "POST":
        # Get list of selected IDs from the form
        selected_ids = request.POST.getlist('competitor_ids')
        
        if len(selected_ids) < 2:
            # Need at least 2 to compare, otherwise go back
            return redirect('dashboard')

        competitors = Competitor.objects.filter(id__in=selected_ids)
        
        # Gather data for the AI
        comparison_data = []
        for comp in competitors:
            scan = comp.scans.first()
            # Handle cases where no scan exists yet
            text = scan.raw_text_snapshot if scan else "No data available."
            comparison_data.append({'name': comp.name, 'text': text})

        # Get AI Analysis using the function we just imported
        ai_report = generate_comparative_report(comparison_data)

        context = {
            'competitors': competitors,
            'ai_report': ai_report
        }
        return render(request, 'scanner/compare.html', context)
    
    return redirect('dashboard')