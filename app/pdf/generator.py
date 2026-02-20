"""PDF generator using WeasyPrint (HTML → PDF, no browser binary needed).

WeasyPrint requires system libraries (pango, gobject, cairo) which are installed
in Docker but may not be available locally on macOS. The import is lazy so the
rest of the app works without these libraries.
"""

import base64
from datetime import datetime
from pathlib import Path

import structlog
from jinja2 import Environment, FileSystemLoader

from app.config import settings
from app.schemas.questionnaire import QuestionnaireInput
from app.schemas.recommendation import RecommendationOutput
from app.schemas.soil import SimpleSoilInput

logger = structlog.get_logger()

TEMPLATES_DIR = Path(__file__).parent / "templates"


def _check_weasyprint() -> bool:
    """Check if WeasyPrint can be imported (requires system libraries)."""
    try:
        from weasyprint import HTML  # noqa: F401

        return True
    except (ImportError, OSError):
        return False


WEASYPRINT_AVAILABLE = _check_weasyprint()


class PDFGenerator:
    """Generate branded recommendation PDFs using WeasyPrint."""

    def __init__(self) -> None:
        self.env = Environment(
            loader=FileSystemLoader(str(TEMPLATES_DIR)),
            autoescape=True,
        )
        self._logo_base64: str | None = None

    @property
    def is_available(self) -> bool:
        return WEASYPRINT_AVAILABLE

    def _get_logo_base64(self) -> str:
        if self._logo_base64 is None:
            logo_path = settings.assets_dir / "yield-innovations-logo.png"
            if logo_path.exists():
                with open(logo_path, "rb") as f:
                    self._logo_base64 = base64.b64encode(f.read()).decode()
            else:
                self._logo_base64 = ""
                logger.warning("Logo file not found", path=str(logo_path))
        return self._logo_base64

    def render_html(
        self,
        output: RecommendationOutput,
        questionnaire: QuestionnaireInput,
        soil: SimpleSoilInput,
        narrative: dict,
    ) -> str:
        """Render the recommendation HTML (useful even without WeasyPrint)."""
        css_path = TEMPLATES_DIR / "base.css"
        css = css_path.read_text() if css_path.exists() else ""

        template = self.env.get_template("recommendation.html")
        return template.render(
            css=css,
            logo_base64=self._get_logo_base64(),
            date=datetime.now().strftime("%B %d, %Y"),
            farmer_name=questionnaire.farmer_name,
            farm_name=questionnaire.farm_name,
            crop_type=questionnaire.crop_type.value,
            total_acres=questionnaire.total_acres,
            equipment=", ".join(e.value.replace("_", " ").title() for e in questionnaire.equipment),
            sprayer=questionnaire.sprayer_ownership.value.replace("_", " ").title(),
            nitrogen_approach=(
                questionnaire.nitrogen_approach.value.replace("_", " ").title()
                if questionnaire.nitrogen_approach
                else None
            ),
            soil=soil,
            recommendations=output.recommendations,
            narrative=narrative,
        )

    def generate(
        self,
        output: RecommendationOutput,
        questionnaire: QuestionnaireInput,
        soil: SimpleSoilInput,
        narrative: dict,
        output_path: Path | None = None,
    ) -> Path:
        """Generate a PDF recommendation document.

        Returns the path to the generated PDF file.
        Raises RuntimeError if WeasyPrint is not available.
        """
        if not self.is_available:
            raise RuntimeError(
                "WeasyPrint is not available. Install system libraries: "
                "brew install pango libffi (macOS) or use Docker."
            )

        from weasyprint import HTML

        if output_path is None:
            settings.generated_dir.mkdir(parents=True, exist_ok=True)
            filename = f"recommendation-{output.session_id[:8]}-{datetime.now().strftime('%Y%m%d')}.pdf"
            output_path = settings.generated_dir / filename

        html_content = self.render_html(output, questionnaire, soil, narrative)

        html = HTML(string=html_content)
        html.write_pdf(str(output_path))

        logger.info("PDF generated", path=str(output_path), size_kb=output_path.stat().st_size / 1024)
        return output_path


# Singleton
pdf_generator = PDFGenerator()
