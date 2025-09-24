#!/usr/bin/env python3
"""
JEC Result Analysis - Example Usage

This script demonstrates how to use the restructured JEC result analysis modules
to scrape, parse, and analyze student results.

This replaces the scattered notebook code with a clean, reusable workflow.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from jec_result_analysis import JECScraper, CAPTCHASolver, ResultParser, ResultAnalyzer
from jec_result_analysis.utils.logging_utils import setup_logging, get_logger


def main():
    # Setup logging
    setup_logging()
    logger = get_logger(__name__)
    
    logger.info("Starting JEC Result Analysis")
    
    try:
        # Initialize components from config
        scraper = JECScraper.from_config()
        captcha_solver = CAPTCHASolver.from_config()
        parser = ResultParser()
        analyzer = ResultAnalyzer()
        
        # Example: scrape a few roll numbers
        department = "AI"
        semester = "6"
        roll_numbers = ["0201AI211001", "0201AI211002", "0201AI211003"]  # Example rolls
        
        all_records = []
        
        # Open browser and navigate to portal
        scraper.open()
        scraper.select_course()
        
        for roll_no in roll_numbers:
            try:
                logger.info(f"Processing roll number: {roll_no}")
                
                # Enter roll number and semester
                scraper.enter_roll_and_sem(roll_no, semester)
                
                # Solve captcha and submit
                scraper.solve_and_submit_captcha(captcha_solver)
                
                # Extract result tables
                raw_data = scraper.extract_tables()
                
                # Parse into structured record
                student_record = parser.parse_student_data(raw_data)
                all_records.append(student_record)
                
                # Reset form for next student
                scraper.reset_form()
                
                logger.info(f"Successfully processed {student_record.student_name}")
                
            except Exception as e:
                logger.error(f"Failed to process {roll_no}: {e}")
                continue
        
        # Close browser
        scraper.close()
        
        if all_records:
            # Clean the data
            cleaned_records = parser.clean_data_batch(all_records)
            
            # Convert to dictionary format for pandas
            dict_data = parser.to_dict_list(cleaned_records)
            
            # Create DataFrame and compute statistics
            df = analyzer.to_dataframe(dict_data)
            stats = analyzer.compute_statistics(df)
            
            # Export to CSV
            output_file = analyzer.export(df, f"{department}_{semester}SEM_results")
            
            logger.info(f"Analysis complete! Results exported to: {output_file}")
            logger.info(f"Statistics: {stats}")
            
        else:
            logger.warning("No records were successfully processed")
            
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise
    finally:
        # Ensure browser is closed
        if 'scraper' in locals():
            scraper.close()


if __name__ == "__main__":
    main()