"""
Basic smoke tests for JEC Result Analysis modules
"""

import pytest
from unittest.mock import Mock, patch
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from jec_result_analysis.parser import StudentRecord, ResultParser
from jec_result_analysis.analysis import ResultAnalyzer
from jec_result_analysis.utils.config import load_config, get_setting


class TestStudentRecord:
    def test_student_record_creation(self):
        """Test basic StudentRecord creation"""
        record = StudentRecord(
            student_name="Test Student",
            roll_number="0201AI211001", 
            department="AI",
            degree="B.Tech",
            semester="6",
            status="Regular",
            subjects=[{"code": "AI601-[T]", "credits": "3", "earned_credits": "3", "grade": "A"}],
            result="PASS",
            gpa=8.5
        )
        assert record.student_name == "Test Student"
        assert record.gpa == 8.5
        assert len(record.subjects) == 1


class TestResultParser:
    def test_parser_initialization(self):
        """Test parser can be initialized"""
        parser = ResultParser()
        assert parser is not None
    
    def test_parse_student_data(self):
        """Test parsing of mock student data"""
        parser = ResultParser()
        
        mock_raw_data = {
            "student_info": [
                "JOHN DOE  ",
                "0201AI211001 ",
                "AI ",
                "B.Tech ",
                "6 ", 
                " Regular "
            ],
            "subjects_rows": [
                ["AI601- [T]", "3", "3", "A"],
                ["AI602- [T]", "3", "3", "B+"]
            ],
            "footer_row": ["PASS", "  8.50"]
        }
        
        record = parser.parse_student_data(mock_raw_data)
        
        assert record.student_name == "JOHN DOE"
        assert record.roll_number == "0201AI211001"
        assert record.gpa == 8.5
        assert len(record.subjects) == 2
        assert record.subjects[0]["grade"] == "A"


class TestResultAnalyzer:
    def test_analyzer_initialization(self):
        """Test analyzer can be initialized"""
        analyzer = ResultAnalyzer()
        assert analyzer is not None
    
    def test_to_dataframe(self):
        """Test conversion to pandas DataFrame"""
        analyzer = ResultAnalyzer()
        
        mock_data = [
            {
                "Student Name": "John Doe",
                "Roll Number": "0201AI211001",
                "GPA": 8.5,
                "Result": "PASS"
            }
        ]
        
        df = analyzer.to_dataframe(mock_data)
        assert len(df) == 1
        assert df.iloc[0]["Student Name"] == "John Doe"
        assert df.iloc[0]["GPA"] == 8.5
    
    def test_compute_statistics(self):
        """Test statistics computation"""
        analyzer = ResultAnalyzer()
        
        mock_data = [
            {"GPA": 8.5, "Result": "PASS"},
            {"GPA": 7.0, "Result": "PASS"},
            {"GPA": 5.5, "Result": "FAIL"}
        ]
        
        df = analyzer.to_dataframe(mock_data)
        stats = analyzer.compute_statistics(df)
        
        assert "gpa_mean" in stats
        assert "gpa_median" in stats
        assert "result_counts" in stats
        assert stats["gpa_mean"] == 7.0  # (8.5 + 7.0 + 5.5) / 3


class TestConfig:
    def test_get_setting(self):
        """Test configuration value retrieval"""
        config = {
            "webdriver": {
                "timeout": 30,
                "headless": False
            }
        }
        
        assert get_setting(config, "webdriver.timeout") == 30
        assert get_setting(config, "webdriver.headless") == False
        assert get_setting(config, "webdriver.nonexistent", "default") == "default"