import time
import csv
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from datetime import datetime
import json

class InstagramScraper:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        """Initialize Chrome driver with options"""
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 15)
        self.driver.maximize_window()
        
    def login(self):
        """Login to Instagram"""
        try:
            self.driver.get('https://www.instagram.com/accounts/login/')
            time.sleep(3)
            
            # Enter username
            username_input = self.wait.until(
                EC.presence_of_element_located((By.NAME, 'username'))
            )
            username_input.send_keys(self.username)
            
            # Enter password
            password_input = self.driver.find_element(By.NAME, 'password')
            password_input.send_keys(self.password)
            password_input.send_keys(Keys.RETURN)
            
            time.sleep(5)
            
            # Handle "Save Your Login Info" popup
            try:
                not_now = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Not Now')]")
                not_now.click()
            except:
                pass
            
            time.sleep(2)
            
            # Handle notifications popup
            try:
                not_now = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Not Now')]")
                not_now.click()
            except:
                pass
            
            print("✓ Logged in successfully")
            return True
            
        except Exception as e:
            print(f"✗ Login failed: {str(e)}")
            return False
    
    def search_hashtag(self, query):
        """Search for hashtag or keyword"""
        try:
            search_url = f"https://www.instagram.com/explore/tags/{query.replace('#', '').replace(' ', '')}/"
            self.driver.get(search_url)
            time.sleep(3)
            return True
        except Exception as e:
            print(f"✗ Search failed: {str(e)}")
            return False
    
    def search_keyword(self, query):
        """Search using Instagram search bar"""
        try:
            self.driver.get('https://www.instagram.com/')
            time.sleep(2)
            
            # Click search icon
            search_icon = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//span[contains(@class, 'x1lliihq')]//a[@href='#']"))
            )
            search_icon.click()
            time.sleep(1)
            
            # Enter search query
            search_input = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Search']"))
            )
            search_input.send_keys(query)
            time.sleep(3)
            
            return True
        except Exception as e:
            print(f"✗ Keyword search failed: {str(e)}")
            return False
    
    def get_profile_urls_from_posts(self, max_posts=50):
        """Collect profile URLs from posts - IMPROVED VERSION"""
        profile_urls = set()
        profile_usernames = set()
        
        try:
            print("Collecting profile URLs from posts...")
            
            # Wait for posts to load
            time.sleep(3)
            
            # Scroll to load more posts
            scroll_count = 0
            max_scrolls = 5
            
            while scroll_count < max_scrolls and len(profile_urls) < max_posts:
                # Find all article elements (posts)
                posts = self.driver.find_elements(By.TAG_NAME, 'article')
                
                if not posts:
                    # Try alternative selector for post grid
                    posts = self.driver.find_elements(By.XPATH, "//div[@class='_aagw']")
                
                print(f"Found {len(posts)} posts on page")
                
                # Extract usernames from visible posts
                for post in posts:
                    try:
                        # Method 1: Find username link in post header
                        username_links = post.find_elements(By.XPATH, ".//a[contains(@href, '/') and not(contains(@href, '/p/'))]")
                        
                        for link in username_links:
                            href = link.get_attribute('href')
                            if href and 'instagram.com/' in href:
                                # Extract username from URL
                                username_match = re.search(r'instagram\.com/([^/?]+)', href)
                                if username_match:
                                    username = username_match.group(1)
                                    
                                    # Filter out non-username paths
                                    if username not in ['explore', 'p', 'reel', 'reels', 'tv', 'stories', 'accounts']:
                                        if username not in profile_usernames:
                                            profile_usernames.add(username)
                                            profile_url = f"https://www.instagram.com/{username}/"
                                            profile_urls.add(profile_url)
                                            print(f"✓ Found profile: {username}")
                                            
                                            if len(profile_urls) >= max_posts:
                                                break
                    except Exception as e:
                        continue
                    
                    if len(profile_urls) >= max_posts:
                        break
                
                # Scroll down to load more posts
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                scroll_count += 1
                
                print(f"Scroll {scroll_count}/{max_scrolls} - Collected {len(profile_urls)} profiles")
            
            # Alternative method: Click on posts and extract from modal
            if len(profile_urls) < 5:
                print("Using alternative method: clicking posts...")
                profile_urls = self.get_profiles_from_post_modals(max_posts)
            
            print(f"✓ Total unique profiles found: {len(profile_urls)}")
            return list(profile_urls)
            
        except Exception as e:
            print(f"✗ Error collecting profiles: {str(e)}")
            return list(profile_urls)
    
    def get_profiles_from_post_modals(self, max_posts=50):
        """Alternative method: Click posts and extract usernames from modals"""
        profile_urls = set()
        
        try:
            # Find all post links
            post_links = self.driver.find_elements(By.XPATH, "//a[contains(@href, '/p/') or contains(@href, '/reel/')]")
            
            print(f"Found {len(post_links)} post links to check")
            
            for idx, post_link in enumerate(post_links[:max_posts]):
                try:
                    # Get post URL before clicking
                    post_url = post_link.get_attribute('href')
                    
                    # Click to open post
                    self.driver.execute_script("arguments[0].click();", post_link)
                    time.sleep(2)
                    
                    # Try multiple methods to find username
                    username = None
                    
                    # Method 1: Find username in header
                    try:
                        username_elem = self.wait.until(
                            EC.presence_of_element_located((By.XPATH, "//header//a[contains(@href, '/')]"))
                        )
                        href = username_elem.get_attribute('href')
                        username_match = re.search(r'instagram\.com/([^/?]+)', href)
                        if username_match:
                            username = username_match.group(1)
                    except:
                        pass
                    
                    # Method 2: Find from span text
                    if not username:
                        try:
                            username_elem = self.driver.find_element(By.XPATH, "//header//span//a")
                            username = username_elem.text
                        except:
                            pass
                    
                    # Method 3: Extract from post URL structure
                    if not username:
                        try:
                            # Navigate to post directly
                            self.driver.get(post_url)
                            time.sleep(2)
                            
                            username_elem = self.driver.find_element(By.XPATH, "//header//a[contains(@class, 'x1i10hfl')]")
                            href = username_elem.get_attribute('href')
                            username_match = re.search(r'instagram\.com/([^/?]+)', href)
                            if username_match:
                                username = username_match.group(1)
                        except:
                            pass
                    
                    if username and username not in ['explore', 'p', 'reel', 'reels']:
                        profile_url = f"https://www.instagram.com/{username}/"
                        profile_urls.add(profile_url)
                        print(f"✓ [{idx+1}] Found: {username}")
                    
                    # Close modal or go back
                    try:
                        close_btn = self.driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Close')]")
                        close_btn.click()
                        time.sleep(1)
                    except:
                        self.driver.back()
                        time.sleep(2)
                    
                    if len(profile_urls) >= max_posts:
                        break
                        
                except Exception as e:
                    print(f"✗ Error processing post {idx+1}: {str(e)}")
                    # Try to recover
                    try:
                        self.driver.back()
                        time.sleep(1)
                    except:
                        pass
                    continue
            
            return profile_urls
            
        except Exception as e:
            print(f"✗ Error in modal method: {str(e)}")
            return profile_urls
    
    def get_follower_count(self, profile_url):
        """Extract follower count from profile"""
        try:
            self.driver.get(profile_url)
            time.sleep(3)
            
            # Find followers count
            followers_elem = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//a[contains(@href, '/followers')]//span"))
            )
            followers_text = followers_elem.get_attribute('title') or followers_elem.text
            
            # Convert to number
            followers = self.parse_follower_count(followers_text)
            return followers
            
        except Exception as e:
            print(f"✗ Error getting follower count: {str(e)}")
            return 0
    
    def parse_follower_count(self, text):
        """Convert follower text to number (e.g., '1.2M' to 1200000)"""
        text = text.replace(',', '').strip()
        
        if 'M' in text:
            return int(float(text.replace('M', '')) * 1000000)
        elif 'K' in text:
            return int(float(text.replace('K', '')) * 1000)
        else:
            try:
                return int(text)
            except:
                return 0
    
    def scrape_profile(self, profile_url):
        """Scrape comprehensive profile data"""
        try:
            self.driver.get(profile_url)
            time.sleep(3)
            
            profile_data = {
                'Platform': 'Instagram',
                'Country': '',
                'Language': '',
                'Category': '',
                'Niche': '',
                'Name': '',
                'Username': '',
                'Profile URL': profile_url,
                'Followers': 0,
                'Engagement Rate': '',
                'Email or Contact Link': '',
                'Biography': '',
                'Last Post Link': '',
                'Sponsorship / Product Placement Links': '',
                'Active / Inactive': 'Active'
            }
            
            # Get username
            username_match = re.search(r'instagram\.com/([^/]+)', profile_url)
            if username_match:
                profile_data['Username'] = username_match.group(1)
            
            # Get name
            try:
                name_elem = self.driver.find_element(By.XPATH, "//span[contains(@class, 'x1lliihq')]")
                profile_data['Name'] = name_elem.text
            except:
                pass
            
            # Get followers
            try:
                followers_elem = self.driver.find_element(By.XPATH, "//a[contains(@href, '/followers')]//span")
                followers_text = followers_elem.get_attribute('title') or followers_elem.text
                profile_data['Followers'] = self.parse_follower_count(followers_text)
            except:
                pass
            
            # Get biography
            try:
                bio_elem = self.driver.find_element(By.XPATH, "//div[contains(@class, '_ap3a')]//span")
                profile_data['Biography'] = bio_elem.text
                
                # Extract email from bio
                email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', profile_data['Biography'])
                if email_match:
                    profile_data['Email or Contact Link'] = email_match.group(0)
            except:
                pass
            
            # Get contact button email
            try:
                contact_btn = self.driver.find_element(By.XPATH, "//a[contains(text(), 'Contact')]")
                contact_btn.click()
                time.sleep(1)
                
                email_elem = self.driver.find_element(By.XPATH, "//a[contains(@href, 'mailto:')]")
                email = email_elem.get_attribute('href').replace('mailto:', '')
                profile_data['Email or Contact Link'] = email
                
                # Close popup
                close_btn = self.driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Close')]")
                close_btn.click()
            except:
                pass
            
            # Analyze posts for engagement and sponsorships
            posts_data = self.analyze_posts(profile_data['Username'])
            profile_data['Engagement Rate'] = posts_data['engagement_rate']
            profile_data['Last Post Link'] = posts_data['last_post_link']
            profile_data['Sponsorship / Product Placement Links'] = posts_data['sponsorship_links']
            profile_data['Category'] = posts_data['category']
            profile_data['Niche'] = posts_data['niche']
            
            # Determine if active
            if posts_data['days_since_last_post'] > 30:
                profile_data['Active / Inactive'] = 'Inactive'
            
            return profile_data
            
        except Exception as e:
            print(f"✗ Error scraping profile {profile_url}: {str(e)}")
            return None
    
    def analyze_posts(self, username, num_posts=12):
        """Analyze recent posts for engagement and sponsorships"""
        try:
            profile_url = f"https://www.instagram.com/{username}/"
            self.driver.get(profile_url)
            time.sleep(3)
            
            posts = self.driver.find_elements(By.XPATH, "//a[contains(@href, '/p/')]")[:num_posts]
            
            total_likes = 0
            total_comments = 0
            post_count = 0
            last_post_link = ''
            sponsorship_keywords = ['#ad', '#sponsored', '#partner', 'sponsored', 'partnership', 'collaboration']
            sponsorship_links = []
            hashtags = []
            
            for idx, post in enumerate(posts):
                try:
                    post_url = post.get_attribute('href')
                    
                    if idx == 0:
                        last_post_link = post_url
                    
                    post.click()
                    time.sleep(2)
                    
                    # Get likes
                    try:
                        likes_elem = self.driver.find_element(By.XPATH, "//span[contains(@class, 'html-span')]")
                        likes_text = likes_elem.text
                        likes = self.parse_follower_count(likes_text.split()[0])
                        total_likes += likes
                    except:
                        pass
                    
                    # Get comments count
                    try:
                        comments_elems = self.driver.find_elements(By.XPATH, "//ul//li[contains(@class, 'x1lliihq')]")
                        total_comments += len(comments_elems)
                    except:
                        pass
                    
                    # Check for sponsorship
                    try:
                        caption_elem = self.driver.find_element(By.XPATH, "//h1[contains(@class, 'x1lliihq')]")
                        caption = caption_elem.text.lower()
                        
                        if any(keyword in caption for keyword in sponsorship_keywords):
                            sponsorship_links.append(post_url)
                        
                        # Extract hashtags
                        post_hashtags = re.findall(r'#\w+', caption)
                        hashtags.extend(post_hashtags)
                    except:
                        pass
                    
                    post_count += 1
                    
                    # Close post
                    close_btn = self.driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Close')]")
                    close_btn.click()
                    time.sleep(1)
                    
                except Exception as e:
                    continue
            
            # Calculate engagement rate
            followers = self.get_follower_count(profile_url)
            if followers > 0 and post_count > 0:
                avg_engagement = (total_likes + total_comments) / post_count
                engagement_rate = (avg_engagement / followers) * 100
                engagement_rate_str = f"{engagement_rate:.2f}%"
            else:
                engagement_rate_str = "N/A"
            
            # Determine category and niche from hashtags
            category, niche = self.categorize_from_hashtags(hashtags)
            
            return {
                'engagement_rate': engagement_rate_str,
                'last_post_link': last_post_link,
                'sponsorship_links': ', '.join(sponsorship_links),
                'category': category,
                'niche': niche,
                'days_since_last_post': 0  # Would need post date to calculate
            }
            
        except Exception as e:
            print(f"✗ Error analyzing posts: {str(e)}")
            return {
                'engagement_rate': 'N/A',
                'last_post_link': '',
                'sponsorship_links': '',
                'category': '',
                'niche': '',
                'days_since_last_post': 0
            }
    
    def categorize_from_hashtags(self, hashtags):
        """Determine category and niche from hashtags"""
        categories = {
            'Food': ['food', 'foodie', 'cooking', 'recipe', 'chef', 'restaurant'],
            'Travel': ['travel', 'wanderlust', 'adventure', 'explore', 'vacation'],
            'Fashion': ['fashion', 'style', 'ootd', 'outfit', 'clothing'],
            'Fitness': ['fitness', 'gym', 'workout', 'health', 'bodybuilding'],
            'Beauty': ['beauty', 'makeup', 'skincare', 'cosmetics'],
            'Tech': ['tech', 'technology', 'gadget', 'coding', 'programming'],
            'Lifestyle': ['lifestyle', 'daily', 'life', 'vlog']
        }
        
        hashtag_text = ' '.join(hashtags).lower()
        
        for category, keywords in categories.items():
            if any(keyword in hashtag_text for keyword in keywords):
                return category, ', '.join(set([h for h in hashtags[:5]]))
        
        return 'General', ', '.join(set([h for h in hashtags[:5]]))
    
    def filter_by_followers(self, profiles, min_followers, max_followers=None):
        """Filter profiles by follower count"""
        filtered = []
        
        for profile_url in profiles:
            try:
                followers = self.get_follower_count(profile_url)
                
                if max_followers:
                    if min_followers <= followers <= max_followers:
                        filtered.append(profile_url)
                else:
                    if followers >= min_followers:
                        filtered.append(profile_url)
                
                print(f"Profile: {profile_url} - Followers: {followers}")
                
            except Exception as e:
                continue
        
        return filtered
    
    def save_to_csv(self, data, filename='instagram_influencers.csv'):
        """Save scraped data to CSV"""
        try:
            headers = [
                'Platform', 'Country', 'Language', 'Category', 'Niche', 
                'Name', 'Username', 'Profile URL', 'Followers', 
                'Engagement Rate', 'Email or Contact Link', 'Biography', 
                'Last Post Link', 'Sponsorship / Product Placement Links', 
                'Active / Inactive'
            ]
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(data)
            
            print(f"✓ Data saved to {filename}")
            return True
            
        except Exception as e:
            print(f"✗ Error saving CSV: {str(e)}")
            return False
    
    def run(self, search_query, min_followers, max_followers=None, max_profiles=10):
        """Main execution method"""
        try:
            print("Starting Instagram Scraper...")
            
            # Setup and login
            self.setup_driver()
            if not self.login():
                return False
            
            # Search
            print(f"Searching for: {search_query}")
            self.search_hashtag(search_query)
            
            # Collect profiles
            print("Collecting profile URLs...")
            profile_urls = self.get_profile_urls_from_posts(max_posts=50)
            
            # Filter by followers
            print(f"Filtering profiles with {min_followers}+ followers...")
            filtered_profiles = self.filter_by_followers(profile_urls, min_followers, max_followers)
            
            # Scrape profiles
            print(f"Scraping {len(filtered_profiles[:max_profiles])} profiles...")
            scraped_data = []
            
            for profile_url in filtered_profiles[:max_profiles]:
                print(f"Scraping: {profile_url}")
                profile_data = self.scrape_profile(profile_url)
                
                if profile_data:
                    scraped_data.append(profile_data)
                    print(f"✓ Scraped: {profile_data['Username']} ({profile_data['Followers']} followers)")
                
                time.sleep(2)
            
            # Save to CSV
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'instagram_influencers_{search_query.replace(" ", "_")}_{timestamp}.csv'
            self.save_to_csv(scraped_data, filename)
            
            print(f"\n✓ Scraping complete! Found {len(scraped_data)} profiles")
            return True
            
        except Exception as e:
            print(f"✗ Error in main execution: {str(e)}")
            return False
        
        finally:
            if self.driver:
                self.driver.quit()


if __name__ == "__main__":
    # Configuration
    INSTAGRAM_USERNAME = "your_instagram_username"
    INSTAGRAM_PASSWORD = "your_instagram_password"
    
    SEARCH_QUERY = "food vlog"  # Search query
    MIN_FOLLOWERS = 10000  # Minimum followers
    MAX_FOLLOWERS = None  # Maximum followers (None for no limit)
    MAX_PROFILES = 20  # Number of profiles to scrape
    
    # Run scraper
    scraper = InstagramScraper(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD)
    scraper.run(SEARCH_QUERY, MIN_FOLLOWERS, MAX_FOLLOWERS, MAX_PROFILES)
