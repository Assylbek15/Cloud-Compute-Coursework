
"""
Sequential Monte Carlo estimation of π.

This module implements a Monte Carlo algorithm to estimate π by randomly
sampling points in a unit square and counting those that fall within a
quarter circle.
"""

import csv
import math
import os
import platform
import random
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class ExperimentResult:
    """Container for a single experiment run result."""
    n: int
    run_id: int
    time_s: float
    pi_estimate: float
    abs_err: float
    throughput: float

class MonteCarloPI:
    """Monte Carlo π estimator using sequential processing."""
    @staticmethod
    def estimate(n: int) -> float:
        """
        Estimate  π using Monte Carlo method.
        
        Args: 
            n: Number of random points to generate.

        Returns: 
            Estimated value of π.
        """

        inside = 0
        for i in range(n):
            x = random.random()
            y= random.random()

            if x*x + y*y <= 1.0:
                inside += 1

        return 4.0 * inside / n
    
    @staticmethod
    def run_timed(n: int) -> tuple[float, float]:
        """
        Run estimation with timing.

        Args:
            n: Number of random points to generate
        
        Returns:
            Tuple of (elapsed_time_seconds, pi_estimate)
        """

        start = time.perf_counter()
        pi_est = MonteCarloPI.estimate(n)
        elapsed = time.perf_counter() - start
        return elapsed, pi_est
    
class ExperimentRunner:
    def __init__(self, output_file: str = "results.csv"):
        """
        Initialize the experiment runner.
        Args:
            output_file: Path to the CSV file to store results.
        """
        self.output_file = Path(output_file)
        self.results: List[ExperimentResult] = []

    def run_experiments(self, n_values: List[int], repetitions: int = 3) -> None:
        """
        Run experiments for multiple N values with repetitions.

        Args:
            n_values: List of N values to test
            repetitions: Number of repetitions per N value
        """

        total_runs = len(n_values) * repetitions
        current_run = 0

        print("Starting Monte Carlo π estimation experiments")
        print(f"N values: {n_values}")
        print(f"Repetitions per N: {repetitions}")
        print("-" * 50)

        for n in n_values:
            print(f"\nRunning N = {n:,}")
            for run_id in range(1, repetitions + 1):
                current_run += 1
                
                # Run experiment
                time_s, pi_est = MonteCarloPI.run_timed(n)

                # Calculate metrics
                abs_err = abs(pi_est - math.pi)
                throughput = n / time_s

                # Store result 
                result = ExperimentResult(
                    n=n,
                    run_id=run_id,
                    time_s=time_s,
                    pi_estimate=pi_est,
                    abs_err=abs_err,
                    throughput=throughput
                )

                self.results.append(result)

                # Progress update
                print(f"Run {run_id}/{repetitions}: "
                      f" π ≈ {pi_est:.6f}, "
                      f" error = {abs_err:.6e}, "
                      f" time = {time_s:.4f}s "
                      f" [{current_run}/{total_runs}]")
                
        print("\n" + "=" * 50)
        print("All experiments completed")

    def save_results(self) -> None:
        """Save experiment results to CSV file."""
        if not self.results:
            print("No results to save.")
            return
        
        with open(self.output_file, 'w', newline='') as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                "n",
                "run_id",
                "time_s",
                "pi_estimate",
                "abs_err",
                "throughput"
            ])

            # Data rows
            for r in self.results:
                writer.writerow([
                    r.n,
                    r.run_id,
                    f"{r.time_s:.6f}",
                    f"{r.pi_estimate:.6f}",
                    f"{r.abs_err:.6e}",
                    f"{r.throughput:.2f}"
                ])

        print(f"\nResults saved to: {self.output_file.absolute()}")

    def print_summary(self) -> None:
        """Print summary statistics for each N value."""
        if not self.results:
            return
        
        print("\n" + "=" * 70)
        print("SUMMARY STATISTICS")
        print("=" * 70)
        
        # Group by N
        n_groups = {}
        for r in self.results:
            if r.n not in n_groups:
                n_groups[r.n] = []
            n_groups[r.n].append(r)
        
        # Print statistics for each N
        for n in sorted(n_groups.keys()):
            runs = n_groups[n]
            times = [r.time_s for r in runs]
            errors = [r.abs_err for r in runs]
            pi_estimates = [r.pi_estimate for r in runs]
            
            print(f"\nN = {n:,}")
            print(f"  Best time:    {min(times):.6f} s")
            print(f"  Average time: {sum(times)/len(times):.6f} s")
            print(f"  Avg π est:    {sum(pi_estimates)/len(pi_estimates):.10f}")
            print(f"  Avg error:    {sum(errors)/len(errors):.10e}")
            print(f"  Throughput:   {n/min(times):,.0f} points/s (best)")


def print_system_info() -> None:
    """Print system information for reproducibility."""
    print("=" * 70)
    print("SYSTEM INFORMATION")
    print("=" * 70)
    print(f"OS:            {platform.system()} {platform.release()}")
    print(f"OS Version:    {platform.version()}")
    print(f"Python:        {sys.version.split()[0]}")
    print(f"CPU Cores:     {os.cpu_count()}")
    print(f"Machine:       {platform.machine()}")
    print("=" * 70)


def main():
    """Main entry point for the program."""
    # Print system information
    print_system_info()
    
    # Define experiment parameters
    n_values = [1_000_000, 2_000_000, 5_000_000, 10_000_000]
    repetitions = 3
    
    # Run experiments
    runner = ExperimentRunner(output_file="results.csv")
    runner.run_experiments(n_values=n_values, repetitions=repetitions)
    
    # Save results
    runner.save_results()
    
    # Print summary
    runner.print_summary()


if __name__ == "__main__":
    main()