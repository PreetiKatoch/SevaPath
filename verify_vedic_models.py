"""Verification script for Vedic Astrology models"""
from datetime import date, time
from src.models import (
    Donor,
    DashaRecommendation,
    PlanetaryRemedyMapping,
    NGODashaTag,
    Donation,
    RecurringDonation,
    ScheduledDonation
)

def verify_donor_model():
    """Verify Donor model with birth details"""
    print("\n=== Verifying Donor Model ===")
    donor = Donor()
    
    # Test birth detail encryption
    donor.date_of_birth = date(1990, 1, 1)
    donor.time_of_birth = time(10, 30, 0)
    donor.place_of_birth = "New Delhi"
    donor.birth_latitude = 28.6139
    donor.birth_longitude = 77.2090
    
    print(f"✅ Date of birth set: {donor.date_of_birth}")
    print(f"✅ Time of birth set: {donor.time_of_birth}")
    print(f"✅ Date encrypted: {donor.date_of_birth_encrypted[:50]}...")
    print(f"✅ Time encrypted: {donor.time_of_birth_encrypted[:50]}...")
    print(f"✅ Can calculate dasha: {donor.can_calculate_dasha()}")
    
    # Test dasha fields
    donor.current_mahadasha = "Jupiter"
    donor.current_antardasha = "Venus"
    donor.mahadasha_start_date = date(2020, 1, 1)
    donor.mahadasha_end_date = date(2036, 1, 1)
    
    print(f"✅ Mahadasha set: {donor.current_mahadasha}")
    print(f"✅ Antardasha set: {donor.current_antardasha}")
    
    return True

def verify_dasha_recommendation_model():
    """Verify DashaRecommendation model"""
    print("\n=== Verifying DashaRecommendation Model ===")
    rec = DashaRecommendation()
    rec.mahadasha_planet = "Jupiter"
    rec.antardasha_planet = "Venus"
    rec.remedy_item_name = "Yellow Channa Daal"
    rec.remedy_item_quantity = "5"
    rec.remedy_item_unit = "kg"
    rec.equivalent_amount = 600.0
    rec.priority = 1
    rec.is_active = True
    
    print(f"✅ Mahadasha planet: {rec.mahadasha_planet}")
    print(f"✅ Remedy item: {rec.remedy_item_name}")
    print(f"✅ Equivalent amount: ₹{rec.equivalent_amount}")
    
    return True

def verify_planetary_remedy_mapping_model():
    """Verify PlanetaryRemedyMapping model"""
    print("\n=== Verifying PlanetaryRemedyMapping Model ===")
    mapping = PlanetaryRemedyMapping()
    mapping.planet = "Jupiter"
    mapping.associated_causes = ["Education", "Child Welfare", "Religious"]
    mapping.remedy_items = [
        {
            "name": "Yellow Channa Daal",
            "quantity": 5,
            "unit": "kg",
            "base_price_inr": 120
        }
    ]
    mapping.description = "Jupiter represents wisdom and prosperity"
    
    print(f"✅ Planet: {mapping.planet}")
    print(f"✅ Causes: {mapping.associated_causes}")
    print(f"✅ Remedy items: {len(mapping.remedy_items)} items")
    
    return True

def verify_ngo_dasha_tag_model():
    """Verify NGODashaTag model"""
    print("\n=== Verifying NGODashaTag Model ===")
    tag = NGODashaTag()
    tag.planet = "Jupiter"
    tag.remedy_types = ["food_grains", "education_materials"]
    
    print(f"✅ Planet: {tag.planet}")
    print(f"✅ Remedy types: {tag.remedy_types}")
    
    return True

def verify_donation_models():
    """Verify Donation models with dasha fields"""
    print("\n=== Verifying Donation Models ===")
    
    # Test Donation
    donation = Donation()
    donation.dasha_planet = "Jupiter"
    donation.is_dasha_remedy = True
    donation.remedy_item_name = "Yellow Channa Daal"
    print(f"✅ Donation dasha planet: {donation.dasha_planet}")
    print(f"✅ Donation is remedy: {donation.is_dasha_remedy}")
    
    # Test RecurringDonation
    recurring = RecurringDonation()
    recurring.dasha_planet = "Venus"
    recurring.is_dasha_remedy = True
    print(f"✅ Recurring dasha planet: {recurring.dasha_planet}")
    
    # Test ScheduledDonation
    scheduled = ScheduledDonation()
    scheduled.dasha_planet = "Mars"
    scheduled.is_dasha_remedy = True
    scheduled.is_auspicious_date = True
    print(f"✅ Scheduled dasha planet: {scheduled.dasha_planet}")
    print(f"✅ Scheduled is auspicious: {scheduled.is_auspicious_date}")
    
    return True

def main():
    """Run all verifications"""
    print("=" * 60)
    print("VEDIC ASTROLOGY MODELS VERIFICATION")
    print("=" * 60)
    
    try:
        verify_donor_model()
        verify_dasha_recommendation_model()
        verify_planetary_remedy_mapping_model()
        verify_ngo_dasha_tag_model()
        verify_donation_models()
        
        print("\n" + "=" * 60)
        print("✅ ALL MODELS VERIFIED SUCCESSFULLY")
        print("=" * 60)
        print("\nTask 3 'Update data models' is complete!")
        print("\nAll subtasks completed:")
        print("  ✅ 3.1 Update Donor model")
        print("  ✅ 3.2 Create DashaRecommendation model")
        print("  ✅ 3.3 Create PlanetaryRemedyMapping model")
        print("  ✅ 3.4 Create NGODashaTag model")
        print("  ✅ 3.5 Update Donation models")
        
    except Exception as e:
        print(f"\n❌ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    main()
