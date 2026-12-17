import json
import os
import logging
from sqlalchemy import create_engine, text
from app.core.config import settings

engine = create_engine(url = settings.database_url())
_logger = logging.getLogger(__name__)

def extract_products_data_to_jsonl(output_file: str):
    _logger.info("Starting data extraction from database.")
    try:
        with engine.connect() as connection:
            query = text("""
                    SELECT product_id, name, description, category, price
                    FROM products
                    WHERE status = 'active'
                """)
            result = connection.execute(query)
            with open(output_file, "w", encoding="utf-8") as f:
                for row in result:
                    safe_desc = row.description if row.description else "Not in the description"
                    safe_category = row.category if row.category else "Uncategorized"
                    safe_price = float(row.price) if row.price else 0.0
                    
                    context_text = f"Product name: {row.name}\nDescription: {safe_desc}"
                    
                    doc = {
                        "doc_id": f"prod_{row.product_id}",
                        "content": context_text,
                        "metadata": {
                            "category": safe_category,
                            "price": safe_price,
                            "type": "product_info"
                        }
                    }
                    f.write(json.dumps(doc, ensure_ascii=False) + "\n")
            
            _logger.info(f"Data extraction completed. Output written to {output_file}.")
    except Exception as e:
        _logger.error(f"An error occurred during data extraction: {e}")

if __name__ == "__main__":
    output_file_path = "/app/data/products_data_raws.jsonl"
    _logger.info("Starting the data extraction process.")
    try:
        extract_products_data_to_jsonl(output_file_path)
        
        print("\nTESTING RESULT (PRINTING FIRST 2 LINES OF THE OUTPUT FILE):")
        if os.path.exists(output_file_path):
            with open(output_file_path, "r", encoding="utf-8") as f:
                for i, line in enumerate(f):
                    if i < 2:
                        parsed_json = json.loads(line)
                        print(json.dumps(parsed_json, indent=2, ensure_ascii=False))
                    else:
                        print("Error: File output not found.")
    except Exception as e:
        _logger.error(f"An error occurred during the extraction process: {e}")
        