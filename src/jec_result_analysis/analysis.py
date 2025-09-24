"""
Analysis utilities for computing summary statistics and exporting to CSV/Excel.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Optional

import pandas as pd

from .utils.config import load_config, get_setting
from .utils.logging_utils import get_logger, log_function_call


logger = get_logger(__name__)


@dataclass
class ResultAnalyzer:
    config_path: Optional[str] = None

    def __post_init__(self):
        self.config = load_config(self.config_path) if self.config_path else {}
        self.output_dir = Path(get_setting(self.config, "export.output_dir", "data"))
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @log_function_call(logger)
    def to_dataframe(self, records: List[Dict[str, Any]]) -> pd.DataFrame:
        return pd.DataFrame(records)

    @log_function_call(logger)
    def compute_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        stats: Dict[str, Any] = {}
        if df.empty:
            return stats
        
        # GPA statistics
        if "GPA" in df.columns:
            stats["gpa_mean"] = float(df["GPA"].mean())
            stats["gpa_median"] = float(df["GPA"].median())
            stats["gpa_min"] = float(df["GPA"].min())
            stats["gpa_max"] = float(df["GPA"].max())
        
        # Pass/Fail counts
        if "Result" in df.columns:
            stats["result_counts"] = df["Result"].value_counts().to_dict()
        
        return stats

    @log_function_call(logger)
    def export(self, df: pd.DataFrame, filename: str, to_excel: bool = False) -> Path:
        path = self.output_dir / filename
        if to_excel:
            df.to_excel(path.with_suffix(".xlsx"), index=False)
            return path.with_suffix(".xlsx")
        df.to_csv(path.with_suffix(".csv"), index=False)
        return path.with_suffix(".csv")
