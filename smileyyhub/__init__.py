"""SmileyyHub: one library for all Smileyy apps. Install, open, update and configure them as modules."""

try:  # packaging/build.py writes this file from the version tag
    from ._build_version import VERSION as __version__
except ImportError:
    __version__ = "1.2.0"

REPO = "SmileyyHub"  # github.com/SmileyyPK/<REPO>: catalog and hub updates
APP_NAME = "SmileyyHub"  # file names in Releases
