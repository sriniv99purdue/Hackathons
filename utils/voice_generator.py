"""
Voice Generation Module
Uses ElevenLabs API for text-to-speech narration
"""

import os
import requests


def generate_voice_narration(text, output_path="narration.mp3", api_key=None, voice_id="21m00Tcm4TlvDq8ikWAM"):
    """
    Generate voice narration using ElevenLabs API

    Args:
        text (str): Text to convert to speech
        output_path (str): Output audio file path
        api_key (str): ElevenLabs API key
        voice_id (str): Voice ID (default is "Rachel" - a clear, professional voice)

    Returns:
        dict: {"success": bool, "path": str, "error": str}
    """
    if not api_key:
        api_key = os.getenv("ELEVENLABS_API_KEY")

    if not api_key:
        return {
            "success": False,
            "path": "",
            "error": "ElevenLabs API key not provided"
        }

    try:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": api_key
        }

        data = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }

        response = requests.post(url, json=data, headers=headers, timeout=30)

        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                f.write(response.content)

            return {
                "success": True,
                "path": output_path,
                "error": ""
            }
        else:
            return {
                "success": False,
                "path": "",
                "error": f"ElevenLabs API error: {response.status_code} - {response.text}"
            }

    except Exception as e:
        return {
            "success": False,
            "path": "",
            "error": f"Voice generation failed: {str(e)}"
        }


def generate_multi_segment_audio(segments, output_dir="audio", api_key=None):
    """
    Generate audio for multiple segments

    Args:
        segments (list): List of text segments
        output_dir (str): Output directory for audio files
        api_key (str): ElevenLabs API key

    Returns:
        dict: {"success": bool, "paths": list, "error": str}
    """
    import os

    try:
        os.makedirs(output_dir, exist_ok=True)
        paths = []

        for i, segment in enumerate(segments):
            output_path = os.path.join(output_dir, f"segment_{i+1}.mp3")
            result = generate_voice_narration(segment, output_path, api_key)

            if not result["success"]:
                return {
                    "success": False,
                    "paths": [],
                    "error": f"Failed to generate audio for segment {i+1}: {result['error']}"
                }

            paths.append(output_path)

        return {
            "success": True,
            "paths": paths,
            "error": ""
        }

    except Exception as e:
        return {
            "success": False,
            "paths": [],
            "error": f"Multi-segment audio generation failed: {str(e)}"
        }


def combine_segments_to_full_narration(segment_paths, output_path="full_narration.mp3"):
    """
    Combine multiple audio segments into one file

    Args:
        segment_paths (list): List of audio file paths
        output_path (str): Output combined audio file

    Returns:
        dict: {"success": bool, "path": str, "error": str}
    """
    try:
        from pydub import AudioSegment

        # Load and combine all segments
        combined = AudioSegment.empty()

        for path in segment_paths:
            audio = AudioSegment.from_mp3(path)
            combined += audio
            # Add small pause between segments
            combined += AudioSegment.silent(duration=500)  # 500ms pause

        # Export combined audio
        combined.export(output_path, format="mp3")

        return {
            "success": True,
            "path": output_path,
            "error": ""
        }

    except ImportError:
        # If pydub is not available, just use the first segment
        return {
            "success": False,
            "path": segment_paths[0] if segment_paths else "",
            "error": "pydub not installed - cannot combine segments"
        }
    except Exception as e:
        return {
            "success": False,
            "path": "",
            "error": f"Audio combination failed: {str(e)}"
        }
