"""
GitHub README Fetcher Module
Fetches README.md from GitHub repositories
"""

import requests
import re


def extract_github_info(url):
    """
    Extract owner and repo name from GitHub URL

    Args:
        url (str): GitHub repository URL

    Returns:
        tuple: (owner, repo_name) or (None, None) if invalid
    """
    # Match patterns like:
    # https://github.com/owner/repo
    # https://github.com/owner/repo.git
    # github.com/owner/repo
    pattern = r'github\.com[/:]([^/]+)/([^/\.]+)'
    match = re.search(pattern, url)

    if match:
        owner = match.group(1)
        repo = match.group(2)
        return owner, repo

    return None, None


def fetch_readme(github_url):
    """
    Fetch README.md content from a GitHub repository

    Args:
        github_url (str): GitHub repository URL

    Returns:
        dict: {"success": bool, "content": str, "error": str}
    """
    owner, repo = extract_github_info(github_url)

    if not owner or not repo:
        return {
            "success": False,
            "content": "",
            "error": "Invalid GitHub URL format"
        }

    # Try different README variations
    readme_variations = [
        f"https://raw.githubusercontent.com/{owner}/{repo}/main/README.md",
        f"https://raw.githubusercontent.com/{owner}/{repo}/master/README.md",
        f"https://raw.githubusercontent.com/{owner}/{repo}/main/readme.md",
        f"https://raw.githubusercontent.com/{owner}/{repo}/master/readme.md",
    ]

    for url in readme_variations:
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return {
                    "success": True,
                    "content": response.text,
                    "error": ""
                }
        except Exception as e:
            continue

    return {
        "success": False,
        "content": "",
        "error": f"Could not fetch README from {owner}/{repo}. Make sure the repository exists and has a README.md file."
    }


def clean_markdown(text):
    """
    Clean markdown text for processing

    Args:
        text (str): Raw markdown text

    Returns:
        str: Cleaned text
    """
    # Remove code blocks
    text = re.sub(r'```[\s\S]*?```', '', text)

    # Remove inline code
    text = re.sub(r'`[^`]*`', '', text)

    # Remove images
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)

    # Remove links but keep text
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)

    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)

    # Remove extra whitespace
    text = re.sub(r'\n\s*\n', '\n\n', text)
    text = text.strip()

    return text
