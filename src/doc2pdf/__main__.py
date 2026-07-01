"""Allow running as: python -m doc2pdf"""

from .cli import main
import sys

sys.exit(main())
