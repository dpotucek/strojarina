#!/usr/bin/env python3
"""
Unit tests for triangles.py

Created by David Potucek on Sep 18, 2025
Project: strojarina
"""

import unittest
import math

from triangles import RightTriangle, CommonTriangle, IsoscelesTriangle

class TestRightTriangle(unittest.TestCase):
    """Test cases for RightTriangle class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.tolerance = 1e-10
    
    def test_two_sides_3_4_5(self):
        """Test classic 3-4-5 right triangle."""
        triangle = RightTriangle(a=3, b=4)
        
        self.assertAlmostEqual(triangle.a, 3.0, places=10)
        self.assertAlmostEqual(triangle.b, 4.0, places=10)
        self.assertAlmostEqual(triangle.c, 5.0, places=10)
        self.assertAlmostEqual(triangle.angle_A, 36.869897645844, places=6)
        self.assertAlmostEqual(triangle.angle_B, 53.130102354156, places=6)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_side_and_opposite_angle(self):
        """Test calculation from side and its opposite angle."""
        triangle = RightTriangle(a=3, angle_A=30)
        
        self.assertAlmostEqual(triangle.a, 3.0, places=10)
        self.assertAlmostEqual(triangle.angle_A, 30.0, places=10)
        self.assertAlmostEqual(triangle.angle_B, 60.0, places=10)
        self.assertAlmostEqual(triangle.b, 3 * math.sqrt(3), places=6)
        self.assertAlmostEqual(triangle.c, 6.0, places=6)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_side_and_adjacent_angle(self):
        """Test calculation from side and adjacent angle."""
        triangle = RightTriangle(a=5, angle_B=45)
        
        self.assertAlmostEqual(triangle.a, 5.0, places=10)
        self.assertAlmostEqual(triangle.b, 5.0, places=10)
        self.assertAlmostEqual(triangle.angle_A, 45.0, places=10)
        self.assertAlmostEqual(triangle.angle_B, 45.0, places=10)
        self.assertAlmostEqual(triangle.c, 5 * math.sqrt(2), places=6)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_hypotenuse_and_side(self):
        """Test calculation from hypotenuse and one side."""
        triangle = RightTriangle(c=10, a=6)
        
        self.assertAlmostEqual(triangle.c, 10.0, places=10)
        self.assertAlmostEqual(triangle.a, 6.0, places=10)
        self.assertAlmostEqual(triangle.b, 8.0, places=10)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_hypotenuse_and_angle(self):
        """Test calculation from hypotenuse and angle."""
        triangle = RightTriangle(c=10, angle_A=30)
        
        self.assertAlmostEqual(triangle.c, 10.0, places=10)
        self.assertAlmostEqual(triangle.angle_A, 30.0, places=10)
        self.assertAlmostEqual(triangle.angle_B, 60.0, places=10)
        self.assertAlmostEqual(triangle.a, 5.0, places=6)
        self.assertAlmostEqual(triangle.b, 5 * math.sqrt(3), places=6)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_area_calculation(self):
        """Test area calculation."""
        triangle = RightTriangle(a=3, b=4)
        self.assertAlmostEqual(triangle.get_area(), 6.0, places=10)
    
    def test_perimeter_calculation(self):
        """Test perimeter calculation."""
        triangle = RightTriangle(a=3, b=4)
        self.assertAlmostEqual(triangle.get_perimeter(), 12.0, places=10)
    
    def test_invalid_inputs(self):
        """Test error handling for invalid inputs."""
        
        # Test insufficient parameters
        with self.assertRaises(ValueError):
            RightTriangle(a=3)
        
        # Test too many parameters
        with self.assertRaises(ValueError):
            RightTriangle(a=3, b=4, c=5)
        
        # Test negative values
        with self.assertRaises(ValueError):
            RightTriangle(a=-3, b=4)
        
        # Test zero values
        with self.assertRaises(ValueError):
            RightTriangle(a=0, b=4)
        
        # Test invalid angle (>= 90)
        with self.assertRaises(ValueError):
            RightTriangle(a=3, angle_A=90)
        
        # Test side >= hypotenuse
        with self.assertRaises(ValueError):
            RightTriangle(c=5, a=6)
        
        # Test NaN values
        with self.assertRaises(ValueError):
            RightTriangle(a=float('nan'), b=4)
        
        # Test infinite values
        with self.assertRaises(ValueError):
            RightTriangle(a=float('inf'), b=4)
        
        # Test non-numeric values
        with self.assertRaises(ValueError):
            RightTriangle(a="invalid", b=4)
    
    def test_insolvable_combinations(self):
        """Test error handling for insolvable parameter combinations."""
        
        # Test two angles only (no size information)
        with self.assertRaises(ValueError):
            RightTriangle(angle_A=30, angle_B=60)
        
        # Test inconsistent angles (don't sum to 90°)
        with self.assertRaises(ValueError):
            RightTriangle(angle_A=30, angle_B=70)
        
        # Test inconsistent parameters (over-constrained)
        with self.assertRaises(ValueError):
            # This should fail: if c=10 and angle_A=30°, then a should be 5, not 6
            RightTriangle(c=10, a=6, angle_A=30)
        
        with self.assertRaises(ValueError):
            # This should fail: if c=10 and angle_B=45°, then b should be ~7.07, not 5
            RightTriangle(c=10, b=5, angle_B=45)
    
    def test_edge_cases(self):
        """Test edge cases."""
        
        # Very small triangle
        triangle = RightTriangle(a=0.001, b=0.001)
        self.assertTrue(triangle.verify_mollweide())
        
        # Very large triangle
        triangle = RightTriangle(a=1000000, b=1000000)
        self.assertTrue(triangle.verify_mollweide())
        
        # Very acute angle
        triangle = RightTriangle(a=1, angle_A=1)
        self.assertTrue(triangle.verify_mollweide())
        
        # Very obtuse angle (close to 90°)
        triangle = RightTriangle(a=1, angle_A=89)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_string_representations(self):
        """Test string representations."""
        triangle = RightTriangle(a=3, b=4)
        
        str_repr = str(triangle)
        self.assertIn("3.0", str_repr)
        self.assertIn("4.0", str_repr)
        self.assertIn("5.0", str_repr)
        
        repr_str = repr(triangle)
        self.assertIn("RightTriangle", repr_str)
        self.assertIn("a=3", repr_str)
        self.assertIn("b=4", repr_str)
    
    def test_mollweide_verification(self):
        """Test Mollweide equation verification with various triangles."""
        
        # Test multiple triangle configurations
        test_cases = [
            {'a': 3, 'b': 4},
            {'a': 5, 'b': 12},
            {'a': 8, 'b': 15},
            {'c': 13, 'a': 5},
            {'c': 25, 'angle_A': 30},
        ]
        
        for case in test_cases:
            triangle = RightTriangle(**case)
            self.assertTrue(triangle.verify_mollweide(), 
                          f"Mollweide verification failed for {case}")
    
    def test_pythagorean_theorem(self):
        """Test that all triangles satisfy Pythagorean theorem."""
        
        test_cases = [
            {'a': 3, 'b': 4},
            {'a': 5, 'b': 12},
            {'c': 10, 'a': 6},
            {'c': 15, 'angle_A': 45},
        ]
        
        for case in test_cases:
            triangle = RightTriangle(**case)
            # Check a² + b² = c²
            self.assertAlmostEqual(
                triangle.a**2 + triangle.b**2, 
                triangle.c**2, 
                places=10,
                msg=f"Pythagorean theorem failed for {case}"
            )
    
    def test_angle_sum(self):
        """Test that angles sum to 180°."""
        
        test_cases = [
            {'a': 3, 'b': 4},
            {'c': 10, 'angle_A': 30},
            {'a': 7, 'angle_B': 60},
        ]
        
        for case in test_cases:
            triangle = RightTriangle(**case)
            angle_sum = triangle.angle_A + triangle.angle_B + triangle.angle_C
            self.assertAlmostEqual(angle_sum, 180.0, places=10,
                                 msg=f"Angle sum failed for {case}")
    
    def test_consistency_validation(self):
        """Test that consistent over-constrained parameters are accepted."""
        
        # These should work because parameters are consistent
        # c=10, angle_A=30° implies a=5
        triangle = RightTriangle(c=10, angle_A=30)
        self.assertAlmostEqual(triangle.a, 5.0, places=6)
        
        # Verify the triangle is valid
        self.assertTrue(triangle.verify_mollweide())
        
        # Test with exact consistent values (within tolerance)
        # Now verify we can create the same triangle with c and one side
        triangle3 = RightTriangle(c=5, a=3)  # c=5, a=3 -> b=4
        self.assertAlmostEqual(triangle3.b, 4.0, places=10)

    def test_mathematical_limits(self):
        """Test mathematical edge cases and limits."""
        
        # Test very small angles
        triangle = RightTriangle(a=1, angle_A=0.1)  # Very small angle
        self.assertTrue(triangle.verify_mollweide())
        
        # Test angles very close to 90°
        triangle = RightTriangle(a=1000, angle_A=89.9)  # Very large angle
        self.assertTrue(triangle.verify_mollweide())
        
        # Test extreme aspect ratios
        triangle = RightTriangle(a=0.001, b=1000)  # Very thin triangle
        self.assertTrue(triangle.verify_mollweide())

class TestCommonTriangle(unittest.TestCase):
    """Test cases for CommonTriangle class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.tolerance = 1e-6
    
    def test_three_sides_3_4_5(self):
        """Test triangle from three sides (3-4-5 right triangle)."""
        triangle = CommonTriangle(a=3, b=4, c=5)
        
        self.assertAlmostEqual(triangle.a, 3.0, places=10)
        self.assertAlmostEqual(triangle.b, 4.0, places=10)
        self.assertAlmostEqual(triangle.c, 5.0, places=10)
        self.assertTrue(triangle.is_right_triangle())
        self.assertTrue(triangle.verify_mollweide())
    
    def test_equilateral_triangle(self):
        """Test equilateral triangle."""
        triangle = CommonTriangle(a=5, b=5, c=5)
        
        self.assertAlmostEqual(triangle.angle_A, 60.0, places=6)
        self.assertAlmostEqual(triangle.angle_B, 60.0, places=6)
        self.assertAlmostEqual(triangle.angle_C, 60.0, places=6)
        self.assertTrue(triangle.is_equilateral())
        self.assertTrue(triangle.verify_mollweide())
    
    def test_isosceles_triangle(self):
        """Test isosceles triangle."""
        triangle = CommonTriangle(a=5, b=5, c=8)
        
        self.assertAlmostEqual(triangle.angle_A, triangle.angle_B, places=6)
        self.assertTrue(triangle.is_isosceles())
        self.assertTrue(triangle.verify_mollweide())
    
    def test_two_sides_one_angle(self):
        """Test calculation from two sides and included angle."""
        triangle = CommonTriangle(a=7, b=10, angle_C=60)
        
        # Using law of cosines: c² = a² + b² - 2ab*cos(C)
        expected_c = math.sqrt(7**2 + 10**2 - 2*7*10*math.cos(math.radians(60)))
        self.assertAlmostEqual(triangle.c, expected_c, places=6)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_one_side_two_angles(self):
        """Test calculation from one side and two angles."""
        triangle = CommonTriangle(a=10, angle_B=45, angle_C=75)
        
        # Third angle should be 180 - 45 - 75 = 60
        self.assertAlmostEqual(triangle.angle_A, 60.0, places=6)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_area_calculation(self):
        """Test area calculation using Heron's formula."""
        triangle = CommonTriangle(a=3, b=4, c=5)
        self.assertAlmostEqual(triangle.get_area(), 6.0, places=10)
        
        # Test equilateral triangle area
        triangle_eq = CommonTriangle(a=6, b=6, c=6)
        expected_area = (math.sqrt(3) / 4) * 6**2
        self.assertAlmostEqual(triangle_eq.get_area(), expected_area, places=6)
    
    def test_perimeter_calculation(self):
        """Test perimeter calculation."""
        triangle = CommonTriangle(a=3, b=4, c=5)
        self.assertAlmostEqual(triangle.get_perimeter(), 12.0, places=10)
    
    def test_invalid_inputs(self):
        """Test error handling for invalid inputs."""
        
        # Test insufficient parameters
        with self.assertRaises(ValueError):
            CommonTriangle(a=3, b=4)
        
        # Test too many parameters
        with self.assertRaises(ValueError):
            CommonTriangle(a=3, b=4, c=5, angle_A=60)
        
        # Test triangle inequality violation
        with self.assertRaises(ValueError):
            CommonTriangle(a=1, b=2, c=5)  # 1 + 2 < 5
        
        # Test invalid angle sum
        with self.assertRaises(ValueError):
            CommonTriangle(angle_A=90, angle_B=100, angle_C=50)  # Sum > 180
        
        # Test negative values
        with self.assertRaises(ValueError):
            CommonTriangle(a=-3, b=4, c=5)
        
        # Test zero values
        with self.assertRaises(ValueError):
            CommonTriangle(a=0, b=4, c=5)
        
        # Test angles >= 180
        with self.assertRaises(ValueError):
            CommonTriangle(a=5, angle_A=180, angle_B=45)
    
    def test_triangle_types(self):
        """Test triangle type detection."""
        
        # Right triangle
        right_triangle = CommonTriangle(a=3, b=4, c=5)
        self.assertTrue(right_triangle.is_right_triangle())
        self.assertFalse(right_triangle.is_equilateral())
        self.assertFalse(right_triangle.is_isosceles())
        
        # Equilateral triangle
        equilateral = CommonTriangle(a=5, b=5, c=5)
        self.assertTrue(equilateral.is_equilateral())
        self.assertTrue(equilateral.is_isosceles())  # Equilateral is also isosceles
        self.assertFalse(equilateral.is_right_triangle())
        
        # Isosceles triangle
        isosceles = CommonTriangle(a=5, b=5, c=8)
        self.assertTrue(isosceles.is_isosceles())
        self.assertFalse(isosceles.is_equilateral())
        self.assertFalse(isosceles.is_right_triangle())
    
    def test_mollweide_verification(self):
        """Test Mollweide equation verification with various triangles."""
        
        test_cases = [
            {'a': 3, 'b': 4, 'c': 5},
            {'a': 6, 'b': 8, 'c': 10},
            {'a': 5, 'b': 5, 'c': 5},
            {'a': 7, 'b': 10, 'angle_C': 60},
            {'a': 10, 'angle_B': 45, 'angle_C': 75},
        ]
        
        for case in test_cases:
            triangle = CommonTriangle(**case)
            self.assertTrue(triangle.verify_mollweide(), 
                          f"Mollweide verification failed for {case}")
    
    def test_angle_sum(self):
        """Test that angles sum to 180°."""
        
        test_cases = [
            {'a': 3, 'b': 4, 'c': 5},
            {'a': 7, 'b': 10, 'angle_C': 60},
            {'a': 10, 'angle_B': 45, 'angle_C': 75},
        ]
        
        for case in test_cases:
            triangle = CommonTriangle(**case)
            angle_sum = triangle.angle_A + triangle.angle_B + triangle.angle_C
            self.assertAlmostEqual(angle_sum, 180.0, places=10,
                                 msg=f"Angle sum failed for {case}")
    
    def test_string_representations(self):
        """Test string representations."""
        triangle = CommonTriangle(a=3, b=4, c=5)
        
        str_repr = str(triangle)
        self.assertIn("3.0", str_repr)
        self.assertIn("4.0", str_repr)
        self.assertIn("5.0", str_repr)
        
        repr_str = repr(triangle)
        self.assertIn("CommonTriangle", repr_str)
        self.assertIn("a=3", repr_str)
        self.assertIn("b=4", repr_str)
    
    def test_edge_cases(self):
        """Test edge cases and extreme triangles."""
        
        # Very thin triangle
        triangle = CommonTriangle(a=0.001, b=1000, c=1000)
        self.assertTrue(triangle.verify_mollweide())
        
        # Very obtuse triangle
        triangle = CommonTriangle(a=10, angle_A=150, angle_B=15)
        self.assertTrue(triangle.verify_mollweide())
        
        # Very acute triangle
        triangle = CommonTriangle(a=10, b=10, c=2)
        self.assertTrue(triangle.verify_mollweide())

class TestTrianglePerformance(unittest.TestCase):
    """Performance and stress tests for triangle classes."""
    
    def test_large_scale_calculations(self):
        """Test calculations with large numbers."""
        triangle = RightTriangle(a=1e6, b=1e6)
        self.assertAlmostEqual(triangle.c, math.sqrt(2) * 1e6, places=0)
        self.assertTrue(triangle.verify_mollweide())
        
        triangle = RightTriangle(a=1e-6, b=1e-6)
        self.assertAlmostEqual(triangle.c, math.sqrt(2) * 1e-6, places=12)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_special_triangles(self):
        """Test special mathematical triangles."""
        # 30-60-90 triangle
        triangle = RightTriangle(angle_A=30, c=2)
        self.assertAlmostEqual(triangle.a, 1.0, places=6)
        self.assertAlmostEqual(triangle.b, math.sqrt(3), places=6)
        
        # 45-45-90 triangle
        triangle = RightTriangle(angle_A=45, c=math.sqrt(2))
        self.assertAlmostEqual(triangle.a, 1.0, places=6)
        self.assertAlmostEqual(triangle.b, 1.0, places=6)

class TestTriangleEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""
    
    def test_degenerate_cases(self):
        """Test near-degenerate triangles."""
        triangle = CommonTriangle(a=1000, b=1000, c=0.001)
        self.assertTrue(triangle.verify_mollweide())
        
        triangle = CommonTriangle(a=0.001, b=1000, c=1000)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_boundary_angles(self):
        """Test triangles with angles at boundaries."""
        triangle = CommonTriangle(a=1, angle_A=179.9, angle_B=0.05)
        self.assertTrue(triangle.verify_mollweide())
        
        triangle = CommonTriangle(a=1, angle_A=0.1, angle_B=89.9)
        self.assertTrue(triangle.verify_mollweide())
    
    def test_consistency_across_methods(self):
        """Test that different calculation methods give consistent results."""
        triangle1 = RightTriangle(a=3, b=4)
        triangle2 = RightTriangle(c=5, a=3)
        triangle3 = RightTriangle(c=5, angle_A=36.869897645844)
        
        self.assertAlmostEqual(triangle1.c, triangle2.c, places=6)
        self.assertAlmostEqual(triangle1.c, triangle3.c, places=6)
        self.assertAlmostEqual(triangle1.angle_A, triangle3.angle_A, places=6)
    
    def test_area_calculations_comprehensive(self):
        """Test area calculations for various triangle types."""
        triangle = RightTriangle(a=6, b=8)
        self.assertAlmostEqual(triangle.get_area(), 24.0, places=10)
        
        side = 6
        triangle = CommonTriangle(a=side, b=side, c=side)
        expected_area = (math.sqrt(3) / 4) * side**2
        self.assertAlmostEqual(triangle.get_area(), expected_area, places=6)
        
        triangle = CommonTriangle(a=13, b=14, c=15)
        self.assertAlmostEqual(triangle.get_area(), 84.0, places=6)
    
    def test_height_calculations(self):
        """Test height calculations for triangles."""
        # Right triangle heights
        triangle = RightTriangle(a=3, b=4)  # Area = 6
        
        # Height to hypotenuse should be (2 * area) / hypotenuse
        expected_h_c = (2 * 6) / 5  # 12/5 = 2.4
        self.assertAlmostEqual(triangle.get_height_to_side('c'), expected_h_c, places=6)
        
        # Height to side a should be (2 * area) / a
        expected_h_a = (2 * 6) / 3  # 12/3 = 4
        self.assertAlmostEqual(triangle.get_height_to_side('a'), expected_h_a, places=6)
        
        # Height to side b should be (2 * area) / b  
        expected_h_b = (2 * 6) / 4  # 12/4 = 3
        self.assertAlmostEqual(triangle.get_height_to_side('b'), expected_h_b, places=6)
        
        # Test all heights at once
        heights = triangle.get_all_heights()
        self.assertAlmostEqual(heights['h_a'], 4.0, places=6)
        self.assertAlmostEqual(heights['h_b'], 3.0, places=6)
        self.assertAlmostEqual(heights['h_c'], 2.4, places=6)
        
        # Common triangle heights
        triangle = CommonTriangle(a=13, b=14, c=15)  # Area = 84
        
        expected_h_a = (2 * 84) / 13  # 168/13 ≈ 12.923
        self.assertAlmostEqual(triangle.get_height_to_side('a'), expected_h_a, places=1)
        
        expected_h_b = (2 * 84) / 14  # 168/14 = 12
        self.assertAlmostEqual(triangle.get_height_to_side('b'), expected_h_b, places=6)
        
        expected_h_c = (2 * 84) / 15  # 168/15 = 11.2
        self.assertAlmostEqual(triangle.get_height_to_side('c'), expected_h_c, places=6)
    
    def test_height_validation(self):
        """Test height calculation input validation."""
        triangle = RightTriangle(a=3, b=4)
        
        # Valid sides
        self.assertIsInstance(triangle.get_height_to_side('a'), float)
        self.assertIsInstance(triangle.get_height_to_side('b'), float)
        self.assertIsInstance(triangle.get_height_to_side('c'), float)
        
        # Invalid side
        with self.assertRaises(ValueError):
            triangle.get_height_to_side('d')
        
        with self.assertRaises(ValueError):
            triangle.get_height_to_side('x')
    
    def test_area_consistency(self):
        """Test that different area calculation methods are consistent."""
        # For right triangle, both methods should give same result
        triangle = RightTriangle(a=5, b=12)
        area_direct = triangle.get_area()
        area_heron = triangle.get_area_heron()
        
        self.assertAlmostEqual(area_direct, area_heron, places=10)
        
        # Verify area using height formula: Area = (1/2) * base * height
        height_to_c = triangle.get_height_to_side('c')
        area_from_height = 0.5 * triangle.c * height_to_c
        
        self.assertAlmostEqual(area_direct, area_from_height, places=1)

class TestTriangleIntegration(unittest.TestCase):
    """Integration tests combining multiple features."""
    
    def test_triangle_conversion(self):
        """Test converting between RightTriangle and CommonTriangle."""
        right_tri = RightTriangle(a=3, b=4)
        common_tri = CommonTriangle(a=3, b=4, c=5)
        
        self.assertAlmostEqual(right_tri.a, common_tri.a, places=10)
        self.assertAlmostEqual(right_tri.b, common_tri.b, places=10)
        self.assertAlmostEqual(right_tri.c, common_tri.c, places=10)
        self.assertAlmostEqual(right_tri.get_area(), common_tri.get_area(), places=10)
        self.assertTrue(common_tri.is_right_triangle())
    
    def test_batch_calculations(self):
        """Test batch processing of multiple triangles."""
        triangles = [
            RightTriangle(a=3, b=4),
            RightTriangle(a=5, b=12),
            CommonTriangle(a=7, b=8, c=9),
            CommonTriangle(a=10, b=10, c=10),
        ]
        
        for triangle in triangles:
            self.assertTrue(triangle.verify_mollweide())
            self.assertGreater(triangle.get_area(), 0)
            self.assertGreater(triangle.get_perimeter(), 0)
            
            # Test heights are positive
            heights = triangle.get_all_heights()
            self.assertGreater(heights['h_a'], 0)
            self.assertGreater(heights['h_b'], 0)
            self.assertGreater(heights['h_c'], 0)

if __name__ == '__main__':
    unittest.main()


class TestIsoscelesTriangle(unittest.TestCase):
    """Test cases for IsoscelesTriangle class."""

    def setUp(self):
        self.tolerance = 1e-6

    def test_leg_and_base_5_6(self):
        triangle = IsoscelesTriangle(a=5, c=6)
        self.assertAlmostEqual(triangle.a, 5.0, places=10)
        self.assertAlmostEqual(triangle.b, 5.0, places=10)
        self.assertAlmostEqual(triangle.c, 6.0, places=10)
        self.assertAlmostEqual(triangle.angle_A, triangle.angle_B, places=6)
        self.assertAlmostEqual(triangle.angle_C, 73.73979529168804, places=6)
        self.assertAlmostEqual(triangle.get_area(), 12.0, places=6)
        self.assertAlmostEqual(triangle.get_height_to_base(), 4.0, places=6)
        self.assertTrue(triangle.is_isosceles())
        self.assertTrue(triangle.verify_mollweide())

    def test_leg_and_base_swapped_names(self):
        triangle = IsoscelesTriangle(b=5, c=6)
        self.assertAlmostEqual(triangle.a, 5.0, places=10)
        self.assertAlmostEqual(triangle.c, 6.0, places=10)

    def test_both_legs_given_equal(self):
        triangle = IsoscelesTriangle(a=5, b=5, c=6)
        self.assertAlmostEqual(triangle.get_area(), 12.0, places=6)

    def test_both_legs_given_unequal_raises(self):
        with self.assertRaises(ValueError):
            IsoscelesTriangle(a=5, b=6, c=6)

    def test_leg_and_apex_angle(self):
        triangle = IsoscelesTriangle(a=5, angle_C=60)
        # apex 60 -> equilateral
        self.assertAlmostEqual(triangle.c, 5.0, places=6)
        self.assertAlmostEqual(triangle.angle_A, 60.0, places=6)
        self.assertTrue(triangle.is_equilateral())
        self.assertTrue(triangle.verify_mollweide())

    def test_leg_and_base_angle(self):
        triangle = IsoscelesTriangle(a=5, angle_A=53.130102354156)
        self.assertAlmostEqual(triangle.c, 6.0, places=5)
        self.assertAlmostEqual(triangle.angle_C, 73.73979529168804, places=5)
        self.assertTrue(triangle.verify_mollweide())

    def test_base_and_apex_angle(self):
        triangle = IsoscelesTriangle(c=6, angle_C=73.73979529168804)
        self.assertAlmostEqual(triangle.a, 5.0, places=5)
        self.assertTrue(triangle.verify_mollweide())

    def test_base_and_base_angle(self):
        triangle = IsoscelesTriangle(c=6, angle_B=53.130102354156)
        self.assertAlmostEqual(triangle.a, 5.0, places=5)
        self.assertAlmostEqual(triangle.angle_C, 73.73979529168804, places=5)

    def test_both_base_angles_equal(self):
        triangle = IsoscelesTriangle(c=6, angle_A=50, angle_B=50)
        self.assertAlmostEqual(triangle.angle_C, 80.0, places=6)

    def test_both_base_angles_unequal_raises(self):
        with self.assertRaises(ValueError):
            IsoscelesTriangle(c=6, angle_A=50, angle_B=60)

    def test_apex_and_base_angle_consistent_ok(self):
        triangle = IsoscelesTriangle(a=5, angle_C=80, angle_A=50)
        self.assertAlmostEqual(triangle.angle_C, 80.0, places=6)

    def test_apex_and_base_angle_inconsistent_raises(self):
        with self.assertRaises(ValueError):
            IsoscelesTriangle(a=5, angle_C=80, angle_A=60)

    def test_base_too_long_raises(self):
        with self.assertRaises(ValueError):
            IsoscelesTriangle(a=5, c=11)

    def test_base_angle_too_large_raises(self):
        with self.assertRaises(ValueError):
            IsoscelesTriangle(c=6, angle_A=95)

    def test_only_one_parameter_raises(self):
        with self.assertRaises(ValueError):
            IsoscelesTriangle(a=5)

    def test_two_angles_no_side_raises(self):
        with self.assertRaises(ValueError):
            IsoscelesTriangle(angle_C=80, angle_A=50)

    def test_precision_rounding(self):
        triangle = IsoscelesTriangle(a=5, c=6, precision='10min')
        values = triangle.get_rounded_values()
        self.assertEqual(values['angle_C'], 73.7)
