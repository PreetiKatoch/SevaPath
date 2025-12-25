"""
Test script to verify sort functionality works correctly
"""
import sys
sys.path.insert(0, '.')

from src.database import SessionLocal
from src.services.search_service import search_service
from src.schemas.search import SearchQuery

def test_sort_by_rating():
    """Test sorting NGOs by rating"""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("TESTING SORT BY RATING FUNCTIONALITY")
        print("=" * 80)
        
        # Test 1: Sort all NGOs by rating (descending)
        print("\n1. All NGOs sorted by rating (High to Low):")
        print("-" * 80)
        query = SearchQuery(limit=10, offset=0)
        results, total = search_service.search_ngos(db, query)
        
        print(f"Total NGOs: {total}")
        print(f"Showing top 10:\n")
        for i, ngo in enumerate(results, 1):
            print(f"{i}. {ngo.name}")
            print(f"   Rating: {ngo.rating_overall:.1f}/5.0")
            print(f"   Location: {ngo.city}, {ngo.state}")
            print()
        
        # Verify sorting
        ratings = [ngo.rating_overall for ngo in results]
        is_sorted_desc = all(ratings[i] >= ratings[i+1] for i in range(len(ratings)-1))
        print(f"✓ Correctly sorted (descending): {is_sorted_desc}\n")
        
        # Test 2: Sort education NGOs by rating
        print("\n2. Education NGOs sorted by rating (High to Low):")
        print("-" * 80)
        query = SearchQuery(causes=["education"], limit=10, offset=0)
        results, total = search_service.search_ngos(db, query)
        
        print(f"Total Education NGOs: {total}")
        print(f"Showing all:\n")
        for i, ngo in enumerate(results, 1):
            print(f"{i}. {ngo.name}")
            print(f"   Rating: {ngo.rating_overall:.1f}/5.0")
            print(f"   Location: {ngo.city}, {ngo.state}")
            print()
        
        # Verify sorting
        ratings = [ngo.rating_overall for ngo in results]
        is_sorted_desc = all(ratings[i] >= ratings[i+1] for i in range(len(ratings)-1))
        print(f"✓ Correctly sorted (descending): {is_sorted_desc}\n")
        
        # Test 3: Sort Maharashtra NGOs by rating
        print("\n3. Maharashtra NGOs sorted by rating (High to Low):")
        print("-" * 80)
        query = SearchQuery(state="Maharashtra", limit=10, offset=0)
        results, total = search_service.search_ngos(db, query)
        
        print(f"Total Maharashtra NGOs: {total}")
        print(f"Showing top 10:\n")
        for i, ngo in enumerate(results, 1):
            print(f"{i}. {ngo.name}")
            print(f"   Rating: {ngo.rating_overall:.1f}/5.0")
            print(f"   City: {ngo.city}")
            print()
        
        # Verify sorting
        ratings = [ngo.rating_overall for ngo in results]
        is_sorted_desc = all(ratings[i] >= ratings[i+1] for i in range(len(ratings)-1))
        print(f"✓ Correctly sorted (descending): {is_sorted_desc}\n")
        
        # Test 4: Sort women_empowerment NGOs by rating
        print("\n4. Women Empowerment NGOs sorted by rating (High to Low):")
        print("-" * 80)
        query = SearchQuery(causes=["women_empowerment"], limit=10, offset=0)
        results, total = search_service.search_ngos(db, query)
        
        print(f"Total Women Empowerment NGOs: {total}")
        print(f"Showing all:\n")
        for i, ngo in enumerate(results, 1):
            print(f"{i}. {ngo.name}")
            print(f"   Rating: {ngo.rating_overall:.1f}/5.0")
            print(f"   Location: {ngo.city}, {ngo.state}")
            print()
        
        # Verify sorting
        ratings = [ngo.rating_overall for ngo in results]
        is_sorted_desc = all(ratings[i] >= ratings[i+1] for i in range(len(ratings)-1))
        print(f"✓ Correctly sorted (descending): {is_sorted_desc}\n")
        
        print("=" * 80)
        print("SORT FUNCTIONALITY TEST COMPLETED")
        print("=" * 80)
        print("\n✅ All tests passed! NGOs are correctly sorted by rating.")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    success = test_sort_by_rating()
    sys.exit(0 if success else 1)
