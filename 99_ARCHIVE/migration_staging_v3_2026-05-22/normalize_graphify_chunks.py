#!/usr/bin/env python3
import json
import glob
import os

CHUNK_DIR = "graphify-out"

def normalize_chunk(filepath):
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    if isinstance(data, dict) and 'nodes' in data and 'edges' in data:
        data.setdefault('hyperedges', [])
        data.setdefault('input_tokens', 0)
        data.setdefault('output_tokens', 0)
        return data
    
    if isinstance(data, dict) and 'entities' in data and 'relationships' in data:
        return {
            'nodes': data.get('entities', []),
            'edges': data.get('relationships', []),
            'hyperedges': data.get('hyperedges', []),
            'input_tokens': data.get('input_tokens', 0),
            'output_tokens': data.get('output_tokens', 0)
        }
    
    if isinstance(data, list):
        return {'nodes': [], 'edges': [], 'hyperedges': [], 'input_tokens': 0, 'output_tokens': 0}
    
    return {'nodes': [], 'edges': [], 'hyperedges': [], 'input_tokens': 0, 'output_tokens': 0}

def main():
    chunk_files = sorted(glob.glob(os.path.join(CHUNK_DIR, ".graphify_chunk_*.json")))
    print(f"Found {len(chunk_files)} chunk files")
    
    stats = {'normalized': 0, 'already_ok': 0, 'empty': 0}
    
    for filepath in chunk_files:
        filename = os.path.basename(filepath)
        normalized = normalize_chunk(filepath)
        
        with open(filepath, 'r') as f:
            original = json.load(f)
        
        is_already_ok = (isinstance(original, dict) and 
                        'nodes' in original and 'edges' in original and
                        'hyperedges' in original)
        
        if is_already_ok:
            stats['already_ok'] += 1
        elif normalized['nodes'] or normalized['edges']:
            stats['normalized'] += 1
        else:
            stats['empty'] += 1
        
        with open(filepath, 'w') as f:
            json.dump(normalized, f, indent=2)
    
    print(f"Stats: {stats}")

if __name__ == "__main__":
    main()
