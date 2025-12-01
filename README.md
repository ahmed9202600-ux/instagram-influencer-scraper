# Instagram Influencer Scraper

Advanced Instagram scraper using Selenium to find influencers by search query and follower count, with comprehensive profile analysis and CSV export.

## Features

- 🔍 Search by hashtags or keywords
- 👥 Filter by follower count (min/max range)
- 📊 Comprehensive profile data extraction
- 💬 Engagement rate calculation
- 📧 Email/contact extraction
- 🎯 Sponsorship detection
- 📝 Category and niche identification
- 📈 Post analysis (likes, comments)
- 💾 CSV export with all data

## Installation

1. Clone the repository:
```bash
git clone https://github.com/ahmed9202600-ux/instagram-influencer-scraper.git
cd instagram-influencer-scraper
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Download ChromeDriver:
- Download from: https://chromedriver.chromium.org/
- Place in project directory or add to PATH

## Configuration

Edit the configuration in `instagram_scraper.py`:

```python
INSTAGRAM_USERNAME = "your_instagram_username"
INSTAGRAM_PASSWORD = "your_instagram_password"

SEARCH_QUERY = "food vlog"  # Your search query
MIN_FOLLOWERS = 10000  # Minimum followers
MAX_FOLLOWERS = None  # Maximum followers (None for no limit)
MAX_PROFILES = 20  # Number of profiles to scrape
```

## Usage

### Basic Usage

```python
from instagram_scraper import InstagramScraper

scraper = InstagramScraper("username", "password")
scraper.run(
    search_query="food vlog",
    min_followers=10000,
    max_followers=100000,
    max_profiles=20
)
```

### Command Line

```bash
python instagram_scraper.py
```

## Output CSV Format

The scraper generates a CSV with the following columns:

| Column | Description |
|--------|-------------|
| Platform | Social media platform (Instagram) |
| Country | User's country (if available) |
| Language | Content language |
| Category | Content category (Food, Travel, Fashion, etc.) |
| Niche | Specific niche/hashtags |
| Name | Display name |
| Username | Instagram username |
| Profile URL | Full profile URL |
| Followers | Follower count |
| Engagement Rate | Calculated engagement rate (%) |
| Email or Contact Link | Extracted email/contact |
| Biography | Profile bio |
| Last Post Link | URL of most recent post |
| Sponsorship / Product Placement Links | Detected sponsored posts |
| Active / Inactive | Account activity status |

## Features Explained

### 1. Search Methods
- **Hashtag Search**: Searches Instagram hashtags
- **Keyword Search**: Uses Instagram search bar

### 2. Follower Filtering
- Set minimum follower count
- Optional maximum follower count
- Automatic follower count parsing (K, M formats)

### 3. Profile Analysis
- Extracts all profile information
- Analyzes recent posts (default: 12 posts)
- Calculates engagement rate
- Detects sponsored content

### 4. Engagement Rate Calculation
```
Engagement Rate = ((Total Likes + Total Comments) / Posts) / Followers × 100
```

### 5. Sponsorship Detection
Detects posts containing:
- #ad, #sponsored, #partner
- Keywords: "sponsored", "partnership", "collaboration"

### 6. Category Detection
Automatically categorizes profiles:
- Food
- Travel
- Fashion
- Fitness
- Beauty
- Tech
- Lifestyle

## Example Output

```csv
Platform,Country,Language,Category,Niche,Name,Username,Profile URL,Followers,Engagement Rate,Email or Contact Link,Biography,Last Post Link,Sponsorship / Product Placement Links,Active / Inactive
Instagram,,,Food,#foodvlog #cooking,John Doe,johndoe,https://instagram.com/johndoe,50000,3.45%,john@example.com,Food blogger 🍕,https://instagram.com/p/xyz,https://instagram.com/p/abc,Active
```

## Advanced Configuration

### Custom Search Queries
```python
# Single word
scraper.run("fitness", 5000)

# Multiple words
scraper.run("food vlog", 10000)

# Hashtag
scraper.run("#foodblogger", 20000)
```

### Follower Range
```python
# Minimum only
scraper.run("travel", min_followers=10000)

# Range
scraper.run("fashion", min_followers=50000, max_followers=200000)
```

### Profile Limit
```python
# Scrape 50 profiles
scraper.run("beauty", 10000, max_profiles=50)
```

## Error Handling

The scraper includes comprehensive error handling:
- Login failures
- Element not found
- Timeout errors
- Network issues
- Rate limiting

## Rate Limiting

To avoid Instagram rate limits:
- Built-in delays between requests
- Random wait times
- User-agent rotation
- Respects Instagram's robots.txt

## Limitations

- Requires valid Instagram account
- Subject to Instagram's rate limits
- Private profiles cannot be scraped
- Some data may be unavailable

## Troubleshooting

### Login Issues
- Verify credentials
- Check for 2FA (disable temporarily)
- Use account with no restrictions

### ChromeDriver Issues
- Ensure ChromeDriver matches Chrome version
- Add ChromeDriver to PATH
- Use webdriver-manager for auto-management

### Element Not Found
- Instagram UI changes frequently
- Update XPath selectors if needed
- Increase wait times

## Legal & Ethical Considerations

⚠️ **Important**: 
- Use responsibly and ethically
- Respect Instagram's Terms of Service
- Don't scrape private data
- Implement rate limiting
- Use for research/analysis only

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## License

MIT License - see LICENSE file for details

## Disclaimer

This tool is for educational purposes only. Users are responsible for complying with Instagram's Terms of Service and applicable laws.

## Support

For issues or questions:
- Open an issue on GitHub
- Check existing issues for solutions

## Roadmap

- [ ] Multi-threading support
- [ ] Proxy rotation
- [ ] Advanced filtering options
- [ ] Export to multiple formats (JSON, Excel)
- [ ] GUI interface
- [ ] Scheduled scraping
- [ ] Database integration

## Author

Created by ahmed9202600-ux

## Acknowledgments

- Selenium WebDriver
- Instagram API (unofficial)
- Python community
