"""
Database dump utilities for NGO Donation Platform
Export data from all tables or specific tables to JSON, CSV, or SQL formats
"""
import json
import csv
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from src.database import engine, SessionLocal
from src.models import (
    Donor, NGO, Donation, Campaign, Receipt, 
    AuditLog, FraudAlert, RatingHistory, APIKey, Webhook
)
import logging

logger = logging.getLogger(__name__)


class DatabaseDumper:
    """Utility class for dumping database tables"""
    
    # Map of table names to SQLAlchemy models
    TABLE_MODELS = {
        'donors': Donor,
        'ngos': NGO,
        'donations': Donation,
        'campaigns': Campaign,
        'receipts': Receipt,
        'audit_logs': AuditLog,
        'fraud_alerts': FraudAlert,
        'rating_history': RatingHistory,
        'api_keys': APIKey,
        'webhooks': Webhook,
    }
    
    def __init__(self, db: Optional[Session] = None):
        """Initialize dumper with optional database session"""
        self.db = db or SessionLocal()
        self.should_close_db = db is None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.should_close_db:
            self.db.close()
    
    def get_all_table_names(self) -> List[str]:
        """Get list of all table names in the database"""
        inspector = inspect(engine)
        return inspector.get_table_names()
    
    def row_to_dict(self, row: Any) -> Dict[str, Any]:
        """Convert SQLAlchemy row to dictionary"""
        result = {}
        for column in row.__table__.columns:
            value = getattr(row, column.name)
            
            # Handle datetime objects
            if isinstance(value, datetime):
                result[column.name] = value.isoformat()
            # Handle bytes
            elif isinstance(value, bytes):
                result[column.name] = value.decode('utf-8', errors='ignore')
            # Handle JSON fields
            elif column.name in ['causes', 'bank_account', 'compliance_certificates', 
                                'legal_disputes', 'official_qr_codes', 'official_vpas',
                                'privacy_settings', 'metadata']:
                result[column.name] = value if isinstance(value, (dict, list)) else str(value)
            else:
                result[column.name] = value
        
        return result
    
    def dump_table_to_json(self, table_name: str, output_file: Optional[str] = None) -> List[Dict]:
        """
        Dump a specific table to JSON format
        
        Args:
            table_name: Name of the table to dump
            output_file: Optional file path to save JSON (if None, returns data)
        
        Returns:
            List of dictionaries containing table data
        """
        logger.info(f"Dumping table: {table_name}")
        
        # Get the model class
        model = self.TABLE_MODELS.get(table_name)
        
        if not model:
            # Fallback to raw SQL query
            query = text(f"SELECT * FROM {table_name}")
            result = self.db.execute(query)
            rows = [dict(row._mapping) for row in result]
        else:
            # Use SQLAlchemy model
            rows = self.db.query(model).all()
            rows = [self.row_to_dict(row) for row in rows]
        
        logger.info(f"Dumped {len(rows)} rows from {table_name}")
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(rows, f, indent=2, default=str)
            logger.info(f"Saved to {output_file}")
        
        return rows
    
    def dump_table_to_csv(self, table_name: str, output_file: str):
        """
        Dump a specific table to CSV format
        
        Args:
            table_name: Name of the table to dump
            output_file: File path to save CSV
        """
        logger.info(f"Dumping table to CSV: {table_name}")
        
        rows = self.dump_table_to_json(table_name)
        
        if not rows:
            logger.warning(f"No data in table {table_name}")
            return
        
        # Get column names from first row
        fieldnames = list(rows[0].keys())
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for row in rows:
                # Convert complex types to strings for CSV
                csv_row = {}
                for key, value in row.items():
                    if isinstance(value, (dict, list)):
                        csv_row[key] = json.dumps(value)
                    else:
                        csv_row[key] = value
                writer.writerow(csv_row)
        
        logger.info(f"Saved {len(rows)} rows to {output_file}")
    
    def dump_all_tables_to_json(self, output_dir: str = 'database_dumps'):
        """
        Dump all tables to separate JSON files
        
        Args:
            output_dir: Directory to save JSON files
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        table_names = self.get_all_table_names()
        logger.info(f"Dumping {len(table_names)} tables to {output_dir}")
        
        results = {}
        for table_name in table_names:
            try:
                output_file = os.path.join(output_dir, f"{table_name}_{timestamp}.json")
                data = self.dump_table_to_json(table_name, output_file)
                results[table_name] = {
                    'file': output_file,
                    'rows': len(data)
                }
            except Exception as e:
                logger.error(f"Error dumping table {table_name}: {e}")
                results[table_name] = {
                    'error': str(e)
                }
        
        # Create summary file
        summary_file = os.path.join(output_dir, f"dump_summary_{timestamp}.json")
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump({
                'timestamp': timestamp,
                'tables': results
            }, f, indent=2)
        
        logger.info(f"Dump complete. Summary saved to {summary_file}")
        return results
    
    def dump_all_tables_to_single_json(self, output_file: str = 'database_dump.json'):
        """
        Dump all tables to a single JSON file
        
        Args:
            output_file: File path to save JSON
        """
        table_names = self.get_all_table_names()
        logger.info(f"Dumping {len(table_names)} tables to {output_file}")
        
        all_data = {
            'timestamp': datetime.now().isoformat(),
            'tables': {}
        }
        
        for table_name in table_names:
            try:
                data = self.dump_table_to_json(table_name)
                all_data['tables'][table_name] = data
            except Exception as e:
                logger.error(f"Error dumping table {table_name}: {e}")
                all_data['tables'][table_name] = {'error': str(e)}
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, indent=2, default=str)
        
        logger.info(f"Dump complete. Saved to {output_file}")
        return all_data
    
    def dump_tables_to_sql(self, table_names: Optional[List[str]] = None, 
                          output_file: str = 'database_dump.sql'):
        """
        Dump tables to SQL INSERT statements
        
        Args:
            table_names: List of table names to dump (None = all tables)
            output_file: File path to save SQL
        """
        if table_names is None:
            table_names = self.get_all_table_names()
        
        logger.info(f"Dumping {len(table_names)} tables to SQL: {output_file}")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"-- Database dump generated at {datetime.now().isoformat()}\n")
            f.write(f"-- NGO Donation Platform\n\n")
            
            for table_name in table_names:
                try:
                    f.write(f"\n-- Table: {table_name}\n")
                    
                    rows = self.dump_table_to_json(table_name)
                    
                    if not rows:
                        f.write(f"-- No data in {table_name}\n")
                        continue
                    
                    # Get column names
                    columns = list(rows[0].keys())
                    columns_str = ', '.join(columns)
                    
                    for row in rows:
                        values = []
                        for col in columns:
                            value = row[col]
                            if value is None:
                                values.append('NULL')
                            elif isinstance(value, (int, float)):
                                values.append(str(value))
                            elif isinstance(value, bool):
                                values.append('1' if value else '0')
                            else:
                                # Escape single quotes
                                value_str = str(value).replace("'", "''")
                                values.append(f"'{value_str}'")
                        
                        values_str = ', '.join(values)
                        f.write(f"INSERT INTO {table_name} ({columns_str}) VALUES ({values_str});\n")
                    
                    f.write(f"-- {len(rows)} rows inserted into {table_name}\n")
                    
                except Exception as e:
                    logger.error(f"Error dumping table {table_name}: {e}")
                    f.write(f"-- Error dumping {table_name}: {e}\n")
        
        logger.info(f"SQL dump complete. Saved to {output_file}")


def dump_all_tables(format: str = 'json', output: str = None):
    """
    Convenience function to dump all tables
    
    Args:
        format: Output format ('json', 'csv', 'sql', 'json_single')
        output: Output file or directory path
    """
    with DatabaseDumper() as dumper:
        if format == 'json':
            output = output or 'database_dumps'
            return dumper.dump_all_tables_to_json(output)
        elif format == 'json_single':
            output = output or 'database_dump.json'
            return dumper.dump_all_tables_to_single_json(output)
        elif format == 'sql':
            output = output or 'database_dump.sql'
            return dumper.dump_tables_to_sql(output_file=output)
        else:
            raise ValueError(f"Unsupported format: {format}")


def dump_specific_tables(table_names: List[str], format: str = 'json', output_dir: str = 'database_dumps'):
    """
    Convenience function to dump specific tables
    
    Args:
        table_names: List of table names to dump
        format: Output format ('json', 'csv', 'sql')
        output_dir: Output directory path
    """
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    with DatabaseDumper() as dumper:
        results = {}
        
        for table_name in table_names:
            try:
                if format == 'json':
                    output_file = os.path.join(output_dir, f"{table_name}_{timestamp}.json")
                    data = dumper.dump_table_to_json(table_name, output_file)
                    results[table_name] = {'file': output_file, 'rows': len(data)}
                
                elif format == 'csv':
                    output_file = os.path.join(output_dir, f"{table_name}_{timestamp}.csv")
                    dumper.dump_table_to_csv(table_name, output_file)
                    results[table_name] = {'file': output_file}
                
                elif format == 'sql':
                    output_file = os.path.join(output_dir, f"{table_name}_{timestamp}.sql")
                    dumper.dump_tables_to_sql([table_name], output_file)
                    results[table_name] = {'file': output_file}
                
            except Exception as e:
                logger.error(f"Error dumping table {table_name}: {e}")
                results[table_name] = {'error': str(e)}
        
        return results


if __name__ == '__main__':
    # Example usage
    import sys
    
    logging.basicConfig(level=logging.INFO)
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'all':
            # Dump all tables to separate JSON files
            dump_all_tables(format='json')
        
        elif command == 'single':
            # Dump all tables to single JSON file
            dump_all_tables(format='json_single')
        
        elif command == 'sql':
            # Dump all tables to SQL
            dump_all_tables(format='sql')
        
        elif command == 'table':
            # Dump specific table
            if len(sys.argv) > 2:
                table_name = sys.argv[2]
                dump_specific_tables([table_name])
            else:
                print("Usage: python -m src.utils.database_dump table <table_name>")
        
        else:
            print("Unknown command. Use: all, single, sql, or table <name>")
    else:
        print("Usage: python -m src.utils.database_dump <command>")
        print("Commands:")
        print("  all    - Dump all tables to separate JSON files")
        print("  single - Dump all tables to single JSON file")
        print("  sql    - Dump all tables to SQL file")
        print("  table <name> - Dump specific table")
