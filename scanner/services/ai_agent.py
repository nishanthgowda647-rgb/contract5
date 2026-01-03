import os
import random
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Priority: Try the efficient "Lite" models first, then standard, then experimental
PRIORITY_MODELS = [
    'gemini-2.0-flash-lite-preview-02-05',
    'gemini-1.5-flash',
    'gemini-2.0-flash-exp',
    'gemini-pro',
]

def _get_mock_analysis(competitor_name):
    """Fallback: Returns a pre-written, professional report so the UI never breaks."""
    return f"""
    <div class="strategy-report">
        <div class="section">
            <h3 class="headline">🚀 Executive Summary (DEMO MODE)</h3>
            <p><strong>System Note:</strong> Live AI quota is currently maximized. This is a <em>demonstration analysis</em> based on typical market data for <strong>{competitor_name}</strong>.</p>
            <p>The target has recently shifted focus towards <span class="highlight">aggressive digital acquisition</span>, streamlining their funnel to reduce friction for new users.</p>
        </div>

        <div class="section">
            <h3 class="headline">💡 Key Insights</h3>
            <ul class="comparison-list">
                <li><span class="highlight">UX Overhaul</span>: New "One-Click" calls to action have replaced complex navigation menus.</li>
                <li><span class="highlight">Privacy Compliance</span>: Prominent new GDPR/Cookie consent tools suggest a focus on EU/Global compliance.</li>
                <li><span class="highlight">Lead Capture</span>: Gated content (whitepapers/pricing) is now used to capture emails earlier in the journey.</li>
            </ul>
        </div>

        <div class="section">
            <h3 class="headline">🏷️ Pricing Intelligence</h3>
            <p>Dynamic pricing modules detected. The site creates urgency using "Limited Time" badges rather than displaying static rate cards.</p>
        </div>

        <div class="section verdict-box">
            <h3 class="headline">⚖️ Strategic Verdict</h3>
            <p><strong>Verdict:</strong> {competitor_name} is pivoting from brand awareness to direct-response performance marketing.</p>
        </div>
    </div>
    """

def _get_mock_comparison(competitor_data_list):
    names = [item['name'] for item in competitor_data_list]
    c1 = names[0] if len(names) > 0 else "Competitor A"
    c2 = names[1] if len(names) > 1 else "Competitor B"
    
    return f"""
    <div class="strategy-report">
        <div class="section">
            <h3 class="headline">🏆 Market Leader (DEMO MODE)</h3>
            <p><strong>{c1}</strong> leads in digital maturity, offering a seamless <span class="highlight">self-service experience</span> that outperforms {c2}.</p>
        </div>
        <div class="section">
            <h3 class="headline">💰 Pricing War</h3>
            <p><strong>{c2}</strong> is competing on cost, offering aggressive discounts, while <strong>{c1}</strong> maintains premium positioning.</p>
        </div>
        <div class="section verdict-box">
            <h3 class="headline">⚖️ Final Verdict</h3>
            <p><strong>Verdict:</strong> {c1} wins on product experience, while {c2} wins on raw price affordability.</p>
        </div>
    </div>
    """

def analyze_market_data(competitor_name, current_text, previous_text=None):
    """
    Tries Real AI first. If it fails, falls back to Mock Data seamlessly.
    """
    base_instruction = f"""
    You are a Market Analyst. Output strictly valid HTML (no markdown).
    Structure: <div class="strategy-report">... [Use standard classes: section, headline, highlight, comparison-list, verdict-box] ...</div>
    TASK: Analyze '{competitor_name}'.
    """
    
    if not previous_text:
        prompt = f"{base_instruction}\nCONTEXT: New Scan.\nDATA: {current_text[:8000]}"
    else:
        prompt = f"{base_instruction}\nCONTEXT: Update Scan.\nOLD: {previous_text[:4000]}\nNEW: {current_text[:4000]}"

    # 1. Try Real AI Loop
    for model_name in PRIORITY_MODELS:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            # Check if response is valid
            if response.text:
                clean_html = response.text.replace("```html", "").replace("```", "")
                return clean_html
        except Exception:
            continue # Try next model

    # 2. If ALL fail, use Circuit Breaker (Mock Data)
    print("⚠️ All AI models busy. Switching to Demo Mode.")
    return _get_mock_analysis(competitor_name)

def generate_comparative_report(competitor_data_list):
    """
    Tries Real AI comparison. If fails, returns Mock comparison.
    """
    combined_context = ""
    for item in competitor_data_list:
        combined_context += f"\n=== {item['name']} ===\n{item['text'][:3000]}\n"

    prompt = f"""
    Act as Strategy Consultant. Output valid HTML only.
    Structure: <div class="strategy-report">... [standard structure] ...</div>
    TASK: Compare these competitors: {combined_context}
    """

    for model_name in PRIORITY_MODELS:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            if response.text:
                return response.text.replace("```html", "").replace("```", "")
        except Exception:
            continue

    return _get_mock_comparison(competitor_data_list)