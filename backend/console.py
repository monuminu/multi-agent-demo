from __future__ import annotations as _annotations

import asyncio
import sys

async def main():
    print("\nWelcome to the Multi-Agent System Demo\n")
    print("1. Airline Chatbot")
    print("2. Card Blocking System")
    print("3. Exit")
    
    choice = input("\nSelect an option (1-3): ")
    
    if choice == "1":
        print("\nLaunching Airline Chatbot...\n")
        from run_airline import main as airline_main
        await airline_main()
    elif choice == "2":
        print("\nLaunching Card Blocking System...\n")
        from run_cardblock import main as cardblock_main
        await cardblock_main()
    elif choice == "3":
        print("Exiting. Goodbye!")
        sys.exit(0)
    else:
        print("Invalid choice. Please select 1, 2 or 3.")
        await main()

if __name__ == "__main__":
    asyncio.run(main())