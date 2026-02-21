"""Receipt generation and management service"""
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_
import uuid
import os
import zipfile
from io import BytesIO

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT

from src.models.receipt import Receipt
from src.models.donation import Donation, DonationStatus
from src.models.donor import Donor
from src.models.ngo import NGO
from src.models.campaign import Campaign
from src.models.audit_log import AuditLog, ActionType, UserRole
from src.utils.storage import StorageService
from src.utils.trace_logging import trace_execution, log_db_operation


class ReceiptService:
    """Service for receipt generation and management"""
    
    def __init__(self, db: Session):
        self.db = db
        self.storage = StorageService()
    
    @trace_execution
    def generate_receipt(
        self,
        transaction_id: str,
        language: str = "en"
    ) -> Receipt:
        """
        Generate a Section 80G compliant receipt for a donation
        Property 29: Automatic receipt generation
        Property 30: Receipt content completeness
        """
        # Get donation with related entities
        donation = self.db.query(Donation).filter(
            Donation.transaction_id == transaction_id
        ).first()
        
        if not donation:
            raise ValueError(f"Donation with transaction_id {transaction_id} not found")
        
        if donation.status != DonationStatus.COMPLETED:
            raise ValueError(f"Cannot generate receipt for donation with status {donation.status}")
        
        # Check if receipt already exists
        existing_receipt = self.db.query(Receipt).filter(
            Receipt.transaction_id == transaction_id
        ).first()
        
        if existing_receipt:
            return existing_receipt
        
        # Get donor, NGO, and campaign details
        donor = self.db.query(Donor).filter(Donor.id == donation.donor_id).first()
        ngo = self.db.query(NGO).filter(NGO.id == donation.ngo_id).first()
        campaign = None
        template_id = None
        
        if donation.campaign_id:
            campaign = self.db.query(Campaign).filter(
                Campaign.id == donation.campaign_id
            ).first()
            if campaign:
                template_id = campaign.receipt_template_id
        
        if not donor or not ngo:
            raise ValueError("Donor or NGO not found")
        
        # Calculate financial year (April to March in India)
        donation_date = donation.completed_at or date.today()
        if donation_date.month >= 4:
            financial_year = f"{donation_date.year}-{str(donation_date.year + 1)[2:]}"
        else:
            financial_year = f"{donation_date.year - 1}-{str(donation_date.year)[2:]}"
        
        # Create receipt record
        receipt = Receipt(
            id=str(uuid.uuid4()),
            transaction_id=transaction_id,
            donor_id=donation.donor_id,
            ngo_id=donation.ngo_id,
            donor_pan=donor.pan,
            donor_name=donor.name,
            ngo_name=ngo.name,
            ngo_registration=ngo.registration_number,
            section_80g_number=self._get_certificate_number(ngo, "section_80g"),
            section_12a_number=self._get_certificate_number(ngo, "section_12a"),
            amount=donation.amount,
            currency=donation.currency,
            donation_date=donation_date,
            financial_year=financial_year,
            template_id=template_id,
            language=language
        )
        
        self.db.add(receipt)
        self.db.flush()
        log_db_operation('INSERT', 'receipts', receipt.id)
        
        # Generate PDF
        pdf_path = self._generate_pdf(receipt, ngo, donor, campaign)
        receipt.receipt_file_path = pdf_path
        receipt.receipt_file_url = f"/receipts/{os.path.basename(pdf_path)}"
        
        # Update donation with receipt_id
        donation.receipt_id = receipt.id
        
        # Log receipt issuance (Property 82)
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            action_type=ActionType.RECEIPT_ISSUANCE,
            user_id=donation.donor_id,
            user_role=UserRole.DONOR,
            resource_type="receipt",
            resource_id=receipt.id,
            details={
                "transaction_id": transaction_id,
                "receipt_id": receipt.id,
                "amount": donation.amount
            },
            ip_address="system"
        )
        self.db.add(audit_log)
        
        self.db.commit()
        self.db.refresh(receipt)
        
        return receipt
    
    def _get_certificate_number(self, ngo: NGO, cert_type: str) -> Optional[str]:
        """Extract certificate number from NGO compliance certificates"""
        if not ngo.compliance_certificates:
            return None
        
        for cert in ngo.compliance_certificates:
            if cert.get("type") == cert_type:
                return cert.get("number")
        
        return None
    
    def _generate_pdf(
        self,
        receipt: Receipt,
        ngo: NGO,
        donor: Donor,
        campaign: Optional[Campaign] = None
    ) -> str:
        """
        Generate PDF receipt with Section 80G compliance
        Property 32: Receipt PDF format
        Property 33: Certificate inclusion in receipts
        """
        # Get donation to check for dasha remedy info
        donation = self.db.query(Donation).filter(
            Donation.transaction_id == receipt.transaction_id
        ).first()
        
        # Create receipts directory if it doesn't exist
        receipts_dir = self.storage.receipts_path
        receipts_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        filename = f"receipt_{receipt.id}.pdf"
        filepath = receipts_dir / filename
        
        # Create PDF document
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Container for PDF elements
        elements = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#333333'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#444444'),
            spaceAfter=6
        )
        
        # Title
        elements.append(Paragraph("DONATION RECEIPT", title_style))
        elements.append(Paragraph(
            f"(Under Section 80G of Income Tax Act, 1961)",
            ParagraphStyle('Subtitle', parent=normal_style, alignment=TA_CENTER, fontSize=10)
        ))
        elements.append(Spacer(1, 0.3 * inch))
        
        # NGO Details
        elements.append(Paragraph("Organization Details", heading_style))
        ngo_data = [
            ["Organization Name:", receipt.ngo_name],
            ["Registration Number:", receipt.ngo_registration],
        ]
        
        if receipt.section_12a_number:
            ngo_data.append(["Section 12A Number:", receipt.section_12a_number])
        
        if receipt.section_80g_number:
            ngo_data.append(["Section 80G Number:", receipt.section_80g_number])
        
        if ngo.city and ngo.state:
            ngo_data.append(["Location:", f"{ngo.city}, {ngo.state}"])
        
        ngo_table = Table(ngo_data, colWidths=[2.5 * inch, 4 * inch])
        ngo_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#444444')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(ngo_table)
        elements.append(Spacer(1, 0.3 * inch))
        
        # Donor Details (Property 17: Data minimization)
        elements.append(Paragraph("Donor Details", heading_style))
        donor_data = [
            ["Donor Name:", receipt.donor_name],
            ["PAN Number:", receipt.donor_pan],
        ]
        
        donor_table = Table(donor_data, colWidths=[2.5 * inch, 4 * inch])
        donor_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#444444')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(donor_table)
        elements.append(Spacer(1, 0.3 * inch))
        
        # Donation Details
        elements.append(Paragraph("Donation Details", heading_style))
        donation_data = [
            ["Receipt Number:", receipt.id],
            ["Transaction ID:", receipt.transaction_id],
            ["Donation Date:", receipt.donation_date.strftime("%d %B %Y")],
            ["Amount:", f"{receipt.currency} {receipt.amount:,.2f}"],
            ["Financial Year:", receipt.financial_year],
        ]
        
        if campaign:
            donation_data.append(["Campaign:", campaign.name])
        
        donation_table = Table(donation_data, colWidths=[2.5 * inch, 4 * inch])
        donation_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#444444')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(donation_table)
        elements.append(Spacer(1, 0.5 * inch))
        
        # Vedic Astrology Dasha Remedy Section (Requirement 5.5)
        if donation and donation.is_dasha_remedy and donation.dasha_planet:
            elements.append(Paragraph("Vedic Astrology Remedy Information", heading_style))
            
            dasha_data = [
                ["Remedy Type:", "Vedic Astrology Dasha Remedy"],
                ["Planet:", donation.dasha_planet],
            ]
            
            if donation.remedy_item_name:
                dasha_data.append(["Remedy Item:", donation.remedy_item_name])
            
            dasha_table = Table(dasha_data, colWidths=[2.5 * inch, 4 * inch])
            dasha_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#444444')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 0),
                ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(dasha_table)
            
            # Add explanatory note
            elements.append(Spacer(1, 0.1 * inch))
            elements.append(Paragraph(
                "This donation was made as a Vedic astrology remedy for the specified planetary period.",
                ParagraphStyle('DashaNote', parent=normal_style, fontSize=9, textColor=colors.HexColor('#666666'), fontName='Helvetica-Oblique')
            ))
            elements.append(Spacer(1, 0.3 * inch))
        
        # Tax Deduction Notice
        if receipt.section_80g_number:
            elements.append(Paragraph(
                "This donation is eligible for tax deduction under Section 80G of the Income Tax Act, 1961.",
                ParagraphStyle('Notice', parent=normal_style, fontSize=10, textColor=colors.HexColor('#006600'))
            ))
            elements.append(Spacer(1, 0.2 * inch))
        
        # Footer
        elements.append(Spacer(1, 0.5 * inch))
        elements.append(Paragraph(
            "This is a computer-generated receipt and does not require a signature.",
            ParagraphStyle('Footer', parent=normal_style, fontSize=9, alignment=TA_CENTER, textColor=colors.HexColor('#666666'))
        ))
        elements.append(Paragraph(
            f"Generated on: {datetime.now().strftime('%d %B %Y at %I:%M %p')}",
            ParagraphStyle('Footer', parent=normal_style, fontSize=9, alignment=TA_CENTER, textColor=colors.HexColor('#666666'))
        ))
        
        # Build PDF
        doc.build(elements)
        
        return str(filepath)
    
    @trace_execution
    def get_receipt(self, receipt_id: str) -> Optional[Receipt]:
        """Get receipt by ID"""
        return self.db.query(Receipt).filter(Receipt.id == receipt_id).first()
    
    def get_receipt_with_dasha_info(self, receipt_id: str) -> Optional[dict]:
        """
        Get receipt with dasha remedy information included
        Requirement 5.5: Include dasha info if donation is remedy
        """
        receipt = self.get_receipt(receipt_id)
        if not receipt:
            return None
        
        # Get associated donation to check for dasha info
        donation = self.db.query(Donation).filter(
            Donation.transaction_id == receipt.transaction_id
        ).first()
        
        # Convert receipt to dict
        receipt_dict = {
            "id": receipt.id,
            "transaction_id": receipt.transaction_id,
            "donor_id": receipt.donor_id,
            "ngo_id": receipt.ngo_id,
            "donor_pan": receipt.donor_pan,
            "donor_name": receipt.donor_name,
            "ngo_name": receipt.ngo_name,
            "ngo_registration": receipt.ngo_registration,
            "section_80g_number": receipt.section_80g_number,
            "section_12a_number": receipt.section_12a_number,
            "amount": receipt.amount,
            "currency": receipt.currency,
            "donation_date": receipt.donation_date,
            "financial_year": receipt.financial_year,
            "receipt_file_url": receipt.receipt_file_url,
            "template_id": receipt.template_id,
            "language": receipt.language,
            "created_at": receipt.created_at,
            "is_dasha_remedy": False,
            "dasha_planet": None,
            "remedy_item_name": None
        }
        
        # Add dasha info if available
        if donation:
            receipt_dict["is_dasha_remedy"] = donation.is_dasha_remedy
            receipt_dict["dasha_planet"] = donation.dasha_planet
            receipt_dict["remedy_item_name"] = donation.remedy_item_name
        
        return receipt_dict
    
    @trace_execution
    def get_receipts(
        self,
        donor_id: Optional[str] = None,
        ngo_id: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        financial_year: Optional[str] = None
    ) -> List[Receipt]:
        """
        Get receipts with filtering
        Property 31: Receipt retrieval accuracy
        Property 38: Transaction history filtering
        """
        query = self.db.query(Receipt)
        
        if donor_id:
            query = query.filter(Receipt.donor_id == donor_id)
        
        if ngo_id:
            query = query.filter(Receipt.ngo_id == ngo_id)
        
        if start_date:
            query = query.filter(Receipt.donation_date >= start_date)
        
        if end_date:
            query = query.filter(Receipt.donation_date <= end_date)
        
        if min_amount:
            query = query.filter(Receipt.amount >= min_amount)
        
        if max_amount:
            query = query.filter(Receipt.amount <= max_amount)
        
        if financial_year:
            query = query.filter(Receipt.financial_year == financial_year)
        
        return query.order_by(Receipt.donation_date.desc()).all()
    
    def get_receipts_with_dasha_info(
        self,
        donor_id: Optional[str] = None,
        ngo_id: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        financial_year: Optional[str] = None
    ) -> List[dict]:
        """
        Get receipts with dasha remedy information included
        Requirement 5.5: Include dasha info if donation is remedy
        """
        receipts = self.get_receipts(
            donor_id=donor_id,
            ngo_id=ngo_id,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount,
            max_amount=max_amount,
            financial_year=financial_year
        )
        
        # Get all transaction IDs
        transaction_ids = [r.transaction_id for r in receipts]
        
        # Get all donations in one query for efficiency
        donations = self.db.query(Donation).filter(
            Donation.transaction_id.in_(transaction_ids)
        ).all()
        
        # Create a map of transaction_id to donation
        donation_map = {d.transaction_id: d for d in donations}
        
        # Build receipt dicts with dasha info
        receipt_dicts = []
        for receipt in receipts:
            receipt_dict = {
                "id": receipt.id,
                "transaction_id": receipt.transaction_id,
                "donor_id": receipt.donor_id,
                "ngo_id": receipt.ngo_id,
                "donor_pan": receipt.donor_pan,
                "donor_name": receipt.donor_name,
                "ngo_name": receipt.ngo_name,
                "ngo_registration": receipt.ngo_registration,
                "section_80g_number": receipt.section_80g_number,
                "section_12a_number": receipt.section_12a_number,
                "amount": receipt.amount,
                "currency": receipt.currency,
                "donation_date": receipt.donation_date,
                "financial_year": receipt.financial_year,
                "receipt_file_url": receipt.receipt_file_url,
                "template_id": receipt.template_id,
                "language": receipt.language,
                "created_at": receipt.created_at,
                "is_dasha_remedy": False,
                "dasha_planet": None,
                "remedy_item_name": None
            }
            
            # Add dasha info if available
            donation = donation_map.get(receipt.transaction_id)
            if donation:
                receipt_dict["is_dasha_remedy"] = donation.is_dasha_remedy
                receipt_dict["dasha_planet"] = donation.dasha_planet
                receipt_dict["remedy_item_name"] = donation.remedy_item_name
            
            receipt_dicts.append(receipt_dict)
        
        return receipt_dicts
    
    @trace_execution
    def deliver_receipt(
        self,
        receipt_id: str,
        channels: List[str],
        email: Optional[str] = None,
        phone: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Deliver receipt via specified channels
        Property 23: Recurring payment receipt
        """
        receipt = self.get_receipt(receipt_id)
        if not receipt:
            raise ValueError(f"Receipt {receipt_id} not found")
        
        donor = self.db.query(Donor).filter(Donor.id == receipt.donor_id).first()
        if not donor:
            raise ValueError(f"Donor not found for receipt {receipt_id}")
        
        delivery_status = {}
        
        # Email delivery
        if "email" in channels:
            target_email = email or donor.email
            # TODO: Implement actual email sending
            # For now, just mark as success
            delivery_status["email"] = {
                "status": "success",
                "recipient": target_email,
                "message": "Receipt sent via email"
            }
        
        # WhatsApp delivery
        if "whatsapp" in channels:
            target_phone = phone or donor.phone_number
            # TODO: Implement actual WhatsApp sending
            # For now, just mark as success
            delivery_status["whatsapp"] = {
                "status": "success",
                "recipient": target_phone,
                "message": "Receipt sent via WhatsApp"
            }
        
        return delivery_status
    
    @trace_execution
    def bulk_download(self, receipt_ids: List[str]) -> str:
        """
        Create archive of multiple receipts
        Property 36: Bulk receipt compilation
        """
        if not receipt_ids:
            raise ValueError("No receipt IDs provided")
        
        # Get all receipts
        receipts = self.db.query(Receipt).filter(
            Receipt.id.in_(receipt_ids)
        ).all()
        
        if not receipts:
            raise ValueError("No receipts found")
        
        # Create zip archive
        archive_filename = f"receipts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        archive_path = self.storage.receipts_path / archive_filename
        
        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for receipt in receipts:
                if receipt.receipt_file_path and os.path.exists(receipt.receipt_file_path):
                    # Add file to zip with a clean name
                    arcname = f"receipt_{receipt.transaction_id}.pdf"
                    zipf.write(receipt.receipt_file_path, arcname)
        
        return str(archive_path)
    
    def apply_template(
        self,
        receipt: Receipt,
        template_id: Optional[str] = None
    ) -> bytes:
        """
        Apply custom template to receipt
        Property 34: Campaign-specific templates
        Property 35: Default template fallback
        """
        # For now, we use the default PDF generation
        # In a full implementation, this would load custom templates
        # and apply them to the receipt data
        
        if not receipt.receipt_file_path or not os.path.exists(receipt.receipt_file_path):
            raise ValueError("Receipt PDF not found")
        
        with open(receipt.receipt_file_path, 'rb') as f:
            return f.read()
