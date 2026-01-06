#!/usr/bin/env python3
"""
Generate AprilTag 36h11 textures for Unibots arena simulation.
Creates 24 tags (IDs 0-23) as PNG images for Gazebo textures.
Uses only standard library - no external dependencies.
"""

import os
import struct
import zlib


def create_png(width, height, pixels):
    """
    Create a PNG file from pixel data using only standard library.
    pixels: list of (r, g, b) tuples, row by row
    """
    def make_chunk(chunk_type, data):
        chunk = chunk_type + data
        crc = zlib.crc32(chunk) & 0xffffffff
        return struct.pack('>I', len(data)) + chunk + struct.pack('>I', crc)
    
    # PNG signature
    signature = b'\x89PNG\r\n\x1a\n'
    
    # IHDR chunk: 8-bit RGB (Color Type 2)
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr = make_chunk(b'IHDR', ihdr_data)
    
    # IDAT chunk (image data)
    raw_data = b''
    for y in range(height):
        raw_data += b'\x00'  # Filter type: None
        for x in range(width):
            r, g, b = pixels[y * width + x]
            raw_data += bytes([r, g, b])
    
    compressed = zlib.compress(raw_data)
    idat = make_chunk(b'IDAT', compressed)
    
    # IEND chunk
    iend = make_chunk(b'IEND', b'')
    
    return signature + ihdr + idat + iend


# Official tag36h11 bit patterns for IDs 0-23
TAG36H11_CODES = [
    0x0d7e00984b, 0x0dda664ca7, 0x0dc4a1c821, 0x0e17b470e9,
    0x0ef91d01b1, 0x0f429cdd73, 0x005da29225, 0x01106cba43,
    0x0223bed79d, 0x021f51213c, 0x033eb19ca6, 0x03f76eb0f8,
    0x0469a97414, 0x045dcfe0b0, 0x04a6465f72, 0x051801db96,
    0x05eb946b4e, 0x068a7cc2ec, 0x06f0ba2652, 0x078765559d,
    0x087b83d129, 0x086cc4a5c5, 0x08b64df90f, 0x09c577b611
]


def generate_apriltag_36h11(tag_id, size=400):
    """
    Generate an official AprilTag 36h11 pattern.
    Size 400x400 (40px per cell) for clean edges.
    """
    grid_size = 10
    cell_size = size // grid_size
    
    # Create the pattern grid (0=black, 1=white)
    pattern = [[1 for _ in range(grid_size)] for _ in range(grid_size)]
    
    # Black border (indices 1 and 8)
    for i in range(1, 9):
        for j in range(1, 9):
            if i == 1 or i == 8 or j == 1 or j == 8:
                pattern[i][j] = 0
    
    # Get the 36-bit code for this tag ID
    if tag_id < len(TAG36H11_CODES):
        code = TAG36H11_CODES[tag_id]
    else:
        code = 0
        
    # Fill the 6x6 data region (indices 2 to 7)
    for row in range(6):
        for col in range(6):
            bit_idx = 35 - (row * 6 + col)
            bit_val = (code >> bit_idx) & 1
            # 1 is white, 0 is black
            pattern[row + 2][col + 2] = bit_val
    
    # Convert grid to pixel array
    pixels = []
    for py in range(size):
        for px in range(size):
            gi = py // cell_size
            gj = px // cell_size
            gi = min(gi, grid_size - 1)
            gj = min(gj, grid_size - 1)
            
            if pattern[gi][gj] == 0:
                pixels.append((0, 0, 0))  # Pure Black
            else:
                pixels.append((255, 255, 255))  # Pure White
    
    return pixels, size, size


def main():
    # Output directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, '..', 'gazebo', 'models', 'arena', 
                              'materials', 'textures')
    output_dir = os.path.normpath(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Generating AprilTag 36h11 textures in: {output_dir}")
    
    # Generate tags 0-23
    for tag_id in range(24):
        pixels, width, height = generate_apriltag_36h11(tag_id, size=400)
        png_data = create_png(width, height, pixels)
        
        filename = f"tag36h11_{tag_id}.png"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'wb') as f:
            f.write(png_data)
        
        print(f"  Generated: {filename}")
    
    print(f"\nSuccessfully generated 24 AprilTag textures!")
    print(f"Tag IDs: 0-5 (North), 6-11 (East), 12-17 (South), 18-23 (West)")


if __name__ == '__main__':
    main()
