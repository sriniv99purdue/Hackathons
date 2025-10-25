"""
Nemotron Summarization Module
Uses NVIDIA Nemotron models via OpenRouter API for project summarization
"""

import json
import os
from openai import OpenAI


def generate_summary(readme_text, api_key=None):
    """
    Generate project summary using NVIDIA Nemotron-Instruct model

    Args:
        readme_text (str): README content
        api_key (str): OpenRouter API key (optional, can use env var)

    Returns:
        dict: {"success": bool, "data": dict, "error": str}
    """
    if not api_key:
        api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        return {
            "success": False,
            "data": {},
            "error": "OpenRouter API key not provided"
        }

    try:
        # Initialize OpenAI client with OpenRouter base URL
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )

        # Create the summarization prompt
        system_prompt = """You are an expert startup storyteller and pitch expert.
Your job is to analyze project documentation and create compelling, concise summaries
that clearly communicate the value proposition."""

        user_prompt = f"""Analyze the following project documentation and create a comprehensive summary.

Project Documentation:
{readme_text[:4000]}

Return your response as a valid JSON object with the following structure:
{{
  "title": "Project Name or Title",
  "elevator": "A compelling 30-second elevator pitch (2-3 sentences max)",
  "bullets": [
    "Problem: Describe the problem being solved",
    "Innovation: Explain the key innovation or unique approach",
    "Demo: Brief description of what the product does and how it works"
  ],
  "tagline": "A punchy one-line headline for the slide (max 10 words)"
}}

Make sure the output is valid JSON that can be parsed."""

        # Call the API
        response = client.chat.completions.create(
            model="nvidia/llama-3.1-nemotron-70b-instruct",  # Using Nemotron model
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )

        # Extract and parse response
        content = response.choices[0].message.content.strip()

        # Try to extract JSON if wrapped in markdown code blocks
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        # Parse JSON
        summary_data = json.loads(content)

        # Validate required fields
        required_fields = ["title", "elevator", "bullets", "tagline"]
        for field in required_fields:
            if field not in summary_data:
                return {
                    "success": False,
                    "data": {},
                    "error": f"Missing required field: {field}"
                }

        return {
            "success": True,
            "data": summary_data,
            "error": ""
        }

    except json.JSONDecodeError as e:
        return {
            "success": False,
            "data": {},
            "error": f"Failed to parse JSON response: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "data": {},
            "error": f"Summarization failed: {str(e)}"
        }


def generate_demo_script(summary_data, api_key=None):
    """
    Generate a 6-segment script for 60-second demo video

    Args:
        summary_data (dict): Summary data from generate_summary
        api_key (str): OpenRouter API key

    Returns:
        dict: {"success": bool, "segments": list, "error": str}
    """
    if not api_key:
        api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        return {
            "success": False,
            "segments": [],
            "error": "OpenRouter API key not provided"
        }

    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )

        system_prompt = """You are a professional demo video scriptwriter.
Create engaging, clear narration scripts for 60-second product demos."""

        user_prompt = f"""Create a 6-segment narration script for a 60-second demo video.
Each segment should be approximately 10 seconds of speaking time (about 25-30 words).

Project Information:
Title: {summary_data.get('title', 'Unknown Project')}
Elevator Pitch: {summary_data.get('elevator', '')}
Key Points: {', '.join(summary_data.get('bullets', []))}
Tagline: {summary_data.get('tagline', '')}

Return your response as a valid JSON array of 6 strings, each containing one segment.
Example format:
["Segment 1 text here...", "Segment 2 text here...", ...]

The segments should flow naturally and cover:
1. Hook/Introduction
2. Problem statement
3. Solution overview
4. Key innovation
5. How it works
6. Call to action/Conclusion"""

        response = client.chat.completions.create(
            model="nvidia/llama-3.1-nemotron-70b-instruct",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800
        )

        content = response.choices[0].message.content.strip()

        # Try to extract JSON if wrapped in markdown code blocks
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        segments = json.loads(content)

        if not isinstance(segments, list) or len(segments) != 6:
            return {
                "success": False,
                "segments": [],
                "error": "Script must contain exactly 6 segments"
            }

        return {
            "success": True,
            "segments": segments,
            "error": ""
        }

    except Exception as e:
        return {
            "success": False,
            "segments": [],
            "error": f"Script generation failed: {str(e)}"
        }
