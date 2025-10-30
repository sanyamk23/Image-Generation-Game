"""
Unit tests for AI Image Match Game
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import (
    generate_image,
    download_image,
    calculate_similarity,
    LEVELS
)


class TestImageGeneration(unittest.TestCase):
    """Test image generation functionality"""

    @patch('app.requests.post')
    @patch('app.requests.get')
    def test_generate_image_success(self, mock_get, mock_post):
        """Test successful image generation"""
        # Mock the initial POST request
        mock_post_response = Mock()
        mock_post_response.json.return_value = {"id": "test-job-id"}
        mock_post.return_value = mock_post_response

        # Mock the polling GET requests
        mock_get_response = Mock()
        mock_get_response.json.return_value = {
            "done": True,
            "generations": [{"img": "http://example.com/generated.jpg"}]
        }
        mock_get.return_value = mock_get_response

        result = generate_image("test prompt")

        self.assertEqual(result, "http://example.com/generated.jpg")
        mock_post.assert_called_once()
        self.assertTrue(mock_get.called)

    @patch('app.requests.post')
    def test_generate_image_failure(self, mock_post):
        """Test image generation failure"""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = Exception("API Error")
        mock_post.return_value = mock_response

        result = generate_image("test prompt")

        self.assertIsNone(result)


class TestImageDownload(unittest.TestCase):
    """Test image download functionality"""

    @patch('app.requests.get')
    @patch('app.Image.open')
    def test_download_image_success(self, mock_image_open, mock_get):
        """Test successful image download"""
        mock_response = Mock()
        mock_get.return_value = mock_response

        mock_image = Mock()
        mock_image_open.return_value = mock_image

        result = download_image("http://example.com/image.jpg")

        self.assertEqual(result, mock_image)
        mock_get.assert_called_once_with("http://example.com/image.jpg")
        mock_image_open.assert_called_once()

    @patch('app.requests.get')
    def test_download_image_failure(self, mock_get):
        """Test image download failure"""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = Exception("Download Error")
        mock_get.return_value = mock_response

        result = download_image("http://example.com/image.jpg")

        self.assertIsNone(result)


class TestSimilarityCalculation(unittest.TestCase):
    """Test image similarity calculation"""

    def test_calculate_similarity_success(self):
        """Test successful similarity calculation"""
        # Create mock PIL images
        mock_image1 = Mock()
        mock_image2 = Mock()

        # Mock convert method
        mock_gray1 = Mock()
        mock_gray2 = Mock()
        mock_image1.convert.return_value = mock_gray1
        mock_image2.convert.return_value = mock_gray2

        # Mock resize method
        mock_resized1 = Mock()
        mock_resized2 = Mock()
        mock_gray1.resize.return_value = mock_resized1
        mock_gray2.resize.return_value = mock_resized2

        # Mock numpy array conversion
        with patch('app.np.array') as mock_np_array:
            mock_np_array.side_effect = [
                [[100, 120], [110, 130]],  # Mock 2x2 grayscale array
                [[105, 125], [115, 135]]   # Slightly different array
            ]

            with patch('app.ssim') as mock_ssim:
                mock_ssim.return_value = (0.85, None)  # 85% similarity

                result = calculate_similarity(mock_image1, mock_image2)

                self.assertAlmostEqual(result, 85.0, places=1)

    def test_calculate_similarity_failure(self):
        """Test similarity calculation failure"""
        mock_image1 = Mock()
        mock_image1.convert.side_effect = Exception("Processing Error")

        result = calculate_similarity(mock_image1, Mock())

        self.assertIsNone(result)


class TestLevelConfiguration(unittest.TestCase):
    """Test level configuration"""

    def test_levels_structure(self):
        """Test that LEVELS has correct structure"""
        self.assertIn(1, LEVELS)
        self.assertIn(2, LEVELS)
        self.assertIn(3, LEVELS)

        for level_id, level_data in LEVELS.items():
            self.assertIn('name', level_data)
            self.assertIn('target_image_url', level_data)
            self.assertIn('prompt_limit', level_data)
            self.assertIn('description', level_data)

            self.assertIsInstance(level_data['prompt_limit'], int)
            self.assertGreater(level_data['prompt_limit'], 0)

    def test_level_progression(self):
        """Test that levels increase in difficulty"""
        limits = [LEVELS[i]['prompt_limit'] for i in range(1, 4)]
        self.assertEqual(limits, [3, 5, 7])  # Easy to hard progression


if __name__ == '__main__':
    unittest.main()
