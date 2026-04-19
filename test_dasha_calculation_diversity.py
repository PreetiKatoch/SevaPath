"""
Test script to verify Dasha calculations for 10 different users
with diverse birth details (different years, months, times, locations)

This script will:
1. Create 10 test donors with varied birth details
2. Calculate their Mahadasha and Antardasha
3. Display results to verify diversity
4. Identify if all users are getting the same Dasha (BUG)

Run inside Docker container:
docker compose exec backend python test_dasha_calculation_diversity.py
"""

import sys
from datetime import date, datetime
from sqlalchemy.orm import Session
from src.database import SessionLocal
from src.models.donor import Donor
from src.services.dasha_calculation_service import DashaCalculationService
import uuid


# Test data: 10 diverse users across India
TEST_USERS = [
    {
        "name": "Rajesh Kumar",
        "date_of_birth": "1985-03-15",
        "time_of_birth": "06:30:00",
        "place_of_birth": "Mumbai, Maharashtra",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "expected_variety": "Morning birth, Mumbai"
    },
    {
        "name": "Priya Sharma",
        "date_of_birth": "1990-07-22",
        "time_of_birth": "14:45:00",
        "place_of_birth": "Delhi, Delhi",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "expected_variety": "Afternoon birth, Delhi"
    },
    {
        "name": "Amit Patel",
        "date_of_birth": "1978-11-08",
        "time_of_birth": "22:15:00",
        "place_of_birth": "Ahmedabad, Gujarat",
        "latitude": 23.0225,
        "longitude": 72.5714,
        "expected_variety": "Night birth, Ahmedabad"
    },
    {
        "name": "Lakshmi Iyer",
        "date_of_birth": "1995-01-30",
        "time_of_birth": "03:20:00",
        "place_of_birth": "Chennai, Tamil Nadu",
        "latitude": 13.0827,
        "longitude": 80.2707,
        "expected_variety": "Early morning birth, Chennai"
    },
    {
        "name": "Vikram Singh",
        "date_of_birth": "1982-09-12",
        "time_of_birth": "18:00:00",
        "place_of_birth": "Jaipur, Rajasthan",
        "latitude": 26.9124,
        "longitude": 75.7873,
        "expected_variety": "Evening birth, Jaipur"
    },
    {
        "name": "Anita Desai",
        "date_of_birth": "1988-05-25",
        "time_of_birth": "11:30:00",
        "place_of_birth": "Kolkata, West Bengal",
        "latitude": 22.5726,
        "longitude": 88.3639,
        "expected_variety": "Late morning birth, Kolkata"
    },
    {
        "name": "Suresh Reddy",
        "date_of_birth": "1975-12-03",
        "time_of_birth": "08:45:00",
        "place_of_birth": "Hyderabad, Telangana",
        "latitude": 17.3850,
        "longitude": 78.4867,
        "expected_variety": "Morning birth, Hyderabad"
    },
    {
        "name": "Meera Nair",
        "date_of_birth": "1992-04-18",
        "time_of_birth": "16:20:00",
        "place_of_birth": "Kochi, Kerala",
        "latitude": 9.9312,
        "longitude": 76.2673,
        "expected_variety": "Afternoon birth, Kochi"
    },
    {
        "name": "Rahul Verma",
        "date_of_birth": "1987-08-07",
        "time_of_birth": "23:55:00",
        "place_of_birth": "Lucknow, Uttar Pradesh",
        "latitude": 26.8467,
        "longitude": 80.9462,
        "expected_variety": "Late night birth, Lucknow"
    },
    {
        "name": "Kavita Joshi",
        "date_of_birth": "1998-02-14",
        "time_of_birth": "12:00:00",
        "place_of_birth": "Pune, Maharashtra",
        "latitude": 18.5204,
        "longitude": 73.8567,
        "expected_variety": "Noon birth, Pune"
    }
]


def create_test_donor(db: Session, user_data: dict) -> Donor:
    """Create a test donor with birth details"""
    donor = Donor(
        id=str(uuid.uuid4()),
        name=user_data["name"],
        address="Test Address",
        password_hash="test_hash",
        is_active=True,
        is_verified=True
    )
    
    # Set encrypted fields
    donor.email = f"{user_data['name'].lower().replace(' ', '.')}@test.com"
    donor.phone_number = f"+9198765{str(uuid.uuid4().int)[:5]}"
    donor.pan = f"TEST{uuid.uuid4().hex[:6].upper()}"
    donor.aadhaar = f"{uuid.uuid4().int % 1000000000000:012d}"
    
    # Set birth details
    donor.date_of_birth = datetime.strptime(user_data["date_of_birth"], "%Y-%m-%d").date()
    donor.time_of_birth = user_data["time_of_birth"]
    donor.place_of_birth = user_data["place_of_birth"]
    donor.birth_latitude = user_data["latitude"]
    donor.birth_longitude = user_data["longitude"]
    
    db.add(donor)
    db.flush()
    
    return donor


def calculate_and_display_dasha(db: Session, donor: Donor, user_data: dict, index: int):
    """Calculate Dasha for a donor and display results"""
    dasha_service = DashaCalculationService(db)
    
    try:
        # Calculate Dasha
        result = dasha_service.calculate_and_store_dasha(donor.id)
        
        # Refresh donor to get updated dasha fields
        db.refresh(donor)
        
        return {
            "index": index + 1,
            "name": donor.name,
            "dob": user_data["date_of_birth"],
            "tob": user_data["time_of_birth"],
            "place": user_data["place_of_birth"],
            "variety": user_data["expected_variety"],
            "mahadasha": donor.current_mahadasha or "NOT CALCULATED",
            "antardasha": donor.current_antardasha or "NOT CALCULATED",
            "mahadasha_start": str(donor.mahadasha_start_date) if donor.mahadasha_start_date else "N/A",
            "mahadasha_end": str(donor.mahadasha_end_date) if donor.mahadasha_end_date else "N/A",
            "antardasha_start": str(donor.antardasha_start_date) if donor.antardasha_start_date else "N/A",
            "antardasha_end": str(donor.antardasha_end_date) if donor.antardasha_end_date else "N/A",
            "calculated_at": str(donor.dasha_last_calculated) if donor.dasha_last_calculated else "N/A",
            "success": True,
            "error": None
        }
    
    except Exception as e:
        return {
            "index": index + 1,
            "name": donor.name,
            "dob": user_data["date_of_birth"],
            "tob": user_data["time_of_birth"],
            "place": user_data["place_of_birth"],
            "variety": user_data["expected_variety"],
            "mahadasha": "ERROR",
            "antardasha": "ERROR",
            "mahadasha_start": "N/A",
            "mahadasha_end": "N/A",
            "antardasha_start": "N/A",
            "antardasha_end": "N/A",
            "calculated_at": "N/A",
            "success": False,
            "error": str(e)
        }


def analyze_diversity(results: list) -> dict:
    """Analyze if Dasha calculations show diversity"""
    mahadashas = [r["mahadasha"] for r in results if r["success"]]
    antardashas = [r["antardasha"] for r in results if r["success"]]
    
    unique_mahadashas = set(mahadashas)
    unique_antardashas = set(antardashas)
    
    # Check if all are the same (BUG indicator)
    all_same_mahadasha = len(unique_mahadashas) == 1 and len(mahadashas) > 0
    all_same_antardasha = len(unique_antardashas) == 1 and len(antardashas) > 0
    
    return {
        "total_users": len(results),
        "successful_calculations": len([r for r in results if r["success"]]),
        "failed_calculations": len([r for r in results if not r["success"]]),
        "unique_mahadashas": len(unique_mahadashas),
        "unique_antardashas": len(unique_antardashas),
        "mahadasha_list": list(unique_mahadashas),
        "antardasha_list": list(unique_antardashas),
        "all_same_mahadasha": all_same_mahadasha,
        "all_same_antardasha": all_same_antardasha,
        "bug_detected": all_same_mahadasha or all_same_antardasha
    }


def print_results(results: list, analysis: dict):
    """Print formatted results"""
    print("\n" + "="*100)
    print("DASHA CALCULATION DIVERSITY TEST RESULTS")
    print("="*100)
    
    # Print individual results
    for result in results:
        print(f"\n{'-'*100}")
        print(f"User #{result['index']}: {result['name']}")
        print(f"{'-'*100}")
        print(f"Birth Details:")
        print(f"  Date: {result['dob']}")
        print(f"  Time: {result['tob']}")
        print(f"  Place: {result['place']}")
        print(f"  Note: {result['variety']}")
        print(f"\nDasha Calculation:")
        
        if result['success']:
            print(f"  ✓ Mahadasha: {result['mahadasha']}")
            print(f"    Period: {result['mahadasha_start']} to {result['mahadasha_end']}")
            print(f"  ✓ Antardasha: {result['antardasha']}")
            print(f"    Period: {result['antardasha_start']} to {result['antardasha_end']}")
            print(f"  Calculated: {result['calculated_at']}")
        else:
            print(f"  ✗ ERROR: {result['error']}")
    
    # Print analysis
    print(f"\n{'='*100}")
    print("DIVERSITY ANALYSIS")
    print(f"{'='*100}")
    print(f"\nStatistics:")
    print(f"  Total Users: {analysis['total_users']}")
    print(f"  Successful Calculations: {analysis['successful_calculations']}")
    print(f"  Failed Calculations: {analysis['failed_calculations']}")
    print(f"\nDiversity Check:")
    print(f"  Unique Mahadashas: {analysis['unique_mahadashas']} out of {analysis['successful_calculations']}")
    print(f"  Mahadasha Values: {', '.join(analysis['mahadasha_list'])}")
    print(f"  Unique Antardashas: {analysis['unique_antardashas']} out of {analysis['successful_calculations']}")
    print(f"  Antardasha Values: {', '.join(analysis['antardasha_list'])}")
    
    # Bug detection
    print(f"\n{'='*100}")
    if analysis['bug_detected']:
        print("🐛 BUG DETECTED!")
        print(f"{'='*100}")
        if analysis['all_same_mahadasha']:
            print(f"  ✗ All users have the SAME Mahadasha: {analysis['mahadasha_list'][0]}")
            print(f"    This indicates the calculation is NOT using birth details correctly!")
        if analysis['all_same_antardasha']:
            print(f"  ✗ All users have the SAME Antardasha: {analysis['antardasha_list'][0]}")
            print(f"    This indicates the calculation is NOT using birth details correctly!")
        print(f"\nExpected Behavior:")
        print(f"  - Users born in different years/times/places should have DIFFERENT Dashas")
        print(f"  - Mahadasha periods are 6-20 years long (planet-specific)")
        print(f"  - Antardasha periods are sub-periods within Mahadasha")
        print(f"\nPossible Causes:")
        print(f"  1. Dasha calculation ignoring birth date/time/place")
        print(f"  2. Using hardcoded values instead of calculated values")
        print(f"  3. Birth details not being passed to calculation function")
        print(f"  4. Calculation using current date instead of birth date")
    else:
        print("✓ DIVERSITY CONFIRMED!")
        print(f"{'='*100}")
        print(f"  ✓ Users have {analysis['unique_mahadashas']} different Mahadashas")
        print(f"  ✓ Users have {analysis['unique_antardashas']} different Antardashas")
        print(f"  ✓ Dasha calculation appears to be working correctly")
    
    print(f"{'='*100}\n")


def main():
    """Main test function"""
    print("\n" + "="*100)
    print("DASHA CALCULATION DIVERSITY TEST")
    print("Testing 10 users with diverse birth details")
    print("="*100 + "\n")
    
    db = SessionLocal()
    results = []
    
    try:
        print("Creating test donors and calculating Dashas...\n")
        
        for i, user_data in enumerate(TEST_USERS):
            print(f"Processing User #{i+1}: {user_data['name']}...", end=" ")
            
            # Create donor
            donor = create_test_donor(db, user_data)
            
            # Calculate Dasha
            result = calculate_and_display_dasha(db, donor, user_data, i)
            results.append(result)
            
            if result['success']:
                print(f"✓ {result['mahadasha']}/{result['antardasha']}")
            else:
                print(f"✗ ERROR")
        
        # Commit all changes
        db.commit()
        
        # Analyze diversity
        analysis = analyze_diversity(results)
        
        # Print results
        print_results(results, analysis)
        
        # Return exit code based on bug detection
        if analysis['bug_detected']:
            print("⚠️  TEST FAILED: Bug detected in Dasha calculation")
            print("    All users are getting the same Dasha values\n")
            sys.exit(1)
        else:
            print("✓ TEST PASSED: Dasha calculations show proper diversity\n")
            sys.exit(0)
    
    except Exception as e:
        print(f"\n✗ TEST ERROR: {e}")
        db.rollback()
        sys.exit(2)
    
    finally:
        db.close()


if __name__ == "__main__":
    main()
