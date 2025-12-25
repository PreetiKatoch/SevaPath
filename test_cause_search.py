"""
Test script to verify cause-based search works correctly
"""
import sys
sys.path.insert(0, '.')

from src.database import SessionLocal
from src.services.search_service import search_service
from src.schemas.search import SearchQuery

def test_cause_search():
    """Test searching by different causes"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("TESTING CAUSE-BASED SEARCH")
        print("=" * 80)
        
        # Test cases
        test_causes = [
            ("women_empowerment", "Women Empowerment"),
            ("poverty_alleviation", "Poverty Alleviation"),
            ("education", "Education"),
            ("healthcare", "Healthcare"),
            ("environment", "Environment"),
            ("skill_development", "Skill Development"),
            ("rural_development", "Rural Development"),
            ("child_welfare", "Child Welfare"),
            ("disaster_relief", "Disaster Relief"),
            ("animal_welfare", "Animal Welfare")
        ]
        
        for cause_value, cause_label in test_causes:
            print(f"\n{'=' * 80}")
            print(f"Testing: {cause_label} (value: {cause_value})")
            print('=' * 80)
            
            # Create search query
            query = SearchQuery(
                causes=[cause_value],
                limit=100,
                offset=0
            )
            
            # Execute search
            results, total = search_service.search_ngos(db, query)
            
            print(f"\nFound {total} NGOs with cause '{cause_label}':")
            
            if results:
                for ngo in results:
                    print(f"\n  ✓ {ngo.name}")
                    print(f"    Location: {ngo.city}, {ngo.state}")
                    print(f"    Rating: {ngo.rating_overall:.1f}/5.0")
                    print(f"    Causes: {', '.join(ngo.causes)}")
            else:
                print(f"  ⚠ No NGOs found")
        
        print("\n" + "=" * 80)
        print("TEST SUMMARY")
        print("=" * 80)
        
        # Summary
        for cause_value, cause_label in test_causes:
            query = SearchQuery(causes=[cause_value], limit=100, offset=0)
            results, total = search_service.search_ngos(db, query)
            status = "✓" if total > 0 else "✗"
            print(f"{status} {cause_label}: {total} NGOs")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    success = test_cause_search()
    sys.exit(0 if success else 1)
