#!/usr/bin/env python3
"""Main entry point for the digest pipeline."""

import sys
from pathlib import Path
from src.pipeline import DigestPipeline


def main():
    """Run the digest pipeline."""
    config_path = "config/config.yaml"
    
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
    
    try:
        pipeline = DigestPipeline(config_path)
        results = pipeline.run()
        
        print("\n" + "="*50)
        print("Pipeline Results:")
        print("="*50)
        print(f"Articles processed: {results['articles_count']}")
        print(f"Digest: {results['digest']}")
        print(f"Script: {results['script']}")
        if results['audio']:
            print(f"Audio: {results['audio']}")
        
        return 0
    except Exception as e:
        print(f"Error running pipeline: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

