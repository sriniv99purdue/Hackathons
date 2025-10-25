"""
Slide Generator Module
Creates presentation slide images using Pillow
"""

from PIL import Image, ImageDraw, ImageFont
import textwrap


def create_slide(summary_data, output_path="slide.png"):
    """
    Generate a branded slide PNG from summary data

    Args:
        summary_data (dict): Summary data with title, bullets, tagline
        output_path (str): Output file path

    Returns:
        dict: {"success": bool, "path": str, "error": str}
    """
    try:
        # Slide dimensions (720p)
        width = 1280
        height = 720

        # Create image with gradient background
        image = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(image)

        # Create gradient background (dark blue to lighter blue)
        for y in range(height):
            # Gradient from dark to light
            r = int(10 + (y / height) * 40)
            g = int(25 + (y / height) * 60)
            b = int(47 + (y / height) * 80)
            draw.rectangle([(0, y), (width, y + 1)], fill=(r, g, b))

        # Try to use default fonts, fallback to basic if not available
        try:
            title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 56)
            bullet_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
            tagline_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 38)
        except:
            # Fallback to default font
            title_font = ImageFont.load_default()
            bullet_font = ImageFont.load_default()
            tagline_font = ImageFont.load_default()

        # Extract data
        title = summary_data.get('title', 'Project Title')
        bullets = summary_data.get('bullets', [])
        tagline = summary_data.get('tagline', '')

        # Title at top (with padding)
        title_y = 60

        # Wrap title if too long
        max_title_width = 50
        if len(title) > max_title_width:
            title_lines = textwrap.wrap(title, width=max_title_width)
        else:
            title_lines = [title]

        # Draw title
        current_y = title_y
        for line in title_lines:
            # Calculate text bbox for centering
            bbox = draw.textbbox((0, 0), line, font=title_font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2

            # Draw text with shadow for better visibility
            draw.text((x + 2, current_y + 2), line, fill=(0, 0, 0, 128), font=title_font)
            draw.text((x, current_y), line, fill=(255, 255, 255), font=title_font)
            current_y += 70

        # Draw bullets in the middle
        bullet_y_start = current_y + 40
        bullet_spacing = 100
        current_y = bullet_y_start

        for i, bullet in enumerate(bullets[:3]):  # Max 3 bullets
            # Wrap bullet text
            wrapped_bullet = textwrap.wrap(bullet, width=60)

            for line in wrapped_bullet:
                # Add bullet point
                if line == wrapped_bullet[0]:
                    text = f"• {line}"
                else:
                    text = f"  {line}"

                # Draw with shadow
                draw.text((102, current_y + 2), text, fill=(0, 0, 0, 128), font=bullet_font)
                draw.text((100, current_y), text, fill=(255, 255, 255), font=bullet_font)
                current_y += 40

            current_y += bullet_spacing - 40  # Add spacing between bullets

        # Tagline at bottom
        tagline_y = height - 100

        # Wrap tagline if needed
        wrapped_tagline = textwrap.wrap(tagline, width=70)

        for i, line in enumerate(wrapped_tagline[:2]):  # Max 2 lines
            bbox = draw.textbbox((0, 0), line, font=tagline_font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2

            y_position = tagline_y + (i * 45)

            # Draw with shadow
            draw.text((x + 2, y_position + 2), line, fill=(0, 0, 0, 128), font=tagline_font)
            draw.text((x, y_position), line, fill=(76, 175, 80), font=tagline_font)

        # Add branding
        brand_text = "DemoBuddy"
        bbox = draw.textbbox((0, 0), brand_text, font=bullet_font)
        brand_width = bbox[2] - bbox[0]

        draw.text((width - brand_width - 30 + 1, height - 40 + 1),
                  brand_text, fill=(0, 0, 0, 128), font=bullet_font)
        draw.text((width - brand_width - 30, height - 40),
                  brand_text, fill=(150, 150, 150), font=bullet_font)

        # Save image
        image.save(output_path, quality=95)

        return {
            "success": True,
            "path": output_path,
            "error": ""
        }

    except Exception as e:
        return {
            "success": False,
            "path": "",
            "error": f"Slide generation failed: {str(e)}"
        }


def generate_multi_slide(segments, output_dir="slides"):
    """
    Generate multiple slides for video segments (stretch goal)

    Args:
        segments (list): List of script segments
        output_dir (str): Output directory for slides

    Returns:
        dict: {"success": bool, "paths": list, "error": str}
    """
    import os

    try:
        os.makedirs(output_dir, exist_ok=True)
        paths = []

        for i, segment in enumerate(segments):
            # Create simple slide for each segment
            width = 1280
            height = 720

            image = Image.new('RGB', (width, height), color=(15, 32, 57))
            draw = ImageDraw.Draw(image)

            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
            except:
                font = ImageFont.load_default()

            # Wrap text
            wrapped_text = textwrap.wrap(segment, width=50)

            # Calculate starting Y to center text
            line_height = 50
            total_height = len(wrapped_text) * line_height
            start_y = (height - total_height) // 2

            # Draw each line centered
            current_y = start_y
            for line in wrapped_text:
                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]
                x = (width - text_width) // 2

                draw.text((x, current_y), line, fill=(255, 255, 255), font=font)
                current_y += line_height

            # Save slide
            path = os.path.join(output_dir, f"slide_{i+1}.png")
            image.save(path, quality=95)
            paths.append(path)

        return {
            "success": True,
            "paths": paths,
            "error": ""
        }

    except Exception as e:
        return {
            "success": False,
            "paths": [],
            "error": f"Multi-slide generation failed: {str(e)}"
        }
