#!/usr/bin/env python3
"""
Unit tests for utility functions in scripts/update_jobs.py.

Tests for get_job_key() deduplication key generation.
"""

import sys
import os
import math

# Ensure the scripts directory is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from update_jobs import get_job_key


class TestGetJobKey:
    """Tests for the get_job_key() function."""

    def test_get_job_key_handles_nan(self):
        """Verify get_job_key handles NaN values from pandas/JobSpy."""
        job_with_nan = {
            'company': 'Google',
            'title': math.nan,
            'url': 'https://example.com/job'
        }
        key = get_job_key(job_with_nan)
        assert key == "google||https://example.com/job"
        assert isinstance(key, str)

    def test_get_job_key_normalizes_strings(self):
        """Verify get_job_key normalizes strings to lowercase and strips whitespace."""
        job1 = {
            'company': '  Google  ',
            'title': 'Software Engineer',
            'url': 'https://example.com/job'
        }
        job2 = {
            'company': 'GOOGLE',
            'title': 'software engineer',
            'url': 'HTTPS://EXAMPLE.COM/JOB'
        }
        key1 = get_job_key(job1)
        key2 = get_job_key(job2)
        
        # Both should normalize to the same key
        assert key1 == key2
        assert key1 == "google|software engineer|https://example.com/job"

    def test_get_job_key_handles_none(self):
        """Verify get_job_key handles None values."""
        job_with_none = {
            'company': None,
            'title': 'Software Engineer',
            'url': None
        }
        key = get_job_key(job_with_none)
        assert key == "|software engineer|"
        assert isinstance(key, str)

    def test_get_job_key_handles_missing_keys(self):
        """Verify get_job_key handles missing dictionary keys."""
        incomplete_job = {
            'company': 'Google'
            # title and url missing
        }
        key = get_job_key(incomplete_job)
        assert key == "google||"
        assert isinstance(key, str)

    def test_get_job_key_handles_float_values(self):
        """Verify get_job_key handles regular float values."""
        job_with_float = {
            'company': 'Google',
            'title': 123.45,
            'url': 'https://example.com/job'
        }
        key = get_job_key(job_with_float)
        assert key == "google|123.45|https://example.com/job"
        assert isinstance(key, str)

    def test_get_job_key_creates_unique_keys(self):
        """Verify different jobs produce different keys."""
        job1 = {
            'company': 'Google',
            'title': 'Software Engineer',
            'url': 'https://example.com/job1'
        }
        job2 = {
            'company': 'Google',
            'title': 'Software Engineer',
            'url': 'https://example.com/job2'
        }
        key1 = get_job_key(job1)
        key2 = get_job_key(job2)
        
        assert key1 != key2
        assert key1 == "google|software engineer|https://example.com/job1"
        assert key2 == "google|software engineer|https://example.com/job2"

    def test_get_job_key_identical_jobs_same_key(self):
        """Verify identical jobs produce the same key for deduplication."""
        job1 = {
            'company': 'Meta',
            'title': 'Data Scientist',
            'url': 'https://example.com/job'
        }
        job2 = {
            'company': 'Meta',
            'title': 'Data Scientist',
            'url': 'https://example.com/job'
        }
        key1 = get_job_key(job1)
        key2 = get_job_key(job2)
        
        assert key1 == key2
