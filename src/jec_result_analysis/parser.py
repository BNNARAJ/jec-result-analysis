"""
Result parsing and data processing utilities.

Converts raw scraped table data into structured student records suitable for analysis.
Preserves the exact cleaning logic from the notebooks.
"""
from __future__ import annotations

import copy
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from .utils.config import load_config, get_setting
from .utils.logging_utils import get_logger, log_function_call


logger = get_logger(__name__)


@dataclass
class StudentRecord:
    """Structured representation of a student's result."""
    student_name: str
    roll_number: str
    department: str
    degree: str
    semester: str
    status: str
    subjects: List[Dict[str, str]]  # Subject code, credits, earned, grade
    result: str  # PASS/FAIL with details
    gpa: float


class ResultParser:
    """
    Parses raw table data from the JEC scraper into structured student records.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = load_config(config_path) if config_path else {}
        self.grade_points = get_setting(self.config, "grade_points", {})

    @log_function_call(logger)
    def parse_student_data(self, raw_data: Dict[str, List]) -> StudentRecord:
        """
        Parse raw scraped data into a StudentRecord.
        
        Args:
            raw_data: Dict with keys 'student_info', 'subjects_rows', 'footer_row'
            
        Returns:
            StudentRecord with structured data
        """
        # Extract student info (first 6 elements from student_info)
        student_info = raw_data.get("student_info", [])
        if len(student_info) < 6:
            raise ValueError(f"Insufficient student info data: {len(student_info)} items")
        
        student_name = student_info[0].strip()
        roll_number = student_info[1].strip()
        department = student_info[2].strip()
        degree = student_info[3].strip()
        semester = student_info[4].strip()
        status = student_info[5].strip()
        
        # Parse subjects from subjects_rows (skip header row if present)
        subjects_rows = raw_data.get("subjects_rows", [])
        subjects = self._parse_subjects(subjects_rows)
        
        # Extract result and GPA from footer
        footer_row = raw_data.get("footer_row", [])
        result = footer_row[0].strip() if len(footer_row) > 0 else "Unknown"
        gpa_str = footer_row[1].strip() if len(footer_row) > 1 else "0.00"
        
        try:
            gpa = float(gpa_str.replace(" ", ""))
        except ValueError:
            logger.warning(f"Invalid GPA format: '{gpa_str}', defaulting to 0.0")
            gpa = 0.0
        
        return StudentRecord(
            student_name=student_name,
            roll_number=roll_number,
            department=department,
            degree=degree,
            semester=semester,
            status=status,
            subjects=subjects,
            result=result,
            gpa=gpa
        )

    def _parse_subjects(self, subjects_rows: List[List[str]]) -> List[Dict[str, str]]:
        """
        Parse subject rows into structured subject data.
        Expects format: [Subject Code, Credits, Earned Credits, Grade]
        """
        subjects = []
        
        for row in subjects_rows:
            if len(row) >= 4 and row[0].strip():  # Skip empty or invalid rows
                subject = {
                    "code": row[0].strip(),
                    "credits": row[1].strip(),
                    "earned_credits": row[2].strip(), 
                    "grade": row[3].strip()
                }
                subjects.append(subject)
        
        return subjects

    @log_function_call(logger)
    def clean_data_batch(self, student_records: List[StudentRecord]) -> List[StudentRecord]:
        """
        Apply batch cleaning operations similar to notebook logic.
        
        Args:
            student_records: List of StudentRecord objects
            
        Returns:
            Cleaned list of StudentRecord objects
        """
        cleaned_records = []
        
        for record in student_records:
            try:
                # Validate GPA range
                if self._validate_gpa(record.gpa):
                    cleaned_records.append(record)
                else:
                    logger.warning(f"Invalid GPA for {record.roll_number}: {record.gpa}")
                    
            except Exception as e:
                logger.error(f"Error cleaning record for {record.roll_number}: {e}")
                continue
        
        # Remove duplicates based on roll number
        if get_setting(self.config, "data_processing.remove_duplicate_entries", True):
            cleaned_records = self._remove_duplicates(cleaned_records)
        
        return cleaned_records

    def _validate_gpa(self, gpa: float) -> bool:
        """Validate GPA is within acceptable range."""
        min_gpa = get_setting(self.config, "data_processing.min_gpa", 0.0)
        max_gpa = get_setting(self.config, "data_processing.max_gpa", 10.0)
        return min_gpa <= gpa <= max_gpa

    def _remove_duplicates(self, records: List[StudentRecord]) -> List[StudentRecord]:
        """Remove duplicate records based on roll number."""
        seen_rolls = set()
        unique_records = []
        
        for record in records:
            if record.roll_number not in seen_rolls:
                seen_rolls.add(record.roll_number)
                unique_records.append(record)
            else:
                logger.debug(f"Removing duplicate record for {record.roll_number}")
        
        return unique_records

    @log_function_call(logger)
    def to_dict_list(self, records: List[StudentRecord]) -> List[Dict[str, Any]]:
        """
        Convert StudentRecord objects to list of dictionaries for pandas/CSV export.
        
        This matches the format expected by the analysis module and maintains
        compatibility with the existing CSV structure.
        """
        dict_list = []
        
        for record in records:
            # Base student data
            row_dict = {
                "Student Name": record.student_name,
                "Roll Number": record.roll_number, 
                "Department": record.department,
                "Degree": record.degree,
                "Semester": record.semester,
                "Status": record.status,
                "Result": record.result,
                "GPA": record.gpa
            }
            
            # Add subject grades as columns
            for subject in record.subjects:
                code = subject["code"]
                grade = subject["grade"]
                # Use format similar to existing CSV: "AI601- [T]" etc.
                row_dict[code] = f"['{grade}']"
            
            dict_list.append(row_dict)
        
        return dict_list

    def get_subject_columns(self, records: List[StudentRecord]) -> List[str]:
        """Extract all unique subject codes for consistent column ordering."""
        subjects = set()
        for record in records:
            for subject in record.subjects:
                subjects.add(subject["code"])
        return sorted(list(subjects))