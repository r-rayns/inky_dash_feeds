from enum import Enum


class DisplayType(str, Enum):
    # Inky pHAT, 212x104
    PHAT_212X104_MONO = "phat-212x104-mono"
    PHAT_212X104_RED = "phat-212x104-red"
    PHAT_212X104_YELLOW = "phat-212x104-yellow"

    # Inky pHAT, 250x122
    PHAT_250X122_MONO = "phat-250x122-mono"
    PHAT_250X122_RED = "phat-250x122-red"
    PHAT_250X122_YELLOW = "phat-250x122-yellow"
    PHAT_250X122_REDYELLOW = "phat-250x122-redyellow"

    # Inky wHAT, 400x300
    WHAT_MONO = "what-mono"
    WHAT_RED = "what-red"
    WHAT_YELLOW = "what-yellow"
    WHAT_REDYELLOW = "what-redyellow"

    # Inky Impression, 7-colour ACeP
    IMPRESSION_4IN0_ACEP7 = "impression-4in0-acep7"
    IMPRESSION_5IN7_ACEP7 = "impression-5in7-acep7"
    IMPRESSION_7IN3_ACEP7 = "impression-7in3-acep7"

    # Inky Impression, 6-colour Spectra
    IMPRESSION_4IN0_SPECTRA6 = "impression-4in0-spectra6"
    IMPRESSION_7IN3_SPECTRA6 = "impression-7in3-spectra6"
    IMPRESSION_13IN3_SPECTRA6 = "impression-13in3-spectra6"


PHAT_212X104 = frozenset(
    {
        DisplayType.PHAT_212X104_MONO,
        DisplayType.PHAT_212X104_RED,
        DisplayType.PHAT_212X104_YELLOW,
    }
)


PHAT_250X122 = frozenset(
    {
        DisplayType.PHAT_250X122_MONO,
        DisplayType.PHAT_250X122_RED,
        DisplayType.PHAT_250X122_YELLOW,
        DisplayType.PHAT_250X122_REDYELLOW,
    }
)


# 4" and 5.7" panels, close enough in size (600-640px wide) to share a layout
IMPRESSION_SMALL = frozenset(
    {
        DisplayType.IMPRESSION_4IN0_ACEP7,
        DisplayType.IMPRESSION_4IN0_SPECTRA6,
        DisplayType.IMPRESSION_5IN7_ACEP7,
    }
)


# Width x height in pixels, used for both the page layout and the screenshot
DISPLAY_SIZES: dict[DisplayType, tuple[int, int]] = {
    DisplayType.PHAT_212X104_MONO: (212, 104),
    DisplayType.PHAT_212X104_RED: (212, 104),
    DisplayType.PHAT_212X104_YELLOW: (212, 104),
    DisplayType.PHAT_250X122_MONO: (250, 122),
    DisplayType.PHAT_250X122_RED: (250, 122),
    DisplayType.PHAT_250X122_YELLOW: (250, 122),
    DisplayType.PHAT_250X122_REDYELLOW: (250, 122),
    DisplayType.WHAT_MONO: (400, 300),
    DisplayType.WHAT_RED: (400, 300),
    DisplayType.WHAT_YELLOW: (400, 300),
    DisplayType.WHAT_REDYELLOW: (400, 300),
    DisplayType.IMPRESSION_4IN0_ACEP7: (640, 400),
    DisplayType.IMPRESSION_5IN7_ACEP7: (600, 448),
    DisplayType.IMPRESSION_7IN3_ACEP7: (800, 480),
    DisplayType.IMPRESSION_4IN0_SPECTRA6: (600, 400),
    DisplayType.IMPRESSION_7IN3_SPECTRA6: (800, 480),
    DisplayType.IMPRESSION_13IN3_SPECTRA6: (1600, 1200),
}


class Palette(str, Enum):
    MONO = "mono"
    RED = "red"
    YELLOW = "yellow"
    REDYELLOW = "redyellow"
    ACEP7 = "acep7"
    SPECTRA6 = "spectra6"


PALETTE_MAP = {
    DisplayType.PHAT_212X104_MONO: Palette.MONO,
    DisplayType.PHAT_212X104_RED: Palette.RED,
    DisplayType.PHAT_212X104_YELLOW: Palette.YELLOW,
    DisplayType.PHAT_250X122_MONO: Palette.MONO,
    DisplayType.PHAT_250X122_RED: Palette.RED,
    DisplayType.PHAT_250X122_YELLOW: Palette.YELLOW,
    DisplayType.PHAT_250X122_REDYELLOW: Palette.REDYELLOW,
    DisplayType.WHAT_MONO: Palette.MONO,
    DisplayType.WHAT_RED: Palette.RED,
    DisplayType.WHAT_YELLOW: Palette.YELLOW,
    DisplayType.WHAT_REDYELLOW: Palette.REDYELLOW,
    DisplayType.IMPRESSION_4IN0_ACEP7: Palette.ACEP7,
    DisplayType.IMPRESSION_5IN7_ACEP7: Palette.ACEP7,
    DisplayType.IMPRESSION_7IN3_ACEP7: Palette.ACEP7,
    DisplayType.IMPRESSION_4IN0_SPECTRA6: Palette.SPECTRA6,
    DisplayType.IMPRESSION_7IN3_SPECTRA6: Palette.SPECTRA6,
    DisplayType.IMPRESSION_13IN3_SPECTRA6: Palette.SPECTRA6,
}
