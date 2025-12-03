#!/usr/bin/env python3
"""
Shared rendering utilities for generating ASCII art images
"""
import os
import sys
from typing import List, Dict
from PIL import Image, ImageDraw, ImageFont

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import FONTS_DIR


class ASCIIImageRenderer:
    """Render ASCII art to images"""
    
    def __init__(self, font_size: int = 16):
        self.font_size = font_size
        self.font = self._load_font()
        self._measure_char_size()
    
    def _load_font(self):
        """Load the best available monospace font"""
        font_paths = [
            os.path.join(FONTS_DIR, "CascadiaMono.ttf"),
            os.path.join(FONTS_DIR, "CascadiaCode.ttf"),
            os.path.join(FONTS_DIR, "DejaVuSansMono.ttf"),
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    font = ImageFont.truetype(font_path, self.font_size)
                    print(f"Using font: {os.path.basename(font_path)}")
                    return font
                except:
                    continue
        
        print("Warning: Using default font")
        return ImageFont.load_default()
    
    def _measure_char_size(self):
        """Measure character dimensions"""
        temp_img = Image.new("RGB", (200, 200), color="white")
        draw = ImageDraw.Draw(temp_img)
        
        bbox = draw.textbbox((0, 0), "M", font=self.font)
        self.char_width = bbox[2] - bbox[0]
        self.char_height = bbox[3] - bbox[1]
        
        bbox_line = draw.textbbox((0, 0), "M\nM", font=self.font)
        line_height = bbox_line[3] - bbox_line[1]
        self.line_spacing = line_height - self.char_height
    
    def render_lines(self, lines: List[str], padding: int = 20) -> Image.Image:
        """Render ASCII lines to image"""
        if not lines:
            return Image.new("RGB", (100, 100), color="white")
        
        # Calculate image size
        max_line_length = max(len(line) for line in lines) if lines else 0
        num_lines = len(lines)
        
        fixed_line_height = self.char_height + 4
        
        img_width = max_line_length * self.char_width + 2 * padding
        img_height = num_lines * fixed_line_height + 2 * padding
        
        # Create image
        img = Image.new("RGB", (img_width, img_height), color="white")
        draw = ImageDraw.Draw(img)
        
        # Draw character by character for perfect alignment
        y = padding
        for line in lines:
            x = padding
            for char in line:
                if char != " " and char.strip():
                    draw.text((x, y), char, fill="black", font=self.font)
                x += self.char_width
            y += fixed_line_height
        
        return img


def save_ascii_image(ascii_lines: List[str], output_path: str, font_size: int = 16):
    """
    Utility function to save ASCII art as image
    
    Args:
        ascii_lines: List of ASCII art lines
        output_path: Path to save the PNG image
        font_size: Font size for rendering
    """
    renderer = ASCIIImageRenderer(font_size=font_size)
    img = renderer.render_lines(ascii_lines)
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    img.save(output_path)

