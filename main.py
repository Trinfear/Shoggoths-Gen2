#!python3

import os
from controller import Controller
from personality import PERSONALITY
from chatbox import ChatBox


def main():
    """
    Main entry point for Shoggoths Gen2 agent.
    """
    save_dir = "saves\Celestial_Ruination_gen2.json"  # Default save file path

    print("Initializing Shoggoths Gen2 Agent...")
    print(f"Personality: {PERSONALITY['name']}")
    print(f"Description: {PERSONALITY['description'][:100]}...")
    print("\n" + "="*50)
    
    print("DEBUG: About to initialize controller...")
    
    # Initialize controller with personality
    try:
        controller = Controller(PERSONALITY)
        print("DEBUG: Controller initialized successfully")
    except Exception as e:
        print(f"ERROR: Failed to initialize controller: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Load previous state if available
    if os.path.exists(save_dir):
        print(f"Loading saved state from {save_dir}...")
        controller.load_state(save_dir)
    else:
        print("No saved state found. Starting fresh.")

    print("Agent ready! Type 'help' for commands, 'quit' to exit.")
    print("="*50 + "\n")

    chat = ChatBox(controller)
    chat.run()
    
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if user_input.lower() == 'quit':
            # Handle quitting
                print("Goodbye!")
                controller.save_state(save_dir)
                break
            
            # Process input through agent pipeline
            print("\nProcessing...")
            response = controller.process_input(user_input)
            
            # Display response
            if response:
                print(f"\n{PERSONALITY['name']}: {response}")
            else:
                print(f"\n{PERSONALITY['name']}: [silence]")
            print("\n" + "-"*30)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Continuing...")

if __name__ == "__main__":
    main()
