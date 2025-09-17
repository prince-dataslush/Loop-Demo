from flask import Flask, render_template, request, jsonify
import requests
import pathlib
import json
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import google.generativeai as genai
import os
# from dotenv import load_dotenv

# # --- Step 1: Configuration ---
# # Load environment variables from the .env file
# load_dotenv()

API_KEY = "AIzaSyBPYFM4daBbEU3gEPzKpgb8GsHx1bSgqrE"

# Get the API Key from the environment
# API_KEY = os.getenv("GOOGLE_API_KEY")
# if not API_KEY:
#     raise ValueError("Could not find GOOGLE_API_KEY. Make sure it's set in your .env file.")

# Configure the Gemini client
genai.configure(api_key=API_KEY)

# Initialize Flask app
app = Flask(__name__)


def scrape_original_data(url):
    """
    Scrapes a Loop Community song page and returns the original JSON data.
    """
    parsed_url = urlparse(url)
    song_slug = parsed_url.path.strip("/").split("/")[-1]

    res = requests.get(url)
    res.raise_for_status()
    html_content = res.text

    soup = BeautifulSoup(html_content, 'html.parser')
    script_tag = soup.find('script', id='__NEXT_DATA__', type='application/json')

    if not script_tag:
        raise ValueError("Could not find the necessary data script in the HTML page.")

    original_data = json.loads(script_tag.string.strip())
    return original_data, song_slug

def optimize_with_ai(original_data, url, song_slug):
    """
    Optimizes the scraped data using Gemini AI.
    """
    # Extract Key Information for the AI
    models = original_data.get("props", {}).get("pageProps", {}).get("snapshot", {}).get("data", {}).get("models", [])

    song_info, artist_info, album_info = {}, {}, {}
    
    # Find song info
    for model in models:
        meta = model.get("__META__", {})
        if meta.get("type") == "songs" and model.get("slug") == song_slug:
            song_info = model
            break
    
    if not song_info:
        raise ValueError(f"Could not find song details for slug '{song_slug}' in the JSON.")

    artist_id = song_info.get("artist")
    album_id = song_info.get("album")

    for model in models:
        meta_id = model.get("__META__", {}).get("id")
        if meta_id == artist_id:
            artist_info = model
        if meta_id == album_id:
            album_info = model

    prompt_data = {
        "song_title": song_info.get("title", "N/A"),
        "artist_name": artist_info.get("name", "N/A"),
        "album_title": album_info.get("title", "N/A"),
        "release_year": album_info.get("year", "N/A"),
        "page_url": url,
        "image_url": song_info.get("artwork", {}).get("largeUrl", ""),
        "purchase_count": song_info.get("purchaseCounter", 0),
        "artist_slug": artist_info.get("slug", ""),
        "album_slug": album_info.get("slug", "")
    }

    # Construct and Send the Prompt to Gemini API
    prompt = f"""
    Act as a world-class SEO strategist and copywriter specializing in the digital music space for worship leaders. Your goal is to transform basic product data into a fully optimized, engaging, and technically sound package for a song page.

    **Input Data:**
    {{
        "song_title": "{prompt_data['song_title']}",
        "artist_name": "{prompt_data['artist_name']}",
        "album_title": "{prompt_data['album_title']}",
        "release_year": {prompt_data['release_year']},
        "page_url": "{prompt_data['page_url']}",
        "image_url": "{prompt_data['image_url']}",
        "purchase_count": {prompt_data['purchase_count']},
        "artist_slug": "{prompt_data['artist_slug']}",
        "album_slug": "{prompt_data['album_slug']}"
    }}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/scrape', methods=['POST'])
def api_scrape():
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'No URL provided'}), 400
            
        if "loopcommunity.com/songs/" not in url:
            return jsonify({'error': 'Invalid Loop Community song URL'}), 400
            
        original_data, song_slug = scrape_original_data(url)
        
        return jsonify({
            'success': True,
            'original_data': original_data,
            'song_slug': song_slug
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/optimize', methods=['POST'])
def optimize_with_ai():
    """Optimize the scraped JSON data using Gemini AI."""
    try:
        data = request.json
        original_data = data.get('original_data')
        song_slug = data.get('song_slug')
        
        if not original_data or not song_slug:
            return jsonify({'error': 'Missing original data or song slug'}), 400
        
        # Create prompt for Gemini
        prompt = f"""
        You are an SEO expert analyzing Loop Community song data. Based on the following JSON data for a worship song, create comprehensive SEO optimizations.

        Original JSON Data:
        {json.dumps(original_data, indent=2)}

        Please provide SEO optimizations in this exact JSON format:
        {{
            "page_title": "SEO-optimized title tag for better search rankings",
            "meta_description": "Compelling meta description with social proof for higher CTR",
            "image_alt_text": "Keyword-rich alt text for better accessibility and SEO",
            "seo_content_body": "Engaging content with worship keywords for on-page SEO",
            "internal_linking_suggestions": [
                {{
                    "anchor_text": "relevant anchor text",
                    "relative_url": "/relative/url/path"
                }}
            ],
            "json_ld_schema": {{
                "@context": "https://schema.org",
                "@type": "Song",
                "name": "song name",
                "url": "song url",
                "dateCreated": "year",
                "byArtist": {{
                    "@type": "MusicGroup",
                    "name": "artist name",
                    "url": "artist url"
                }},
                "inAlbum": {{
                    "@type": "MusicAlbum",
                    "name": "album name",
                    "url": "album url"
                }},
                "interactionStatistic": {{
                    "@type": "InteractionCounter",
                    "interactionType": {{
                        "@type": "http://schema.org/LikeAction"
                    }},
                    "userInteractionCount": "number"
                }}
            }}
        }}

        Focus on worship music keywords, community engagement, and Loop Community branding.
        """
        
        # Call Gemini API
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        
        # Parse the response
        response_text = response.text.strip()
        
        # Extract JSON from response (remove markdown formatting if present)
        if '```json' in response_text:
            json_start = response_text.find('```json') + 7
            json_end = response_text.find('```', json_start)
            json_text = response_text[json_start:json_end].strip()
        elif '```' in response_text:
            json_start = response_text.find('```') + 3
            json_end = response_text.find('```', json_start)
            json_text = response_text[json_start:json_end].strip()
        else:
            json_text = response_text
        
        try:
            optimized_data = json.loads(json_text)
        except json.JSONDecodeError:
            # Fallback: try to extract JSON object manually
            start_idx = json_text.find('{')
            end_idx = json_text.rfind('}') + 1
            if start_idx != -1 and end_idx != 0:
                json_text = json_text[start_idx:end_idx]
                optimized_data = json.loads(json_text)
            else:
                raise ValueError("Could not parse JSON from AI response")
        
        # Create the complete optimized JSON structure
        final_output_data = {
            "source_url": original_data.get('url', ''),
            "original_data_snapshot": original_data,
            "comprehensive_seo_optimizations": optimized_data
        }
        
        # Save to file
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        os.makedirs(data_dir, exist_ok=True)
        optimized_json_file = os.path.join(data_dir, f'{song_slug}_optimized.json')
        
        with open(optimized_json_file, 'w') as f:
            json.dump(final_output_data, f, indent=2)
        
        # Now make a second Gemini call to compare and analyze improvements
        comparison_prompt = f"""
        You are an SEO analyst. Compare the original Loop Community song data with the optimized version and provide a detailed analysis of the improvements achieved.

        Original Data:
        {json.dumps(original_data, indent=2)}

        Optimized SEO Data:
        {json.dumps(optimized_data, indent=2)}

        Please analyze the improvements and provide results in this exact JSON format:
        {{
            "seo_improvements": [
                {{
                    "category": "Page Title Optimization",
                    "improvement": "Specific improvement made",
                    "impact": "Expected SEO impact",
                    "before": "Original state",
                    "after": "Optimized state",
                    "score_improvement": "percentage or rating"
                }}
            ],
            "overall_seo_score": {{
                "before": "score out of 100",
                "after": "score out of 100",
                "improvement": "percentage increase"
            }},
            "key_benefits": [
                "List of key SEO benefits achieved"
            ]
        }}

        Focus on measurable SEO improvements like search visibility, click-through rates, and technical SEO enhancements.
        """
        
        comparison_response = model.generate_content(comparison_prompt)
        comparison_text = comparison_response.text.strip()
        
        # Extract JSON from comparison response
        if '```json' in comparison_text:
            json_start = comparison_text.find('```json') + 7
            json_end = comparison_text.find('```', json_start)
            comparison_json = comparison_text[json_start:json_end].strip()
        elif '```' in comparison_text:
            json_start = comparison_text.find('```') + 3
            json_end = comparison_text.find('```', json_start)
            comparison_json = comparison_text[json_start:json_end].strip()
        else:
            comparison_json = comparison_text
        
        try:
            comparison_data = json.loads(comparison_json)
        except json.JSONDecodeError:
            # Fallback for comparison data
            start_idx = comparison_json.find('{')
            end_idx = comparison_json.rfind('}') + 1
            if start_idx != -1 and end_idx != 0:
                comparison_json = comparison_json[start_idx:end_idx]
                comparison_data = json.loads(comparison_json)
            else:
                comparison_data = {"error": "Could not parse comparison data"}
        
        return jsonify({
            'success': True,
            'optimized_data': optimized_data,
            'full_optimized_json': final_output_data,
            'seo_comparison': comparison_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/<song_slug>')
def download_optimized_json(song_slug):
    """Download the full optimized JSON file."""
    try:
        from flask import send_file
        data_dir = pathlib.Path("data")
        optimized_json_file = data_dir / f"{song_slug}_optimized.json"
        
        if not optimized_json_file.exists():
            return jsonify({'error': 'File not found'}), 404
            
        return send_file(optimized_json_file, as_attachment=True, download_name=f"{song_slug}_optimized.json")
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)