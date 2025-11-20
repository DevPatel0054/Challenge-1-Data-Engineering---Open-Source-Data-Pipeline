import sys
from pathlib import Path

# Add the parent directory (SAMPLE_ETL) to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))