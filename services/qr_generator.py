import qrcode
from io import BytesIO
import asyncio

class QRService:
    @staticmethod
    def generate_upi_string(vpa: str, name: str, amount: float = 0, currency: str = "INR", note: str = ""):
        """Generates a standard UPI payment string."""
        base = f"upi://pay?pa={vpa}&pn={name}&cu={currency}"
        if amount > 0:
            base += f"&am={amount}"
        if note:
            base += f"&tn={note}"
        return base

    @staticmethod
    async def generate_qr_image(data: str) -> BytesIO:
        """Generates a QR code image in memory."""
        def _make():
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            bio = BytesIO()
            img.save(bio, "PNG")
            bio.seek(0)
            return bio

        return await asyncio.to_thread(_make)

qr_service = QRService()
