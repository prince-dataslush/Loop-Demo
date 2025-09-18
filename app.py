from dotenv import load_dotenv
load_dotenv()

from flask import Flask, render_template, request, jsonify
import requests
import pathlib
import json
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import google.generativeai as genai
import os





genai.configure(api_key=os.getenv("API_KEY"))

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

    # This function is no longer used - replaced by the new optimize_with_ai route
    pass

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
        
        # Extract thematic data from original JSON
        thematic_data = {}
        try:
            models = original_data.get("props", {}).get("pageProps", {}).get("snapshot", {}).get("data", {}).get("models", [])
            song_model = next((model for model in models if model.get("type") == "song"), {})
            
            if song_model:
                # Extract songwriters
                songwriter_ids = song_model.get("songwriters", [])
                songwriter_models = [model for model in models if model.get("type") == "user" and model.get("id") in songwriter_ids]
                songwriter_names = [model.get("name", "") for model in songwriter_models if model.get("name")]
                
                thematic_data.update({
                    "songwriters": songwriter_names,
                    "ccli_number": song_model.get("ccliNumber", ""),
                    "publishing_info": song_model.get("publishingInfo", ""),
                    "song_select_link": song_model.get("songSelectLink", ""),
                    "youtube_link": song_model.get("youtubeLink", ""),
                    "purchase_counter": song_model.get("purchaseCounter", 0),
                    "duration": song_model.get("duration", ""),
                })
                
            # Extract multitrack data for themes
            multitrack_models = [model for model in models if model.get("type") == "multitrack"]
            if multitrack_models:
                multitrack = multitrack_models[0]  # Get first multitrack
                thematic_data.update({
                    "key": multitrack.get("key", ""),
                    "bpm": multitrack.get("bpm", ""),
                    "time_signature": multitrack.get("timeSignature", ""),
                    "multitrack_type": multitrack.get("multitrackType", ""),
                })
                
        except Exception as e:
            print(f"Error extracting thematic data: {e}")

        # Create prompt for Gemini
        prompt = f"""
        You are an SEO expert analyzing Loop Community song data. Based on the following JSON data for a worship song, create comprehensive SEO optimizations.

        Original JSON Data:
        {json.dumps(original_data, indent=2)}

        Extracted Thematic Data:
        {json.dumps(thematic_data, indent=2)}

        Use the thematic data (songwriters, CCLI number, key, BPM, etc.) to create more targeted and relevant SEO content.

        Please provide SEO optimizations in this exact JSON format:
        {{
            "song_summary": "A compelling 2-3 sentence summary of this song that captures its essence, themes, and appeal to worship leaders and congregations",
            "page_title": "SEO-optimized title tag for better search rankings",
            "meta_description": "Compelling meta description with social proof for higher CTR",
            "image_alt_text": "Keyword-rich alt text for better accessibility and SEO",
            "seo_content_body": "Engaging content with worship keywords for on-page SEO",
            "themes_and_categories": [
                "Generate exactly 10 specific themes based on THIS song's title, artist, and content - do not use generic examples"
            ],
            "relevant_scriptures": [
                {{
                    "reference": "Psalm 23:1-3",
                    "text": "The Lord is my shepherd, I lack nothing. He makes me lie down in green pastures, he leads me beside quiet waters, he refreshes my soul.",
                    "connection": "How this scripture relates to the song's theme or message"
                }},
                {{
                    "reference": "Isaiah 40:31",
                    "text": "But those who hope in the Lord will renew their strength. They will soar on wings like eagles; they will run and not grow weary, they will walk and not be faint.",
                    "connection": "Connection between this verse and the song's spiritual message"
                }}
            ],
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
        
        CRITICAL: You MUST generate unique, song-specific themes and scripture passages. DO NOT use generic examples.
        
        For themes_and_categories, analyze THIS specific song and generate exactly 10 and more related themes based on:
        - The exact song title meaning and spiritual message
        - This specific artist's worship style and typical themes
        - Musical elements (key, tempo, style) from the thematic data
        - Spiritual themes that would resonate with this particular song
        - Specific worship contexts where THIS song would be most effective
        
        Examples of 10 song-specific themes might be:
        - For "I Know a Name": Identity in Christ, Power of Jesus' Name, Spiritual Authority, Victory Over Darkness, Divine Protection, Faith Declaration, Overcoming Fear, Spiritual Warfare, God's Sovereignty, Personal Testimony
        - For "Goodness of God": God's Faithfulness, Divine Goodness, Testimony, Gratitude, God's Love, Worship, Praise, Thankfulness, God's Character, Life Transformation
        
        For scripture passages, select 2-3 verses that:
        - Directly connect to THIS song's specific spiritual message
        - Would be meaningful for worship leaders planning around THIS song's themes
        - Complement the unique message of THIS particular song
        """
        
        # Call Gemini API
        model = genai.GenerativeModel('gemini-2.0-flash')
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
        
        # Extract actual original values for comparison
        extracted_values = {}
        
        try:
            # Extract from the original JSON structure
            models = original_data.get("props", {}).get("pageProps", {}).get("snapshot", {}).get("data", {}).get("models", [])
            song_model = next((model for model in models if model.get("type") == "song"), {})
            artist_model = next((model for model in models if model.get("type") == "artist"), {})
            album_model = next((model for model in models if model.get("type") == "album"), {})
            
            if song_model:
                song_title = song_model.get("title", "Unknown Song")
                extracted_values["song_title"] = song_title
                
            if artist_model:
                artist_name = artist_model.get("name", "Unknown Artist")
                extracted_values["artist_name"] = artist_name
                
            if album_model:
                album_title = album_model.get("title", "Unknown Album")
                extracted_values["album_title"] = album_title
            
            # Extract the original template formats from the translation data
            translation_data = original_data.get("props", {}).get("pageProps", {}).get("_nextI18Next", {}).get("initialI18nStore", {}).get("en-US", {}).get("translation", {})
            
            # Look for the multitrack SEO title template
            multitrack_seo = translation_data.get("multitrack/seo", {})
            if "title" in multitrack_seo:
                extracted_values["original_title_template"] = multitrack_seo["title"]
            else:
                extracted_values["original_title_template"] = "{{title}} by {{artist}} - MultiTracks"
            
            # Look for song SEO title template
            song_seo = translation_data.get("song/seo", {})
            if "title" in song_seo:
                extracted_values["song_title_template"] = song_seo["title"]
            else:
                extracted_values["song_title_template"] = "{{title}} by {{artist}}"
            
            # Look for meta description template
            if "description" in multitrack_seo:
                extracted_values["original_description_template"] = multitrack_seo["description"]
            elif "description" in song_seo:
                extracted_values["original_description_template"] = song_seo["description"]
            else:
                extracted_values["original_description_template"] = "Generic description template"
                
            # Look for head/meta data
            page_props = original_data.get("props", {}).get("pageProps", {})
            if "head" in page_props:
                head_data = page_props["head"]
                if "title" in head_data:
                    extracted_values["actual_title"] = head_data["title"]
                if "description" in head_data:
                    extracted_values["actual_description"] = head_data["description"]
                    
        except Exception as e:
            print(f"Error extracting original values: {e}")
            pass

        # Now make a second Gemini call to compare and analyze improvements
        comparison_prompt = f"""
        You are an SEO analyst. Analyze the original Loop Community song data and compare it with the optimized version. 

        ORIGINAL JSON DATA (analyze this to extract current SEO state):
        {json.dumps(original_data, indent=2)}

        OPTIMIZED SEO DATA:
        {json.dumps(optimized_data, indent=2)}

        INSTRUCTIONS:
        1. Parse the original JSON to find the current SEO elements (title templates, descriptions, etc.)
        2. Calculate realistic SEO scores based on the actual content quality
        3. Compare with the optimized version and calculate improvement percentages
        4. Each song is unique - analyze the specific content, not generic templates

        Analyze this specific song's data and provide results in this exact JSON format:
        {{
            "seo_improvements": [
                {{
                    "category": "Page Title Optimization",
                    "improvement": "Describe the specific improvement made for THIS song",
                    "impact": "Specific impact for this song's SEO",
                    "before": "Extract the actual current title format/template from the original JSON",
                    "after": "The actual optimized page_title value",
                }},
                {{
                    "category": "Meta Description Enhancement",
                    "improvement": "Describe what was actually improved for THIS song",
                    "impact": "Specific impact for this song",
                    "before": "Extract actual current meta description or note if missing",
                    "after": "The actual optimized meta_description value",
                }},
                {{
                    "category": "Image Alt Text Improvement",
                    "improvement": "Specific improvement for this song's images",
                    "impact": "Impact for this specific content",
                    "before": "Current alt text state from original data",
                    "after": "The actual optimized image_alt_text value",
                }},
                {{
                    "category": "Content & Schema Enhancement",
                    "improvement": "What was actually added/improved for this song",
                    "impact": "Specific SEO impact for this content",
                    "before": "Current content/schema state from original data",
                    "after": "Summary of optimized content and schema additions",
                }}
            ],
            "key_benefits": [
                "List specific benefits achieved for THIS song based on actual improvements made"
            ]
        }}

        IMPORTANT: Analyze the actual data, don't use generic responses. Each song should have different scores and improvements based on its unique content and optimization.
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