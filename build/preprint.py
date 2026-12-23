"""The preprint that introduces Isoglyphs, cited on every docs/ page.

This is the one place to update when a new version is deposited on Zenodo.
"""
TITLE = "Reading in Systems: An Inline Glyph Notation for Recognising Patterns Across Domains"
AUTHORS = "Angelov, B., & Espinosa, A."
YEAR = 2026
VERSION = "1.1.0"
DOI = "10.5281/zenodo.24978652"  # concept DOI: resolves to the latest version
URL = f"https://doi.org/{DOI}"

REFERENCE = (f'{AUTHORS} ({YEAR}). {TITLE} (Version {VERSION}) [Preprint]. Zenodo. '
             f'<a href="{URL}">{URL}</a>')
CSS = ".cite { border: 2px solid #000; padding: .5rem .7rem; margin: 0 0 1rem; font-size: .9rem; }\n.cite p { margin: .2rem 0 0; }\n"
BOX = f'<div class="cite"><strong>Cite the preprint</strong><p>{REFERENCE}</p></div>'


def inject(page: str) -> str:
    """Add the citation style and a citation line at the end of the page's footer."""
    if page.count("</style>") != 1 or page.count("</footer>") != 1:
        raise SystemExit("preprint.inject expects one </style> and one </footer>")
    return (page.replace("</style>", CSS + "</style>")
            .replace("</footer>", f"<br>Cite: {REFERENCE}\n</footer>"))
