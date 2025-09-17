# Loop Community JSON Optimizer

A Flask web application that scrapes Loop Community song data and optimizes it using AI-powered SEO enhancements. This tool helps transform raw song metadata into SEO-friendly JSON structures with improved descriptions, tags, and structured data.

## Features

- **Web Scraping**: Extracts JSON data from Loop Community song pages
- **AI Optimization**: Uses Google's Gemini AI to enhance song metadata for better SEO
- **Interactive Web Interface**: Clean, modern UI for easy data processing
- **JSON Comparison**: Side-by-side view of original vs optimized data
- **Download Functionality**: Export optimized JSON files
- **SEO Insights**: Detailed breakdown of improvements made

## Tech Stack

- **Backend**: Flask (Python)
- **AI Integration**: Google Generative AI (Gemini)
- **Web Scraping**: BeautifulSoup, Requests
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with modern design patterns

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/prince-dataslush/Loop-Demo.git
   cd Loop-Demo
   ```

2. **Set up Python environment** (Python 3.12+ required):
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install flask requests beautifulsoup4 google-generativeai
   ```

4. **Configure API Key**:
   - Get a Google Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Add your API key to `app.py`:
     ```python
     API_KEY = "your-gemini-api-key-here"
     ```

## Usage

1. **Start the Flask application**:
   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to `http://localhost:5000`

3. **Enter a Loop Community song URL** in the format:
   ```
   https://loopcommunity.com/songs/your-song-url
   ```

4. **Click "Fetch JSON"** to scrape the original data

5. **Click "Optimize with AI"** to generate SEO-enhanced metadata

6. **Review the improvements** and download the optimized JSON

## Project Structure

```
Loop-Demo/
├── app.py                 # Main Flask application
├── app_backup.py         # Backup version
├── main.py               # Alternative entry point
├── templates/
│   └── index.html        # Main web interface
├── static/
│   ├── css/
│   │   └── style.css     # Application styles
│   └── js/
│       └── app.js        # Frontend JavaScript
├── data/                 # Sample JSON data files
│   ├── *.json           # Original and optimized song data
├── pyproject.toml        # Project configuration
├── .gitignore           # Git ignore rules
└── README.md            # This file
```

## API Endpoints

- `GET /` - Main application interface
- `POST /scrape` - Scrape song data from Loop Community URL
- `POST /optimize` - Optimize scraped data using AI

## Sample Data

The `data/` directory contains sample JSON files showing:
- Original scraped data from Loop Community
- AI-optimized versions with SEO enhancements
- Examples from various worship songs and artists

## SEO Optimizations

The AI optimizer enhances:
- **Meta descriptions** for better search visibility
- **Structured data** for rich snippets
- **Keyword optimization** for music discovery
- **Social media tags** for better sharing
- **Schema.org markup** for search engines

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Security Notes

- Never commit API keys to version control
- Use environment variables for sensitive configuration
- Implement rate limiting for production use
- Validate all user inputs

## License

This project is open source and available under the [MIT License](LICENSE).

## Contact

**Prince** - prince.u@dataslush.com

Project Link: [https://github.com/prince-dataslush/Loop-Demo](https://github.com/prince-dataslush/Loop-Demo)

---

*Built with ❤️ for the worship music community*