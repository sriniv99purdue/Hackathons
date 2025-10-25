"""
Nemotron Reward Model Scoring Module
Uses NVIDIA Nemotron-Reward for evaluating tagline quality
"""

import os
from openai import OpenAI


def generate_tagline_variants(base_tagline, api_key=None):
    """
    Generate 3 tagline variants for scoring

    Args:
        base_tagline (str): Original tagline
        api_key (str): OpenRouter API key

    Returns:
        list: Three tagline variants
    """
    if not api_key:
        api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        return [base_tagline, base_tagline, base_tagline]

    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )

        prompt = f"""Generate 2 alternative versions of this tagline, making them more impactful and memorable:

Original: {base_tagline}

Return only 2 alternative taglines, one per line, without numbering or explanations."""

        response = client.chat.completions.create(
            model="nvidia/llama-3.1-nemotron-70b-instruct",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.9,
            max_tokens=100
        )

        content = response.choices[0].message.content.strip()
        variants = [line.strip() for line in content.split('\n') if line.strip()]

        # Ensure we have exactly 3 variants (original + 2 new)
        all_variants = [base_tagline] + variants[:2]
        while len(all_variants) < 3:
            all_variants.append(base_tagline)

        return all_variants[:3]

    except Exception as e:
        print(f"Variant generation failed: {e}")
        return [base_tagline, base_tagline, base_tagline]


def score_taglines(taglines, context, api_key=None):
    """
    Score taglines using Nemotron-style evaluation

    Note: Since OpenRouter may not have direct access to Nemotron-Reward model,
    we'll use Nemotron-Instruct to evaluate quality on multiple criteria.

    Args:
        taglines (list): List of tagline candidates
        context (str): Project context for evaluation
        api_key (str): OpenRouter API key

    Returns:
        dict: {"success": bool, "scores": list, "best": str, "error": str}
    """
    if not api_key:
        api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        return {
            "success": False,
            "scores": [],
            "best": taglines[0] if taglines else "",
            "error": "API key not provided"
        }

    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )

        scores = []

        for tagline in taglines:
            prompt = f"""Evaluate this tagline for a tech project on a scale of 0-10.

Project Context: {context[:500]}

Tagline: "{tagline}"

Evaluate on these criteria:
1. Clarity (is it easy to understand?)
2. Impact (is it memorable and compelling?)
3. Relevance (does it match the project?)
4. Brevity (is it concise?)

Return ONLY a single number from 0-10 representing the overall quality score.
Do not include any explanation, just the number."""

            response = client.chat.completions.create(
                model="nvidia/llama-3.1-nemotron-70b-instruct",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=10
            )

            score_text = response.choices[0].message.content.strip()

            # Extract number from response
            try:
                score = float(score_text.split()[0])
                score = max(0, min(10, score))  # Clamp to 0-10
            except:
                score = 5.0  # Default neutral score

            scores.append({
                "tagline": tagline,
                "score": score
            })

        # Find best tagline
        best_tagline = max(scores, key=lambda x: x["score"])

        return {
            "success": True,
            "scores": scores,
            "best": best_tagline["tagline"],
            "error": ""
        }

    except Exception as e:
        return {
            "success": False,
            "scores": [],
            "best": taglines[0] if taglines else "",
            "error": f"Scoring failed: {str(e)}"
        }
