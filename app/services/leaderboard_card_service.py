from __future__ import annotations

from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile

from PIL import Image, ImageDraw, ImageFont

from app.services.analytics_service import LeaderboardEntry, Period
from app.ui.text import normalize_display_name, text_direction


class LeaderboardCardService:
    """Generate a shareable Algeria Reads winners card.

    The renderer intentionally uses only local fonts and assets so scheduled
    publishing keeps working without internet access.
    """

    WIDTH = 1200
    ROW_HEIGHT = 105
    HEADER_HEIGHT = 280
    FOOTER_HEIGHT = 120

    PERIOD_TITLES: dict[Period, str] = {
        "daily": "أفضل 10 قرّاء اليوم",
        "weekly": "أفضل 10 قرّاء الأسبوع",
        "monthly": "أفضل 10 قرّاء الشهر",
    }

    @staticmethod
    def _rtl(text: str) -> str:
        return str(text)

    @staticmethod
    def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
        ]
        for path in candidates:
            if Path(path).exists():
                return ImageFont.truetype(path, size=size)
        return ImageFont.load_default()

    def render(
        self,
        *,
        period: Period,
        start: date,
        end: date,
        entries: list[LeaderboardEntry],
    ) -> Path:
        visible = entries[:10]
        height = self.HEADER_HEIGHT + max(len(visible), 1) * self.ROW_HEIGHT + self.FOOTER_HEIGHT
        image = Image.new("RGB", (self.WIDTH, height), "#F7F4EA")
        draw = ImageDraw.Draw(image)

        green = "#0F6B43"
        dark = "#17352A"
        gold = "#C59B32"
        light_green = "#DCEADF"
        muted = "#64756D"

        draw.rounded_rectangle((35, 30, self.WIDTH - 35, 235), radius=34, fill=green)
        draw.text((self.WIDTH - 80, 62), self._rtl("الجزائر تقرأ"), anchor="ra", font=self._font(56, True), fill="white", direction="rtl", language="ar")
        draw.text((self.WIDTH - 80, 135), self._rtl(self.PERIOD_TITLES[period]), anchor="ra", font=self._font(40, True), fill="#FBE7A6", direction="rtl", language="ar")
        range_text = start.strftime("%Y-%m-%d") if period == "daily" else f"{start:%Y-%m-%d}  -  {end:%Y-%m-%d}"
        draw.text((80, 185), range_text, anchor="la", font=self._font(26), fill="white")

        y = self.HEADER_HEIGHT
        medals = {1: "1", 2: "2", 3: "3"}
        if not visible:
            draw.text((self.WIDTH / 2, y + 45), self._rtl("لا توجد قراءات مؤهلة في هذه الفترة"), anchor="mm", font=self._font(34, True), fill=muted, direction="rtl", language="ar")
        else:
            for entry in visible:
                bg = "#FFF9E8" if entry.position <= 3 else (light_green if entry.position % 2 == 0 else "white")
                draw.rounded_rectangle((55, y + 8, self.WIDTH - 55, y + self.ROW_HEIGHT - 8), radius=22, fill=bg)
                circle_fill = gold if entry.position <= 3 else green
                draw.ellipse((75, y + 24, 135, y + 84), fill=circle_fill)
                draw.text((105, y + 54), medals.get(entry.position, str(entry.position)), anchor="mm", font=self._font(27, True), fill="white")

                safe_name = normalize_display_name(entry.full_name, max_length=34)
                name_direction = text_direction(safe_name)
                draw.text(
                    (self.WIDTH - 90, y + 31),
                    safe_name,
                    anchor="ra",
                    font=self._font(32, True),
                    fill=dark,
                    direction=name_direction,
                    language="ar" if name_direction == "rtl" else None,
                )
                stats = f"{entry.xp} XP   |   {entry.pages} صفحة   |   {entry.readings} قراءة"
                draw.text((self.WIDTH - 90, y + 70), self._rtl(stats), anchor="ra", font=self._font(23), fill=muted, direction="rtl", language="ar")
                draw.text((165, y + 54), f"Lv.{entry.level}", anchor="lm", font=self._font(24, True), fill=green)
                y += self.ROW_HEIGHT

        footer_y = height - self.FOOTER_HEIGHT
        draw.line((70, footer_y, self.WIDTH - 70, footer_y), fill="#C9D8CF", width=2)
        draw.text((self.WIDTH / 2, footer_y + 48), self._rtl("مبارك للفائزين، وأسبوع جديد يبدأ الآن"), anchor="mm", font=self._font(28, True), fill=green, direction="rtl", language="ar")
        draw.text((self.WIDTH / 2, footer_y + 86), "#AlgeriaReads  #الجزائر_تقرأ", anchor="mm", font=self._font(21), fill=muted)

        temp = NamedTemporaryFile(prefix=f"algeria_reads_{period}_", suffix=".png", delete=False)
        temp.close()
        output = Path(temp.name)
        image.save(output, format="PNG", optimize=True)
        return output
