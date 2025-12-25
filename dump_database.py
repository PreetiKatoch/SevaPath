#!/usr/bin/env python
"""
Database Dump CLI Tool for NGO Donation Platform

Usage:
    python dump_database.py all                    # Dump all tables to JSON files
    python dump_database.py single                 # Dump all tables to single JSON
    python dump_database.py sql                    # Dump all tables to SQL
    python dump_database.py table donors           # Dump specific table
    python dump_database.py tables donors ngos     # Dump multiple tables
    python dump_database.py csv donors             # Dump table to CSV
"""
import sys
import argparse
from src.utils.database_dump import DatabaseDumper, dump_all_tables, dump_specific_tables
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


def main():
    parser = argparse.ArgumentParser(
        description='Database Dump Tool for NGO Donation Platform',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Dump all tables to separate JSON files
  python dump_database.py all

  # Dump all tables to single JSON file
  python dump_database.py single -o complete_dump.json

  # Dump all tables to SQL
  python dump_database.py sql -o backup.sql

  # Dump specific table to JSON
  python dump_database.py table donors

  # Dump multiple tables to JSON
  python dump_database.py tables donors ngos donations

  # Dump table to CSV
  python dump_database.py csv donors -o donors.csv

  # List all available tables
  python dump_database.py list
        """
    )
    
    parser.add_argument(
        'command',
        choices=['all', 'single', 'sql', 'table', 'tables', 'csv', 'list'],
        help='Command to execute'
    )
    
    parser.add_argument(
        'table_names',
        nargs='*',
        help='Table name(s) for table/tables/csv commands'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output file or directory path'
    )
    
    parser.add_argument(
        '-f', '--format',
        choices=['json', 'csv', 'sql'],
        default='json',
        help='Output format (default: json)'
    )
    
    args = parser.parse_args()
    
    try:
        if args.command == 'list':
            # List all tables
            with DatabaseDumper() as dumper:
                tables = dumper.get_all_table_names()
                print("\nAvailable tables:")
                for table in sorted(tables):
                    print(f"  - {table}")
                print(f"\nTotal: {len(tables)} tables")
        
        elif args.command == 'all':
            # Dump all tables to separate files
            output = args.output or 'database_dumps'
            print(f"\nDumping all tables to: {output}")
            results = dump_all_tables(format='json', output=output)
            
            print("\nDump Summary:")
            for table, info in results.items():
                if 'error' in info:
                    print(f"  ✗ {table}: {info['error']}")
                else:
                    print(f"  ✓ {table}: {info['rows']} rows -> {info['file']}")
        
        elif args.command == 'single':
            # Dump all tables to single file
            output = args.output or 'database_dump.json'
            print(f"\nDumping all tables to: {output}")
            data = dump_all_tables(format='json_single', output=output)
            
            print("\nDump Summary:")
            for table, rows in data['tables'].items():
                if isinstance(rows, dict) and 'error' in rows:
                    print(f"  ✗ {table}: {rows['error']}")
                else:
                    print(f"  ✓ {table}: {len(rows)} rows")
            print(f"\nSaved to: {output}")
        
        elif args.command == 'sql':
            # Dump all tables to SQL
            output = args.output or 'database_dump.sql'
            print(f"\nDumping all tables to SQL: {output}")
            dump_all_tables(format='sql', output=output)
            print(f"✓ SQL dump complete: {output}")
        
        elif args.command == 'table':
            # Dump single table
            if not args.table_names:
                print("Error: Please specify a table name")
                print("Usage: python dump_database.py table <table_name>")
                sys.exit(1)
            
            table_name = args.table_names[0]
            output_dir = args.output or 'database_dumps'
            
            print(f"\nDumping table: {table_name}")
            results = dump_specific_tables([table_name], format=args.format, output_dir=output_dir)
            
            if table_name in results:
                info = results[table_name]
                if 'error' in info:
                    print(f"✗ Error: {info['error']}")
                else:
                    print(f"✓ Success: {info['file']}")
                    if 'rows' in info:
                        print(f"  Rows: {info['rows']}")
        
        elif args.command == 'tables':
            # Dump multiple tables
            if not args.table_names:
                print("Error: Please specify table names")
                print("Usage: python dump_database.py tables <table1> <table2> ...")
                sys.exit(1)
            
            output_dir = args.output or 'database_dumps'
            
            print(f"\nDumping {len(args.table_names)} tables to: {output_dir}")
            results = dump_specific_tables(args.table_names, format=args.format, output_dir=output_dir)
            
            print("\nDump Summary:")
            for table, info in results.items():
                if 'error' in info:
                    print(f"  ✗ {table}: {info['error']}")
                else:
                    print(f"  ✓ {table}: {info['file']}")
                    if 'rows' in info:
                        print(f"    Rows: {info['rows']}")
        
        elif args.command == 'csv':
            # Dump table to CSV
            if not args.table_names:
                print("Error: Please specify a table name")
                print("Usage: python dump_database.py csv <table_name>")
                sys.exit(1)
            
            table_name = args.table_names[0]
            output_dir = args.output or 'database_dumps'
            
            print(f"\nDumping table to CSV: {table_name}")
            results = dump_specific_tables([table_name], format='csv', output_dir=output_dir)
            
            if table_name in results:
                info = results[table_name]
                if 'error' in info:
                    print(f"✗ Error: {info['error']}")
                else:
                    print(f"✓ Success: {info['file']}")
        
        print("\n✓ Done!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
