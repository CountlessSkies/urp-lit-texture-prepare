import os
import numpy as np
from PIL import Image

def pack_orm_to_urp(orm_path, output_dir, output_prefix=None, export_ao=True):
    """
    Packs a standard ORM (Occlusion, Roughness, Metallic) texture into Unity URP Lit format.
    
    ORM format:
    - Red channel: Ambient Occlusion
    - Green channel: Roughness
    - Blue channel: Metallic
    
    URP Lit format:
    - Metallic Map (RGBA):
        - Red: Metallic
        - Green: 0 (or unused)
        - Blue: 0 (or unused)
        - Alpha: Smoothness (1.0 - Roughness)
    - Occlusion Map (Grayscale/RGB):
        - Green: Ambient Occlusion (Unity reads Green channel)
    """
    if not os.path.exists(orm_path):
        raise FileNotFoundError(f"ORM texture not found at {orm_path}")

    # Load ORM map
    img = Image.open(orm_path).convert("RGB")
    orm_data = np.array(img)

    # Extract channels
    ao = orm_data[:, :, 0]
    roughness = orm_data[:, :, 1]
    metallic = orm_data[:, :, 2]

    # Convert Roughness to Smoothness
    smoothness = 255 - roughness

    # Construct Unity Metallic/Smoothness Map
    # Shape: (height, width, 4) -> RGBA
    height, width = metallic.shape
    metallic_smoothness = np.zeros((height, width, 4), dtype=np.uint8)
    metallic_smoothness[:, :, 0] = metallic  # Red: Metallic
    # Green and Blue channels remain 0
    metallic_smoothness[:, :, 3] = smoothness  # Alpha: Smoothness

    # Setup output paths
    base_name = os.path.splitext(os.path.basename(orm_path))[0]
    if output_prefix:
        base_name = output_prefix
        
    os.makedirs(output_dir, exist_ok=True)
    
    metallic_out_path = os.path.join(output_dir, f"{base_name}_MetallicSmoothness.png")
    
    # Save Metallic Map
    out_metallic_img = Image.fromarray(metallic_smoothness, "RGBA")
    out_metallic_img.save(metallic_out_path)
    
    results = [metallic_out_path]

    # Save Occlusion Map if requested
    if export_ao:
        ao_out_path = os.path.join(output_dir, f"{base_name}_Occlusion.png")
        # Unity reads the Green channel for Occlusion, but it's best to save as RGB with AO in G
        # or standard grayscale. Standard grayscale (L) is fine since Green will equal R/B anyway.
        out_ao_img = Image.fromarray(ao, "L")
        out_ao_img.save(ao_out_path)
        results.append(ao_out_path)

    return results

def pack_individual_maps_to_urp(metallic_path, roughness_path, ao_path, output_dir, base_name="Packed_URP"):
    """
    Packs separate Metallic, Roughness, and AO maps into Unity URP Lit format.
    """
    # Load and find dimensions from any available map
    ref_img = None
    for p in [metallic_path, roughness_path, ao_path]:
        if p and os.path.exists(p):
            ref_img = Image.open(p)
            break
            
    if ref_img is None:
        raise ValueError("At least one texture map path must be provided and valid.")
        
    width, height = ref_img.size

    # Initialize defaults
    metallic = np.zeros((height, width), dtype=np.uint8)
    smoothness = np.ones((height, width), dtype=np.uint8) * 255  # Default fully smooth (Roughness = 0)
    ao = np.ones((height, width), dtype=np.uint8) * 255  # Default no AO

    # Read Metallic
    if metallic_path and os.path.exists(metallic_path):
        m_img = Image.open(metallic_path).convert("L").resize((width, height), Image.Resampling.LANCZOS)
        metallic = np.array(m_img)

    # Read Roughness (and convert to Smoothness)
    if roughness_path and os.path.exists(roughness_path):
        r_img = Image.open(roughness_path).convert("L").resize((width, height), Image.Resampling.LANCZOS)
        smoothness = 255 - np.array(r_img)

    # Read AO
    if ao_path and os.path.exists(ao_path):
        ao_img = Image.open(ao_path).convert("L").resize((width, height), Image.Resampling.LANCZOS)
        ao = np.array(ao_img)

    # Pack Metallic Map (R: Metallic, A: Smoothness)
    metallic_smoothness = np.zeros((height, width, 4), dtype=np.uint8)
    metallic_smoothness[:, :, 0] = metallic
    metallic_smoothness[:, :, 3] = smoothness

    os.makedirs(output_dir, exist_ok=True)
    
    metallic_out_path = os.path.join(output_dir, f"{base_name}_MetallicSmoothness.png")
    out_metallic_img = Image.fromarray(metallic_smoothness, "RGBA")
    out_metallic_img.save(metallic_out_path)
    
    results = [metallic_out_path]

    if ao_path and os.path.exists(ao_path):
        ao_out_path = os.path.join(output_dir, f"{base_name}_Occlusion.png")
        out_ao_img = Image.fromarray(ao, "L")
        out_ao_img.save(ao_out_path)
        results.append(ao_out_path)

    return results

def pack_albedo_opacity(albedo_path, opacity_path, output_dir, output_prefix=None):
    """
    Packs Albedo (RGB) and Opacity (Grayscale) into Unity URP Lit Base Map format (RGBA).
    
    If opacity_path is not provided, exports albedo as-is or as RGBA with full alpha.
    """
    if not albedo_path or not os.path.exists(albedo_path):
        raise ValueError("Albedo texture path must be provided and valid.")
        
    albedo_img = Image.open(albedo_path).convert("RGB")
    albedo_data = np.array(albedo_img)
    height, width, _ = albedo_data.shape
    
    # Initialize alpha channel with 255 (opaque)
    alpha = np.ones((height, width), dtype=np.uint8) * 255
    
    if opacity_path and os.path.exists(opacity_path):
        opacity_img = Image.open(opacity_path).convert("L").resize((width, height), Image.Resampling.LANCZOS)
        alpha = np.array(opacity_img)
        
    # Combine RGB and Alpha
    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[:, :, 0:3] = albedo_data
    rgba[:, :, 3] = alpha
    
    base_name = os.path.splitext(os.path.basename(albedo_path))[0]
    if output_prefix:
        base_name = output_prefix
        
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, f"{base_name}_BaseMap.png")
    
    out_img = Image.fromarray(rgba, "RGBA")
    out_img.save(out_path)
    
    return out_path

def scan_folder_for_textures(folder_path, suffixes=None):
    """
    Scans a folder and groups texture files by asset names based on naming suffixes.
    
    suffixes: dict containing lists of patterns
    
    Returns:
        dict: {
            'asset_name': {
                'mode': 'orm' or 'separate',
                'orm_path': str or None,
                'metallic_path': str or None,
                'roughness_path': str or None,
                'ao_path': str or None,
                'albedo_path': str or None,
                'opacity_path': str or None
            }
        }
    """
    if suffixes is None:
        suffixes = {
            'orm': ['_orm', '_packed', '_occlusionroughnessmetallic'],
            'metallic': ['_metallic', '_metalness', '_metal', '_m'],
            'roughness': ['_roughness', '_rough', '_r'],
            'ao': ['_ao', '_occlusion', '_ambientocclusion'],
            'albedo': ['_albedo', '_basecolor', '_color', '_diffuse', '_d', '_c'],
            'opacity': ['_opacity', '_alpha', '_transparency', '_trans', '_o', '_a']
        }
        
    supported_extensions = ('.png', '.tga', '.jpg', '.jpeg', '.tif', '.tiff')
    assets = {}

    if not os.path.exists(folder_path):
        return assets

    for filename in os.listdir(folder_path):
        file_lower = filename.lower()
        if not file_lower.endswith(supported_extensions):
            continue
            
        full_path = os.path.join(folder_path, filename)
        name_without_ext, ext = os.path.splitext(filename)
        name_lower = name_without_ext.lower()
        
        matched = False
        
        # Check ORM
        for s in suffixes.get('orm', []):
            if name_lower.endswith(s.lower()):
                base_name = name_without_ext[:-len(s)]
                if base_name not in assets:
                    assets[base_name] = {
                        'mode': 'orm', 'orm_path': None, 'metallic_path': None, 
                        'roughness_path': None, 'ao_path': None, 'albedo_path': None, 'opacity_path': None
                    }
                assets[base_name]['orm_path'] = full_path
                assets[base_name]['mode'] = 'orm'
                matched = True
                break
                
        if matched:
            continue
            
        # Check Metallic
        for s in suffixes.get('metallic', []):
            if name_lower.endswith(s.lower()):
                base_name = name_without_ext[:-len(s)]
                if base_name not in assets:
                    assets[base_name] = {
                        'mode': 'separate', 'orm_path': None, 'metallic_path': None, 
                        'roughness_path': None, 'ao_path': None, 'albedo_path': None, 'opacity_path': None
                    }
                assets[base_name]['metallic_path'] = full_path
                matched = True
                break
                
        # Check Roughness
        for s in suffixes.get('roughness', []):
            if name_lower.endswith(s.lower()):
                base_name = name_without_ext[:-len(s)]
                if base_name not in assets:
                    assets[base_name] = {
                        'mode': 'separate', 'orm_path': None, 'metallic_path': None, 
                        'roughness_path': None, 'ao_path': None, 'albedo_path': None, 'opacity_path': None
                    }
                assets[base_name]['roughness_path'] = full_path
                matched = True
                break
                
        # Check AO
        for s in suffixes.get('ao', []):
            if name_lower.endswith(s.lower()):
                base_name = name_without_ext[:-len(s)]
                if base_name not in assets:
                    assets[base_name] = {
                        'mode': 'separate', 'orm_path': None, 'metallic_path': None, 
                        'roughness_path': None, 'ao_path': None, 'albedo_path': None, 'opacity_path': None
                    }
                assets[base_name]['ao_path'] = full_path
                matched = True
                break

        # Check Albedo
        for s in suffixes.get('albedo', []):
            if name_lower.endswith(s.lower()):
                base_name = name_without_ext[:-len(s)]
                if base_name not in assets:
                    assets[base_name] = {
                        'mode': 'separate', 'orm_path': None, 'metallic_path': None, 
                        'roughness_path': None, 'ao_path': None, 'albedo_path': None, 'opacity_path': None
                    }
                assets[base_name]['albedo_path'] = full_path
                matched = True
                break

        # Check Opacity
        for s in suffixes.get('opacity', []):
            if name_lower.endswith(s.lower()):
                base_name = name_without_ext[:-len(s)]
                if base_name not in assets:
                    assets[base_name] = {
                        'mode': 'separate', 'orm_path': None, 'metallic_path': None, 
                        'roughness_path': None, 'ao_path': None, 'albedo_path': None, 'opacity_path': None
                    }
                assets[base_name]['opacity_path'] = full_path
                matched = True
                break

    # Clean up empty assets or normalize mode
    for base_name in list(assets.keys()):
        asset = assets[base_name]
        if asset['orm_path']:
            asset['mode'] = 'orm'
        else:
            asset['mode'] = 'separate'
            if not any([
                asset['metallic_path'], asset['roughness_path'], asset['ao_path'],
                asset['albedo_path'], asset['opacity_path']
            ]):
                del assets[base_name]
                
    return assets


