#!/usr/bin/env python3
"""
Index management CLI tool
Provides utilities for managing Pinecone indexes
"""

import argparse
import sys
import os
import json

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src import Config
from src.index_manager import IndexManager

def main():
    parser = argparse.ArgumentParser(description='Manage Pinecone indexes')
    parser.add_argument('--action', required=True,
                       choices=['list', 'create', 'delete', 'info', 'stats', 'health', 'backup', 'optimize', 'summary'],
                       help='Action to perform')
    parser.add_argument('--name', type=str, help='Index name (uses config default if not specified)')
    parser.add_argument('--dimension', type=int, help='Vector dimension for create action')
    parser.add_argument('--force', action='store_true', help='Force recreate for create action')
    parser.add_argument('--output', type=str, help='Output file for backup action')

    args = parser.parse_args()

    # Load configuration
    config = Config()
    if not config.validate():
        print("❌ Configuration validation failed")
        missing = config.get_missing_fields()
        print(f"Missing fields: {', '.join(missing)}")
        sys.exit(1)

    # Initialize manager
    manager = IndexManager(config)

    # Execute action
    if args.action == 'list':
        print("📋 Available Indexes:")
        indexes = manager.list_indexes()
        if indexes:
            for idx in indexes:
                status = "✅" if idx == config.pinecone_index_name else "  "
                print(f"   {status} {idx}")
        else:
            print("   No indexes found")

    elif args.action == 'create':
        success = manager.create_index_with_schema(
            name=args.name,
            dimension=args.dimension,
            force_recreate=args.force
        )
        sys.exit(0 if success else 1)

    elif args.action == 'delete':
        if not args.name:
            print("❌ --name required for delete action")
            sys.exit(1)

        confirm = input(f"⚠️  Are you sure you want to delete index '{args.name}'? (yes/no): ")
        if confirm.lower() == 'yes':
            success = manager.delete_index(args.name)
            sys.exit(0 if success else 1)
        else:
            print("❌ Delete cancelled")
            sys.exit(1)

    elif args.action == 'info':
        info = manager.get_index_info(args.name)
        if info:
            print("📋 Index Information:")
            print(json.dumps(info, indent=2, default=str))
        else:
            print("❌ Index not found or error retrieving info")
            sys.exit(1)

    elif args.action == 'stats':
        stats = manager.get_index_stats(args.name)
        print("📊 Index Statistics:")
        print(json.dumps(stats, indent=2, default=str))

    elif args.action == 'health':
        health = manager.validate_index_health(args.name)
        status_icon = "✅" if health["healthy"] else "❌"
        print(f"{status_icon} Health Check Results:")
        print(json.dumps(health, indent=2, default=str))
        sys.exit(0 if health["healthy"] else 1)

    elif args.action == 'backup':
        success = manager.backup_index_data(
            name=args.name,
            output_file=args.output
        )
        sys.exit(0 if success else 1)

    elif args.action == 'optimize':
        success = manager.optimize_index(args.name)
        sys.exit(0 if success else 1)

    elif args.action == 'summary':
        manager.display_index_summary(args.name)

if __name__ == "__main__":
    main()