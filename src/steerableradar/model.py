import numpy as np

class LinearArray:
    def __init__(self, num_elements: int, spacing: float, wavelength: float):
        """
        Initialize a 1D Linear Array.
        
        :param num_elements: Number of antenna elements.
        :param spacing: Spacing between elements (typically lambda/2).
        :param wavelength: Wavelength of the radar signal.
        """
        self.num_elements = num_elements
        self.spacing = spacing
        self.wavelength = wavelength
        self.k = 2 * np.pi / wavelength
        
        # Positions along the x-axis, centered at 0
        self.positions = (np.arange(num_elements) - (num_elements - 1) / 2) * spacing

    def calculate_phase_shifts(self, steer_angle_deg: float) -> np.ndarray:
        """
        Calculate the required phase shifts (in radians) to steer the beam.
        
        :param steer_angle_deg: Steering angle in degrees relative to boresight (y-axis).
        """
        theta_rad = np.radians(steer_angle_deg)
        # Phase shift = -k * x * sin(theta)
        return -self.k * self.positions * np.sin(theta_rad)

    def array_factor(self, angles_deg: np.ndarray, steer_angle_deg: float = 0.0) -> np.ndarray:
        """
        Calculate the Array Factor (normalized) for a range of angles.
        
        :param angles_deg: Array of angles (in degrees) to evaluate the field.
        :param steer_angle_deg: The angle to which the beam is steered.
        """
        theta_rad = np.radians(angles_deg)
        phase_shifts = self.calculate_phase_shifts(steer_angle_deg)
        
        # Resulting field is the sum of complex signals from each element
        # E(theta) = sum( exp(j * (k * x * sin(theta) + phase_shift)) )
        af = np.zeros_like(theta_rad, dtype=complex)
        for i, x in enumerate(self.positions):
            af += np.exp(1j * (self.k * x * np.sin(theta_rad) + phase_shifts[i]))
            
        return af / self.num_elements

    def get_2d_field(self, x_grid: np.ndarray, y_grid: np.ndarray, steer_angle_deg: float = 0.0) -> np.ndarray:
        """
        Calculate the complex field intensity in a 2D plane (x, y) using vectorized broadcasting.
        """
        phase_shifts = self.calculate_phase_shifts(steer_angle_deg)
        
        # Reshape for broadcasting:
        # elements (N, 1, 1), grid (1, H, W)
        x_pos = self.positions[:, np.newaxis, np.newaxis]
        phases = phase_shifts[:, np.newaxis, np.newaxis]
        
        # Distance from every element to every grid point: (N, H, W)
        dist = np.sqrt((x_grid[np.newaxis, :, :] - x_pos)**2 + y_grid[np.newaxis, :, :]**2)
        
        # Calculate contributions: exp(j * (k * r + phase)) / sqrt(r)
        # Sum across the element dimension (axis 0)
        field_contributions = np.exp(1j * (self.k * dist + phases)) / np.maximum(np.sqrt(dist), 1e-9)
        return np.sum(field_contributions, axis=0)
