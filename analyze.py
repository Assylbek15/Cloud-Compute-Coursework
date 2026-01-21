"""
Analysis script for Monte Carlo π estimation results.

This script reads results.csv and generates summary statistics,
optionally saving them to summary.csv.
"""

import csv
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict


@dataclass
class RunData:
    """Container for a single run's data."""
    
    n: int
    run_id: int
    time_s: float
    pi_estimate: float
    abs_err: float
    throughput: float


@dataclass
class SummaryStats:
    """Summary statistics for a given N value."""
    
    n: int
    num_runs: int
    best_time: float
    avg_time: float
    std_time: float
    avg_pi_est: float
    avg_abs_err: float
    best_throughput: float
    avg_throughput: float


class ResultsAnalyzer:
    """Analyzes results from Monte Carlo experiments."""
    
    def __init__(self, results_file: str = "results.csv"):
        """
        Initialize analyzer.
        
        Args:
            results_file: Path to results CSV file
        """
        self.results_file = Path(results_file)
        self.runs: List[RunData] = []
        self.summaries: List[SummaryStats] = []
    
    def load_results(self) -> None:
        """Load results from CSV file."""
        if not self.results_file.exists():
            raise FileNotFoundError(f"Results file not found: {self.results_file}")
        
        with open(self.results_file, 'r') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                # Handle both uppercase 'N' and lowercase 'n' column names
                n_key = 'N' if 'N' in row else 'n'
                
                run = RunData(
                    n=int(row[n_key]),
                    run_id=int(row['run_id']),
                    time_s=float(row['time_s']),
                    pi_estimate=float(row['pi_estimate']),
                    abs_err=float(row['abs_err']),
                    throughput=float(row['throughput'])
                )
                self.runs.append(run)
        
        print(f"Loaded {len(self.runs)} results from {self.results_file}")
    
    def compute_summaries(self) -> None:
        """Compute summary statistics for each N value."""
        # Group runs by N
        grouped: Dict[int, List[RunData]] = defaultdict(list)
        for run in self.runs:
            grouped[run.n].append(run)
        
        # Compute statistics for each group
        for n in sorted(grouped.keys()):
            runs = grouped[n]
            times = [r.time_s for r in runs]
            pi_estimates = [r.pi_estimate for r in runs]
            errors = [r.abs_err for r in runs]
            throughputs = [r.throughput for r in runs]
            
            # Calculate statistics
            num_runs = len(runs)
            avg_time = sum(times) / num_runs
            variance = sum((t - avg_time) ** 2 for t in times) / num_runs
            std_time = variance ** 0.5
            
            summary = SummaryStats(
                n=n,
                num_runs=num_runs,
                best_time=min(times),
                avg_time=avg_time,
                std_time=std_time,
                avg_pi_est=sum(pi_estimates) / num_runs,
                avg_abs_err=sum(errors) / num_runs,
                best_throughput=max(throughputs),
                avg_throughput=sum(throughputs) / num_runs
            )
            self.summaries.append(summary)
    
    def print_summary_table(self) -> None:
        """Print formatted summary table to console."""
        if not self.summaries:
            print("No summaries to display")
            return
        
        print("\n" + "=" * 100)
        print("SUMMARY TABLE")
        print("=" * 100)
        
        # Header
        print(f"{'N':>12} | {'Runs':>5} | {'Best Time':>12} | {'Avg Time':>12} | "
              f"{'Std Dev':>12} | {'Avg π':>12} | {'Avg Error':>12}")
        print("-" * 100)
        
        # Data rows
        for s in self.summaries:
            print(f"{s.n:>12,} | {s.num_runs:>5} | {s.best_time:>12.6f} | "
                  f"{s.avg_time:>12.6f} | {s.std_time:>12.6f} | "
                  f"{s.avg_pi_est:>12.8f} | {s.avg_abs_err:>12.6e}")
        
        print("=" * 100)
    
    def print_throughput_analysis(self) -> None:
        """Print throughput analysis."""
        if not self.summaries:
            return
        
        print("\n" + "=" * 80)
        print("THROUGHPUT ANALYSIS")
        print("=" * 80)
        
        print(f"{'N':>12} | {'Best Throughput':>20} | {'Avg Throughput':>20}")
        print("-" * 80)
        
        for s in self.summaries:
            print(f"{s.n:>12,} | {s.best_throughput:>20,.0f} | {s.avg_throughput:>20,.0f}")
        
        print("=" * 80)
    
    def save_summary(self, output_file: str = "summary.csv") -> None:
        """
        Save summary statistics to CSV file.
        
        Args:
            output_file: Path to output summary CSV file
        """
        if not self.summaries:
            print("No summaries to save")
            return
        
        output_path = Path(output_file)
        
        with open(output_path, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                'N',
                'num_runs',
                'best_time_s',
                'avg_time_s',
                'std_time_s',
                'avg_pi_est',
                'avg_abs_err',
                'best_throughput',
                'avg_throughput'
            ])
            
            # Data rows
            for s in self.summaries:
                writer.writerow([
                    s.n,
                    s.num_runs,
                    f"{s.best_time:.6f}",
                    f"{s.avg_time:.6f}",
                    f"{s.std_time:.6f}",
                    f"{s.avg_pi_est:.10f}",
                    f"{s.avg_abs_err:.10e}",
                    f"{s.best_throughput:.2f}",
                    f"{s.avg_throughput:.2f}"
                ])
        
        print(f"\nSummary saved to: {output_path.absolute()}")


def main():
    """Main entry point for analysis script."""
    # Check for input file argument
    results_file = sys.argv[1] if len(sys.argv) > 1 else "results.csv"
    
    # Create analyzer
    analyzer = ResultsAnalyzer(results_file=results_file)
    
    try:
        # Load and analyze results
        analyzer.load_results()
        analyzer.compute_summaries()
        
        # Display results
        analyzer.print_summary_table()
        analyzer.print_throughput_analysis()
        
        # Save summary
        analyzer.save_summary()
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print(f"Usage: python {sys.argv[0]} [results_file.csv]")
        sys.exit(1)


if __name__ == "__main__":
    main()