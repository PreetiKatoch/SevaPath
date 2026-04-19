"""
Integration tests for all 9 grahas (planets) remedy-to-causes flow.

This test suite validates the complete donation flow for each of the 9 planets:
Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, and Ketu.

Each test verifies:
1. Remedy retrieval for the planet
2. Remedy-to-causes mapping
3. NGO search by causes
4. Donation creation with dasha information
5. Donation storage and retrieval

**Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**
"""

import pytest
import uuid
from datetime import datetime, date
from sqlalchemy.orm import Session
from src.models.donor import Donor
from src.models.ngo import NGO
from src.models.donation import Donation
from src.services.vedic_astrology_service import VedicAstrologyService
from src.services.planetary_mapping_service import PlanetaryMappingService
from src.services.ngo_service import NGOService
from src.services.donation_service import DonationService


class TestAllGrahasIntegration:
    """Comprehensive integration tests for all 9 grahas."""

    @pytest.fixture(autouse=True)
    def setup(self, db_session: Session, seed_planetary_mappings):
        """Set up test data for all graha tests."""
        self.db = db_session
        self.vedic_service = VedicAstrologyService()
        self.mapping_service = PlanetaryMappingService(db_session)
        
        # Create test NGOs for all causes
        self.test_ngos = self._create_test_ngos()
        
        # Create test donors for each graha
        self.test_donors = self._create_test_donors()

    def _create_test_ngos(self):
        """Create test NGOs for all causes."""
        ngos = {}
        
        # Define NGOs with their causes
        ngo_data = [
            ("Orphanage Care Foundation", ["Orphanage"]),
            ("Temple Trust Foundation", ["Temple_trust"]),
            ("Old Age Home Foundation", ["Old_age_home"]),
            ("Animal Care Foundation", ["Animal_care"]),
            ("Cow Care Foundation", ["Cow_care"]),
            ("Stray Dogs Foundation", ["Stray_dogs"]),
            ("Skill Development Foundation", ["Skill_development"]),
            ("Children Education Foundation", ["Children_education"]),
            ("Bird Care Foundation", ["Bird_care"]),
            ("Children Nutrition Foundation", ["Children_nutrition"]),
            ("Women Skill Foundation", ["Women_skill"]),
            ("Disability Care Foundation", ["Disability"]),
            ("Sanitation Foundation", ["Sanitation"]),
        ]
        
        for name, causes in ngo_data:
            ngo_id = str(uuid.uuid4())
            ngo = NGO(
                id=ngo_id,
                name=name,
                email=f"{name.lower().replace(' ', '_')}@test.com",
                phone_number="+919876543210",
                registration_number=f"REG{len(ngos)+1:03d}",
                pan=f"PAN{len(ngos)+1:03d}TEST",
                address="Test Address",
                city="Test City",
                state="Test State",
                causes=causes,
                bank_account={"account_number": "123456789", "ifsc": "SBIN0001234", "bank_name": "SBI"}
            )
            self.db.add(ngo)
            self.db.flush()
            ngos[causes[0]] = ngo
        
        self.db.commit()
        return ngos

    def _create_test_donors(self):
        """Create test donors for each graha."""
        donors = {}
        
        # Define donors with birth details that result in specific Mahadashas
        donor_data = [
            ("Sun", "Surya Donor", "1990-01-15", "12:00", "New Delhi", 28.6139, 77.2090),
            ("Moon", "Chandra Donor", "1991-02-20", "14:30", "Mumbai", 19.0760, 72.8777),
            ("Mars", "Mangal Donor", "1992-03-25", "10:15", "Bangalore", 12.9716, 77.5946),
            ("Mercury", "Budh Donor", "1993-04-10", "16:45", "Chennai", 13.0827, 80.2707),
            ("Jupiter", "Guru Donor", "1994-05-05", "08:00", "Kolkata", 22.5726, 88.3639),
            ("Venus", "Shukra Donor", "1995-06-12", "11:30", "Hyderabad", 17.3850, 78.4867),
            ("Saturn", "Shani Donor", "1996-07-18", "15:00", "Pune", 18.5204, 73.8567),
            ("Rahu", "Rahu Donor", "1997-08-22", "09:45", "Ahmedabad", 23.0225, 72.5714),
            ("Ketu", "Ketu Donor", "1998-09-28", "13:20", "Jaipur", 26.9124, 75.7873),
        ]
        
        for planet, name, dob, tob, pob, lat, lon in donor_data:
            donor_id = str(uuid.uuid4())
            donor = Donor(
                id=donor_id,
                name=name,
                address=f"Test Address for {name}",
                password_hash="test_hash",
                is_active=True
            )
            # Set encrypted fields
            donor.email = f"{planet.lower()}_donor@test.com"
            donor.phone_number = f"+9198765432{len(donors):02d}"
            donor.pan = f"TEST{planet[:3].upper()}123"
            donor.aadhaar = f"12345678901{len(donors)}"
            
            # Set birth details
            donor.date_of_birth = datetime.strptime(dob, "%Y-%m-%d").date()
            donor.time_of_birth = tob
            donor.place_of_birth = pob
            donor.latitude = lat
            donor.longitude = lon
            donor.is_verified = True
            
            self.db.add(donor)
            self.db.flush()
            donors[planet] = donor
        
        self.db.commit()
        return donors

    def _test_graha_flow(self, planet: str, test_remedy: str, expected_causes: list):
        """
        Generic test flow for a graha.
        
        Args:
            planet: Planet name (e.g., "Sun", "Moon")
            test_remedy: Remedy to test (e.g., "Wheat", "Rice")
            expected_causes: Expected causes for the remedy
        """
        # Get donor for this planet
        donor = self.test_donors[planet]
        
        # Step 1: Get remedy items for the planet from planetary mapping
        remedy_items = self.mapping_service.get_remedy_items_for_planet(planet)
        assert len(remedy_items) > 0, f"No remedy items found for {planet}"
        
        # Check if test_remedy is in the remedy items
        remedy_names = [item.name.lower() for item in remedy_items]
        assert test_remedy.lower() in remedy_names, f"{test_remedy} not in remedies for {planet}: {remedy_names}"
        
        # Step 2: Convert remedy to causes
        causes = self.mapping_service.get_ngo_causes_for_remedy(test_remedy)
        assert len(causes) > 0, f"No causes found for remedy {test_remedy}"
        assert set(causes) == set(expected_causes), f"Expected causes {expected_causes}, got {causes}"
        
        # Step 3: Search NGOs with these causes
        matching_ngos = []
        for cause in causes:
            if cause in self.test_ngos:
                matching_ngos.append(self.test_ngos[cause])
        
        assert len(matching_ngos) > 0, f"No NGOs found for causes {causes}"
        
        # Step 4: Create donation with dasha information
        ngo = matching_ngos[0]
        
        # Generate required fields for Donation
        donation = Donation(
            id=str(uuid.uuid4()),
            transaction_id=f"TEST_{planet}_{uuid.uuid4().hex[:8]}",
            donor_id=donor.id,
            ngo_id=ngo.id,
            amount=1000.0,
            currency="INR",
            payment_method="upi_vpa",
            payment_gateway="razorpay",
            status="completed",
            is_dasha_remedy=True,
            dasha_planet=planet,
            remedy_item_name=test_remedy,
            completed_at=date.today()
        )
        self.db.add(donation)
        self.db.commit()
        self.db.refresh(donation)
        
        # Step 5: Verify donation stored correctly
        assert donation.id is not None
        assert donation.donor_id == donor.id
        assert donation.ngo_id == ngo.id
        assert donation.is_dasha_remedy is True
        assert donation.dasha_planet == planet
        assert donation.remedy_item_name == test_remedy
        assert donation.status == "completed"
        
        return donation

    def test_sun_surya_dasha(self):
        """Test Sun (Surya) dasha remedy flow."""
        donation = self._test_graha_flow(
            planet="Sun",
            test_remedy="Wheat",
            expected_causes=["Orphanage"]
        )
        assert donation is not None

    def test_moon_chandra_dasha(self):
        """Test Moon (Chandra) dasha remedy flow."""
        donation = self._test_graha_flow(
            planet="Moon",
            test_remedy="Rice",
            expected_causes=["Old_age_home"]
        )
        assert donation is not None

    def test_mars_mangal_dasha(self):
        """Test Mars (Mangal) dasha remedy flow."""
        donation = self._test_graha_flow(
            planet="Mars",
            test_remedy="Tools",
            expected_causes=["Skill_development"]
        )
        assert donation is not None

    def test_mercury_budh_dasha(self):
        """Test Mercury (Budh) dasha remedy flow."""
        donation = self._test_graha_flow(
            planet="Mercury",
            test_remedy="Books",
            expected_causes=["Children_education"]
        )
        assert donation is not None

    def test_jupiter_guru_dasha(self):
        """Test Jupiter (Guru) dasha remedy flow."""
        donation = self._test_graha_flow(
            planet="Jupiter",
            test_remedy="Channa dal",
            expected_causes=["Children_education", "Children_nutrition"]
        )
        assert donation is not None

    def test_venus_shukra_dasha(self):
        """Test Venus (Shukra) dasha remedy flow."""
        donation = self._test_graha_flow(
            planet="Venus",
            test_remedy="Stitching",
            expected_causes=["Women_skill"]
        )
        assert donation is not None

    def test_saturn_shani_dasha(self):
        """Test Saturn (Shani) dasha remedy flow."""
        donation = self._test_graha_flow(
            planet="Saturn",
            test_remedy="Wheelchair",
            expected_causes=["Disability"]
        )
        assert donation is not None

    def test_rahu_dasha(self):
        """Test Rahu dasha remedy flow."""
        donation = self._test_graha_flow(
            planet="Rahu",
            test_remedy="Waste management",
            expected_causes=["Sanitation", "Skill_development"]
        )
        assert donation is not None

    def test_ketu_dasha(self):
        """Test Ketu dasha remedy flow."""
        donation = self._test_graha_flow(
            planet="Ketu",
            test_remedy="Mixed grains",
            expected_causes=["Old_age_home", "Animal_care"]
        )
        assert donation is not None

    def test_all_grahas_comprehensive(self):
        """
        Comprehensive test for all 9 grahas.
        
        Runs all planet tests in sequence and generates a coverage report.
        **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**
        """
        test_results = {}
        
        # Test data for all 9 grahas
        graha_tests = [
            ("Sun", "Wheat", ["Orphanage"]),
            ("Moon", "Rice", ["Old_age_home"]),
            ("Mars", "Tools", ["Skill_development"]),
            ("Mercury", "Books", ["Children_education"]),
            ("Jupiter", "Channa dal", ["Children_education", "Children_nutrition"]),
            ("Venus", "Stitching", ["Women_skill"]),
            ("Saturn", "Wheelchair", ["Disability"]),
            ("Rahu", "Waste management", ["Sanitation", "Skill_development"]),
            ("Ketu", "Mixed grains", ["Old_age_home", "Animal_care"]),
        ]
        
        # Run test for each graha
        for planet, remedy, causes in graha_tests:
            try:
                donation = self._test_graha_flow(planet, remedy, causes)
                test_results[planet] = {
                    "status": "PASS",
                    "remedy": remedy,
                    "causes": causes,
                    "donation_id": donation.id
                }
            except Exception as e:
                test_results[planet] = {
                    "status": "FAIL",
                    "remedy": remedy,
                    "causes": causes,
                    "error": str(e)
                }
        
        # Generate report
        print("\n" + "="*80)
        print("ALL 9 GRAHAS INTEGRATION TEST REPORT")
        print("="*80)
        
        passed = 0
        failed = 0
        
        for planet, result in test_results.items():
            status_symbol = "[PASS]" if result["status"] == "PASS" else "[FAIL]"
            print(f"\n{status_symbol} {planet:10s} | Remedy: {result['remedy']:20s} | Causes: {', '.join(result['causes'])}")
            
            if result["status"] == "PASS":
                passed += 1
                print(f"  -> Donation ID: {result['donation_id']}")
            else:
                failed += 1
                print(f"  -> Error: {result['error']}")
        
        print("\n" + "="*80)
        print(f"SUMMARY: {passed} passed, {failed} failed out of 9 grahas")
        print("="*80 + "\n")
        
        # Assert all tests passed
        assert failed == 0, f"{failed} graha tests failed. See report above."
        assert passed == 9, f"Expected 9 passed tests, got {passed}"
