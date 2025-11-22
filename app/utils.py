import pdfkit

PDFKIT_CONFIG = pdfkit.configuration(
    wkhtmltopdf=r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
)

def generate_pdf(html_content: str, output_path: str) -> bool:
    """
    Generate a PDF from HTML content using wkhtmltopdf.
    """
    try:
        pdfkit.from_string(html_content, output_path, configuration=PDFKIT_CONFIG)
        print(f"✅ PDF generated successfully at {output_path}")
        return True
    except Exception as e:
        print(f"❌ PDF generation failed: {e}")
        return False