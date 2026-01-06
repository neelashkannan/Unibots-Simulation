#!/usr/bin/env python3
import os
import struct
import zlib
import math

def create_png(width, height, pixels):
    def make_chunk(chunk_type, data):
        chunk = chunk_type + data
        crc = zlib.crc32(chunk) & 0xffffffff
        return struct.pack('>I', len(data)) + chunk + struct.pack('>I', crc)
    
    signature = b'\x89PNG\r\n\x1a\n'
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0) # RGBA
    ihdr = make_chunk(b'IHDR', ihdr_data)
    
    raw_data = b''
    for y in range(height):
        raw_data += b'\x00'
        for x in range(width):
            idx = y * width + x
            r, g, b, a = pixels[idx]
            raw_data += bytes([r, g, b, a])
    
    compressed = zlib.compress(raw_data)
    idat = make_chunk(b'IDAT', compressed)
    iend = make_chunk(b'IEND', b'')
    
    return signature + ihdr + idat + iend

def generate_rounded_rect_track(width_mm, height_mm, line_width_mm, corner_radius_mm, ppi=2):
    """
    Generate a rounded rectangle track texture.
    ppi: pixels per mm (2 ppi = 2000x2000 for 1m, plenty for simulation)
    """
    width_px = int(width_mm * ppi)
    height_px = int(height_mm * ppi)
    lw_px = line_width_mm * ppi
    r_px = corner_radius_mm * ppi
    
    pixels = []
    
    # Half dimensions for distance calculations
    hw = width_px / 2
    hh = height_px / 2
    
    for y in range(height_px):
        for x in range(width_px):
            # Centered coordinates
            cx = x - hw
            cy = y - hh
            
            # Find distance to nearest point on the central path of the track
            # The path is a rounded rectangle with dimensions (width - lw, height - lw)
            # and corner radius (r - lw/2)
            
            # Inner path dimensions
            pw = (width_mm - line_width_mm) * ppi / 2
            ph = (height_mm - line_width_mm) * ppi / 2
            pr = (corner_radius_mm - line_width_mm/2) * ppi
            
            # Clamp to rectangle
            dx = max(abs(cx) - (pw - pr), 0)
            dy = max(abs(cy) - (ph - pr), 0)
            dist = math.sqrt(dx*dx + dy*dy)
            
            # Distance from center line
            d_from_path = abs(dist - pr) if (dx > 0 or dy > 0) else abs(max(abs(cx) - pw, abs(cy) - ph))
            
            # Simplified distance calculation for rounded rect path:
            # Distance to the "skeleton" of the rounded rectangle
            sx = max(abs(cx) - (pw - pr), 0)
            sy = max(abs(cy) - (ph - pr), 0)
            dist_to_corner_center = math.sqrt(sx*sx + sy*sy)
            
            # The "path" distance:
            path_dist = abs(dist_to_corner_center - pr)
            
            if path_dist < lw_px / 2:
                # Antialiasing
                edge = (lw_px / 2) - path_dist
                alpha = int(min(max(edge * 255, 0), 255))
                pixels.append((0, 0, 0, alpha)) # Black with alpha
            else:
                pixels.append((0, 0, 0, 0)) # Fully transparent
                
    return pixels, width_px, height_px

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, '..', 'gazebo', 'models', 'arena', 'materials', 'textures')
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Generating rounded track textures in: {output_dir}")
    
    # 800x350mm track, 19mm line width, 50mm corner radius
    pixels, w, h = generate_rounded_rect_track(800, 350, 19, 50, ppi=2)
    png_data = create_png(w, h, pixels)
    
    with open(os.path.join(output_dir, 'track_800x350.png'), 'wb') as f:
        f.write(png_data)
        
    print("Generated: track_800x350.png")

if __name__ == '__main__':
    main()
