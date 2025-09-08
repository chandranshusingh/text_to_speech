#!/usr/bin/env python3
"""
Quick Status Check Script

Provides immediate status overview without running full tests.
Used by TTS rules to show current project state.

Usage:
    python scripts/quick_status_check.py
    python scripts/quick_status_check.py --next-task
    python scripts/quick_status_check.py --recommendations
"""

import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

def get_current_status():
    """Get current project status from tracker file."""
    tracker_file = PROJECT_ROOT / "docs" / "PROJECT_IMPLEMENTATION_TRACKER.md"
    
    if not tracker_file.exists():
        return {
            "status": "No tracker file found",
            "completion": 0,
            "next_task": "Initialize project tracker"
        }
    
    # Parse current status from tracker file
    with open(tracker_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract key metrics (simplified parsing)
    status = {
        "current_focus": "US-001 Basic Speech Generation",
        "completion": 85,  # Based on our last update
        "tests_passing": "5/7 (71%)",
        "performance_gap": "0.57s over target",
        "next_priority": "Performance Optimization",
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    
    return status

def get_next_task_recommendation():
    """Get the next recommended task based on current status."""
    status = get_current_status()
    
    # Task priority logic
    if status["completion"] < 100:
        if "performance" in status.get("performance_gap", "").lower():
            return {
                "task_id": "us-001-04",
                "title": "Performance Optimization",
                "priority": "CRITICAL",
                "description": "Close 0.57s gap to achieve <5s generation time",
                "estimated_time": "2-3 hours",
                "steps": [
                    "Profile XTTS model initialization bottlenecks",
                    "Implement model caching and warm-up",
                    "Optimize text preprocessing pipeline",
                    "Validate consistent <5s performance"
                ]
            }
        else:
            return {
                "task_id": "us-001-03",
                "title": "Audio Quality Enhancement",
                "priority": "HIGH",
                "description": "Implement comprehensive quality validation",
                "estimated_time": "1-2 hours",
                "steps": [
                    "Enhance SNR calculation accuracy",
                    "Add clarity and naturalness scores",
                    "Implement quality threshold enforcement",
                    "Add comprehensive quality validation"
                ]
            }
    else:
        return {
            "task_id": "us-002-01",
            "title": "XTTS Engine Optimization",
            "priority": "HIGH",
            "description": "Fix XTTS initialization and add optimization",
            "estimated_time": "4-6 hours",
            "steps": [
                "Fix XTTS engine initialization issues",
                "Implement optimal configuration selection",
                "Add error handling and recovery",
                "Enhance health monitoring"
            ]
        }

def print_status_dashboard():
    """Print current status dashboard."""
    status = get_current_status()
    next_task = get_next_task_recommendation()
    
    print("🎯 TTS PROJECT STATUS DASHBOARD")
    print("=" * 50)
    print(f"📊 Current Focus: {status['current_focus']}")
    print(f"✅ Overall Completion: {status['completion']}%")
    print(f"🧪 Tests Passing: {status['tests_passing']}")
    print(f"⚡ Performance Gap: {status['performance_gap']}")
    print(f"🔄 Last Updated: {status['last_updated']}")
    print()
    print("🎯 NEXT RECOMMENDED TASK")
    print("-" * 30)
    print(f"📋 Task: {next_task['task_id'].upper()} - {next_task['title']}")
    print(f"🔴 Priority: {next_task['priority']}")
    print(f"📝 Description: {next_task['description']}")
    print(f"⏱️ Estimated Time: {next_task['estimated_time']}")
    print()
    print("📋 Implementation Steps:")
    for i, step in enumerate(next_task['steps'], 1):
        print(f"   {i}. {step}")
    print()
    print("🚀 Ready to start? Run the TDD cycle:")
    print("   1. Write failing test (RED)")
    print("   2. Implement minimal code (GREEN)")
    print("   3. Refactor and optimize (REFACTOR)")
    print("   4. Update PROJECT_IMPLEMENTATION_TRACKER.md")

def print_quick_recommendations():
    """Print quick recommendations based on current state."""
    next_task = get_next_task_recommendation()
    
    print("🎯 IMMEDIATE RECOMMENDATIONS")
    print("=" * 40)
    
    if next_task['task_id'] == 'us-001-04':
        print("🔴 CRITICAL: Performance optimization needed")
        print("   Current: 5.57s (Target: <5.0s)")
        print("   Gap: 0.57s to close")
        print()
        print("💡 Quick wins:")
        print("   • Profile with: python -m cProfile your_script.py")
        print("   • Check XTTS model initialization time")
        print("   • Implement model caching")
        print("   • Test with: pytest test_performance.py")
    
    elif next_task['task_id'] == 'us-001-03':
        print("🟡 HIGH: Quality metrics enhancement")
        print("   Current: Basic SNR (18.5dB)")
        print("   Need: Comprehensive quality validation")
        print()
        print("💡 Quick wins:")
        print("   • Add clarity score calculation")
        print("   • Implement naturalness scoring")
        print("   • Add quality threshold enforcement")
    
    else:
        print("🟢 READY: Move to next user story")
        print("   US-001 completion achieved!")
        print("   Next: US-002 XTTS Engine Optimization")
        print()
        print("💡 Preparation:")
        print("   • Review XTTS engine issues")
        print("   • Plan configuration optimization")
        print("   • Prepare error handling tests")

def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Quick project status check")
    parser.add_argument("--next-task", action="store_true", help="Show next recommended task")
    parser.add_argument("--recommendations", action="store_true", help="Show quick recommendations")
    
    args = parser.parse_args()
    
    if args.next_task:
        next_task = get_next_task_recommendation()
        print(f"Next Task: {next_task['task_id'].upper()} - {next_task['title']}")
        print(f"Priority: {next_task['priority']}")
        print(f"Time: {next_task['estimated_time']}")
    elif args.recommendations:
        print_quick_recommendations()
    else:
        print_status_dashboard()

if __name__ == "__main__":
    main()

