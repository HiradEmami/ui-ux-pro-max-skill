"""Read a reusable brand profile from a local JSON file."""

import os
from pathlib import Path
from typing import Union

from template_brand import Brand
from template_data_bundle import DataBundle, _checked_stat, _read_document


def load_brand_profile(path: Union[str, Path]) -> Brand:
    """Load a brand and resolve any raster logo inside the profile directory."""
    profile = Path(path).expanduser()
    if str(profile).startswith(("//", "\\\\")):
        raise ValueError("Choose a local brand profile")
    profile = Path(os.path.abspath(profile))
    for parent in reversed(profile.parents):
        _checked_stat(parent, directory=True, field="Brand profile folder")

    document = _read_document(profile.parent, profile.name)
    # Inline brand fields and standalone profiles share the same asset limits.
    assets = DataBundle(profile.parent, {}, {})
    return Brand.from_mapping(
        document, resolve_image=assets.resolve_image, field=f"Brand profile {profile.name}",
    )
