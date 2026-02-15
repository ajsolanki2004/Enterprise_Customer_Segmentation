from optimization.budget_optimizer import optimize_budget
import logging

# Configure logging to track the execution time and status
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

if __name__ == "__main__":
    print("📊 Executing Marketing Budget Optimization Model...")
    
    # --- SCENARIO PLANNING ---
    # We simulate a specific business constraint: 
    # The Marketing Director has given us exactly $50,000 for Q3.
    marketing_budget = 50000
    
    # Call the math logic we wrote in File 7
    results = optimize_budget(marketing_budget)
    
    # Error Handling: Ensure we actually got data back before printing
    if results is not None:
        print("\n" + "="*60)
        print(f"   OPTIMAL ALLOCATION FOR ${marketing_budget:,} CAMPAIGN")
        print("="*60)
        
        # --- PROFESSIONAL REPORTING ---
        # We use .to_markdown() to print a beautiful, grid-style table in the terminal.
        # This looks like a real report, not just raw code output.
        # index=False hides the Pandas row numbers (0, 1, 2) which are irrelevant to business users.
        print(results[['segment_label', 'segment_size', 'allocated_budget', 'budget_per_customer']].to_markdown(index=False, tablefmt="grid"))
        
        print("\n✅ Optimization Complete.")
        print("   This data is ready to be sent to the Dashboard.")
    else:
        print("❌ Optimization Failed. Check your database connection.")